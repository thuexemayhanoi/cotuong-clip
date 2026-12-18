"""Tổng hợp cục bộ từ preset theo model card. Không dùng mẫu giọng ngoài."""

from pathlib import Path
import json, os, re, sys, hashlib, tempfile, wave
from . import CACHE, digest
from .vo import direction, raw, script, STYLES


def voice_file(text):
    return CACHE / "speech" / (hashlib.sha256(text.encode()).hexdigest() + ".wav")


# Tên trang nguồn đọc theo kiểu Việt; phụ đề vẫn giữ nguyên tên miền.
SITES = {
    "xiangqiqipu.com": "xiêng chi chi pu chấm com",
    "xqipu.com": "ích qui pu chấm com",
    "xqdao.com": "ích qui đao chấm com",
    "bilibili.com": "bi li bi li chấm com",
    "dpxq.com": "đê pê ích qui chấm com",
    "wxf.ca": "vê kép ích ép chấm xê a",
}
DOMAIN = re.compile(r"\b([a-z0-9-]+)\.(com|ca|org|net|cn)\b", re.I)


def voiced(text):
    """Câu đưa vào giọng đọc: tên miền được đánh vần, phần còn lại giữ nguyên."""
    for k, v in SITES.items():
        text = re.sub(rf"(?<![\w.]){re.escape(k)}\b", v, text)
    return DOMAIN.sub(lambda m: f"{m.group(1)} chấm {m.group(2)}", text)


def usable(path, text):
    """Không bỏ qua câu có WAV cụt, im lặng hoặc sai định dạng."""
    import numpy as np

    try:
        with wave.open(str(path), "rb") as f:
            n = f.getnframes()
            if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, 48000) or not n:
                return False
            data = f.readframes(n)
        if len(data) != 2 * n:
            return False
        pcm = np.frombuffer(data, dtype="<i2")
        return (2.25 < len(voiced(text).split()) * 48000 / n < 6.4
                and max(abs(int(pcm.min())), abs(int(pcm.max()))) > 0.03 * 32768)
    except (OSError, EOFError, wave.Error):
        return False


def generate(src, shard=(0, 1)):
    """shard=(k, n): chỉ tổng hợp câu có i % n == k, seed giữ theo chỉ số câu như khi chạy một tiến trình."""
    from offline import isolate

    isolate()
    import numpy as np
    import soundfile as sf
    for row in Path("storm.sha256").read_text().splitlines():
        sha, asset = row.split()
        if digest(CACHE / Path(asset).relative_to("cache")) != sha:
            raise ValueError(asset)
    model = None
    (CACHE / "speech").mkdir(exist_ok=True)
    if str(src) in STYLES:
        style = str(src)
        scenes = script(style)
    elif Path(src).suffix == ".txt":
        style = None
        scenes = [dict(text=l.split("|", 1)[1]) for l in Path(src).read_text().splitlines() if l]
    else:
        plan = json.loads(Path(src).read_text())
        style = plan.get("style")
        scenes = plan["scenes"]
    from .namegate import require_clean

    # QA Gate trước TTS: tên MC không được đọc. Preset giọng chỉ là cấu hình nội bộ.
    require_clean([(f"scene{i}", t) for i, c in enumerate(scenes) if c.get("text")
                   for t in (c["text"], voiced(c["text"]))], "tts")
    for i, c in enumerate(scenes):
        s = c["text"]
        if not s or i % shard[1] != shard[0]:
            continue
        preset, temp, path = "Hải Đăng", 0.65, voice_file(s)
        if style:
            preset, _, temp = direction(style, c["role"])
            path = raw(style, c["role"], s)
        if usable(path, s):
            continue
        if model is None:
            from vieneu.v3turbo import V3TurboVieNeuTTS
            from vieneu._v3_turbo_engine.onnx_runtime_lite import OnnxV3LiteEngine

            OnnxV3LiteEngine._fetch = staticmethod(lambda *args: CACHE / "codec")
            model = V3TurboVieNeuTTS(
                backbone_repo=str(CACHE / "model"), onnx_dir=str(CACHE / "model/onnx_int8"), threads=1
            )
        for j in range(3):
            np.random.seed(1307 + 3 * i + j)
            x = np.asarray(model.infer(voiced(s), voice=preset, temperature=temp, denoise=False)).flatten()
            rate = len(voiced(s).split()) / (len(x) / 48000)
            if 2.25 < rate < 6.4 and np.isfinite(x).all() and np.max(abs(x)) > 0.03:
                break
        else:
            raise ValueError((i, s, rate))
        print(i, round(len(x) / 48000, 2), round(rate, 2), s, flush=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            target = Path(tmp) / "line.wav"
            sf.write(target, x, 48000)
            if not usable(target, s):
                raise ValueError(("WAV không đạt sau ghi", i))
            os.replace(target, path)


if __name__ == "__main__":
    part = next((a.split("=")[1] for a in sys.argv if a.startswith("--shard=")), "0/1")
    generate(sys.argv[1], tuple(map(int, part.split("/"))))
