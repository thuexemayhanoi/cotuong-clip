"""Tổng hợp cục bộ từ preset theo model card. Không dùng mẫu giọng ngoài."""

from pathlib import Path
import json, sys, hashlib
from . import CACHE, digest


def voice_file(text):
    return CACHE / "speech" / (hashlib.sha256(text.encode()).hexdigest() + ".wav")


def generate(src):
    from offline import isolate

    isolate()
    import numpy as np
    import soundfile as sf
    from vieneu.v3turbo import V3TurboVieNeuTTS
    from vieneu._v3_turbo_engine.onnx_runtime_lite import OnnxV3LiteEngine

    for row in Path("storm.sha256").read_text().splitlines():
        sha, path = row.split()
        if digest(CACHE / Path(path).relative_to("cache")) != sha:
            raise ValueError(path)
    OnnxV3LiteEngine._fetch = staticmethod(lambda *args: CACHE / "codec")
    model = V3TurboVieNeuTTS(
        backbone_repo=str(CACHE / "model"), onnx_dir=str(CACHE / "model/onnx_int8"), threads=1
    )
    (CACHE / "speech").mkdir(exist_ok=True)
    scenes = (
        [dict(text=l.split("|", 1)[1]) for l in Path(src).read_text().splitlines() if l]
        if Path(src).suffix == ".txt"
        else json.loads(Path(src).read_text())["scenes"]
    )
    for i, c in enumerate(scenes):
        s = c["text"]
        if not s or voice_file(s).exists():
            continue
        for j in range(3):
            np.random.seed(1307 + 3 * i + j)
            x = np.asarray(
                model.infer(s, voice="Hải Đăng", temperature=0.65, denoise=False)
            ).flatten()
            rate = len(s.split()) / (len(x) / 48000)
            if 2.25 < rate < 6.4 and np.isfinite(x).all() and np.max(abs(x)) > 0.03:
                break
        else:
            raise ValueError((i, s, rate))
        print(i, round(len(x) / 48000, 2), round(rate, 2), s, flush=True)
        sf.write(voice_file(s), x, 48000)


if __name__ == "__main__":
    generate(sys.argv[1])
