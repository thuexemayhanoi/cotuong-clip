"""QA Gate tên MC: không hiển thị, không đọc tên MC trong mọi video dài và Shorts.

Luật của chủ kênh (vĩnh viễn, áp dụng cả Autopilot): tên MC không được xuất hiện ở lời đọc, phụ đề,
chữ trên hình, mở đầu, kết thúc, nhánh phân tích, bìa hay SEO. Preset giọng mang tên MC chỉ dùng nội bộ
(các khóa `preset`, `voice` trong plan và timeline), không bao giờ đưa ra cho người xem.

Cổng chạy hai lần, trượt lần nào là QA FAIL (ValueError) và phải sửa rồi dựng lại:

- pre: trước TTS và render. Mọi chuỗi trong plan (trừ khóa nội bộ), kịch bản nguồn.
- post: sau render. Phụ đề .srt, timeline, SEO .seo.json, bìa .jpg (OCR), khung hình (OCR tiếng Việt
  trên mọi cảnh) và tiếng thật (nhận dạng lời bằng faster-whisper, có xác nhận lại bằng mô hình lớn hơn).
  Kết quả ghi vào <tên>.namegate.json kèm sha256 của video; đóng gói chỉ nhận tệp PASS khớp sha.

    python -m klib.namegate pre out/v5/TH02.json
    python -m klib.namegate post out/v5/TH02_master.mp4 [--threads 4]
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata

from . import digest
from .vo import MC

NAMES = (MC,)
INTERNAL = {"preset", "voice", "voices", "speaker_preset"}  # khóa chỉ dùng nội bộ, không ra màn hình
GUARD = ("thượng", "thuong")  # "Thượng Hải đang…" là tên đội, không phải tên MC
ASR_MODEL, CONFIRM_MODEL = "base", "small"


def fold(s):
    return unicodedata.normalize("NFC", str(s)).casefold()


def ascii_fold(s):
    s = fold(s).replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1]


TARGETS = [(fold(n).replace(" ", ""), ascii_fold(n).replace(" ", "")) for n in NAMES]


def within_one(a, b):
    """Ngưỡng Levenshtein ≤ 1. Tới ký tự khác đầu tiên chỉ còn một phép sửa."""
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) < len(b):
        a, b = b, a
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return a[i + 1:] == (b[i + 1:] if len(a) == len(b) else b[i:])
    return True


def hits(text):
    """Các cụm giống tên MC trong một chuỗi. Chịu lỗi OCR/ASR: lệch tối đa 1 ký tự, mất dấu cách,
    chữ bị tách rời, hoặc viết không dấu. Bỏ qua "Thượng Hải …" (tên đội)."""
    words = re.findall(r"\w+", fold(text))
    found = []
    for i in range(len(words)):
        if i and any(within_one(words[i - 1], g) for g in GUARD):
            continue
        joined = ""
        for j in range(i, min(i + 8, len(words))):
            joined += words[j]
            for name, plain in TARGETS:
                if len(joined) > len(name) + 1:
                    break
                near = within_one(joined, name)
                bare = "đ" not in joined and ascii_fold(joined) == plain
                if near or bare:
                    found.append(" ".join(words[i : j + 1]))
            if len(joined) > len(TARGETS[0][0]) + 1:
                break
    return sorted(set(found))


def strings(obj, path=""):
    """Mọi chuỗi người xem có thể thấy hoặc nghe trong một JSON (bỏ khóa nội bộ)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k not in INTERNAL:
                yield from strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from strings(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        yield path, obj


def scan(items, layer):
    return [dict(layer=layer, where=w, text=t[:200], match=h) for w, t in items for h in [hits(t)] if h]


def require_clean(items, layer="text"):
    bad = scan(items, layer)
    if bad:
        raise ValueError(("QA FAIL tên MC", bad[:5]))


def pre(plan_path):
    """Cổng trước TTS/render: plan và kịch bản nguồn (nếu có)."""
    plan_path = Path(plan_path)
    plan = json.loads(plan_path.read_text())
    items = list(strings(plan))
    for name in {plan.get("episode"), plan_path.stem}:
        if name:
            src = Path(__file__).parent / "scripts" / "ep" / f"{name}.txt"
            if src.is_file():
                items += [(f"{src.name}:{i}", l) for i, l in enumerate(src.read_text().splitlines(), 1)]
    require_clean(items, "pre")
    return dict(status="PASS", strings=len(items))


def stem(video):
    video = Path(video)
    return video.with_name(re.sub(r"_(master|preview720)$", "", video.stem))


def srt_lines(path):
    if not path.is_file():
        return []
    return [(f"{path.name}:{i}", l) for i, l in enumerate(path.read_text().splitlines(), 1)
            if l.strip() and "-->" not in l and not l.strip().isdigit()]


def probe(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,nb_frames,r_frame_rate:format=duration", "-of", "json", str(video)],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    num, den = map(int, s["r_frame_rate"].split("/"))
    fps = num / den
    seconds = float(j["format"]["duration"])
    return s["width"], s["height"], fps, int(s.get("nb_frames") or seconds * fps)


def frames_to_check(video, timeline):
    """Một khung giữa mỗi cảnh (đủ mọi phụ đề, biển, nhánh), mỗi giây ở 12 giây đầu và 20 giây cuối,
    và mỗi 10 giây trong toàn phim."""
    _, _, fps, total = probe(video)
    picks = set(range(0, total, int(fps * 10)))
    picks |= set(range(0, min(total, int(fps * 12)), int(fps)))
    picks |= set(range(max(0, total - int(fps * 20)), total, int(fps)))
    if timeline:
        for c in timeline.get("scenes", []):
            a, b = c.get("from_frame"), c.get("to_frame")
            if a is not None and b is not None:
                picks.add((a + b) // 2)
    return sorted(f for f in picks if 0 <= f < total)


def ocr(image, header_band=False):
    env = dict(os.environ, OMP_THREAD_LIMIT="1")
    r = subprocess.run(["tesseract", str(image), "stdout", "-l", "vie"], capture_output=True, text=True, env=env, check=True)
    return r.stdout


def select_frames(frames):
    # Biểu thức cộng thẳng quá sâu khiến AVExpr từ chối tập dài. Ghép đôi
    # thành cây cân bằng để giữ nguyên từng mốc và độ sâu logarit.
    terms = [f"eq(n\\,{f})" for f in frames]
    if not terms:
        raise ValueError("Không có khung cho OCR")
    while len(terms) > 1:
        terms = ["(" + "+".join(terms[i:i + 2]) + ")" for i in range(0, len(terms), 2)]
    return terms[0]


def ocr_video(video, timeline, threads, work):
    frames = frames_to_check(video, timeline)
    width, height, _, _ = probe(video)
    out = Path(work) / "f"
    out.mkdir()
    expr = select_frames(frames)
    # Chuyển sang RGB trước khi chia nhánh để giữ màu như chuỗi PNG → crop cũ.
    # Một lần giải mã và một đồ thị FFmpeg cho toàn bộ dải tiêu đề.
    band = max(120, height // 9)
    graph = Path(work) / "select.txt"
    graph.write_text(
        f"[0:v]select='{expr}',format=rgb24,split[full][top];"
        f"[top]crop={width}:{band}:0:0,scale={width * 2}:{band * 2}[band]"
    )
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-y", "-i", str(video),
                    "-filter_complex_script", str(graph),
                    "-map", "[full]", "-vsync", "0", "-compression_level", "1", str(out / "%05d.png"),
                    "-map", "[band]", "-vsync", "0", "-compression_level", "1", str(out / "%05d_top.png")], check=True)
    files = sorted(out.glob("*[0-9].png"))
    bands = sorted(out.glob("*_top.png"))
    if not frames or len(files) != len(frames) or len(bands) != len(frames):
        raise ValueError(("OCR thiếu khung", len(files), len(bands), len(frames)))
    jobs = files + bands
    with ThreadPoolExecutor(threads) as pool:
        texts = list(pool.map(ocr, jobs))
    found = []
    for k, (img, text) in enumerate(zip(jobs, texts)):
        frame = frames[k % len(frames)]
        for line in text.splitlines():
            for h in hits(line):
                found.append(dict(layer="ocr", frame=frame, file=img.name, text=line.strip()[:200], match=h))
    return found, len(frames)


def audio(video, start=None, length=None):
    import numpy as np

    cmd = ["ffmpeg", "-v", "error"]
    if start is not None:
        cmd += ["-ss", f"{max(0.0, start):.2f}", "-t", f"{length:.2f}"]
    cmd += ["-i", str(video), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)


def transcribe(model, wave):
    segs, _ = model.transcribe(wave, language="vi", beam_size=1, vad_filter=True,
                               hotwords=" ".join(NAMES), condition_on_previous_text=False)
    return [(s.start, s.end, s.text) for s in segs]


def asr_video(video, threads):
    """Nghe toàn bộ tiếng. Gợi ý từ khóa = tên MC để tăng độ nhạy; cụm nghi được nghe lại bằng mô hình
    lớn hơn. Xác nhận → FAIL; không xác nhận → REVIEW (vẫn chặn giao, cần người nghe)."""
    from faster_whisper import WhisperModel

    def load(name):
        root = os.environ.get("XQ_WHISPER_DIR")
        return WhisperModel(str(Path(root) / name) if root else name, device="cpu",
                            compute_type="int8", cpu_threads=threads, local_files_only=bool(root))

    fast = load(ASR_MODEL)
    segs = transcribe(fast, audio(video))
    found = []
    strong = None
    for a, b, text in segs:
        h = hits(text)
        if not h:
            continue
        strong = strong or load(CONFIRM_MODEL)
        again = " ".join(t for _, _, t in transcribe(strong, audio(video, a - 1.5, b - a + 3.0)))
        found.append(dict(layer="asr", start=round(a, 2), end=round(b, 2), text=text.strip()[:200], match=h,
                          confirm=again.strip()[:200], confirmed=bool(hits(again))))
    return found, segs


def companions(base):
    """Khóa cả các tệp công khai đi kèm, kể cả trường hợp thêm bìa sau lần kiểm."""
    return {p.name: digest(p) for ext in (".timeline.json", ".json", ".seo.json", ".srt", ".jpg")
            if (p := base.with_suffix(ext)).is_file()}


def post(video, threads=4, skip_asr=False, skip_ocr=False):
    video = Path(video)
    base = stem(video)
    t0 = time.monotonic()
    # Không để lại PASS cũ nếu một lần kiểm mới dừng giữa OCR/ASR.
    out = base.with_suffix(".namegate.json")
    out.write_text(json.dumps(dict(status="RUNNING", complete=False)))
    report = dict(file=video.name, sha256=digest(video), companions=companions(base), names=len(NAMES), layers={}, hits=[])
    timeline = None
    tl = base.with_suffix(".timeline.json")
    if tl.is_file():
        timeline = json.loads(tl.read_text())
        items = list(strings(timeline))
        report["hits"] += scan(items, "timeline")
        report["layers"]["timeline_strings"] = len(items)
    for ext in (".json", ".seo.json"):
        p = base.with_suffix(ext)
        if p.is_file() and not p.name.endswith((".qa.json", ".namegate.json", ".timeline.json")):
            items = list(strings(json.loads(p.read_text())))
            report["hits"] += scan(items, p.name)
            report["layers"][p.name] = len(items)
    lines = srt_lines(base.with_suffix(".srt"))
    report["hits"] += scan(lines, "srt")
    report["layers"]["srt_lines"] = len(lines)
    from .render_cache import workers

    threads = workers(threads, memory_mb=640)
    dual = not (skip_ocr or skip_asr) and threads > 1
    with tempfile.TemporaryDirectory() as work, ThreadPoolExecutor(1) as parallel:
        # Dành riêng một lõi cho Whisper trong lúc FFmpeg và OCR đọc ảnh.
        # Vẫn nhận dạng toàn bộ tiếng của chính MP4 này và kiểm lại bằng model lớn.
        speech = parallel.submit(asr_video, video, 1) if dual else None
        thumb = base.with_suffix(".jpg")
        if thumb.is_file():
            report["hits"] += [dict(layer="thumbnail", text=l.strip(), match=hits(l))
                               for l in ocr(thumb).splitlines() if hits(l)]
            report["layers"]["thumbnail"] = 1
        if not skip_ocr:
            found, n = ocr_video(video, timeline, threads - int(dual), work)
            report["hits"] += found
            report["layers"]["ocr_frames"] = n
    if not skip_asr:
        found, segs = speech.result() if speech else asr_video(video, threads)
        report["hits"] += found
        report["layers"]["asr_segments"] = len(segs)
        report["layers"]["asr_seconds"] = round(segs[-1][1], 1) if segs else 0
        report["asr_text_sha256"] = digest_text(" ".join(t for _, _, t in segs))
        if not segs:
            raise ValueError("ASR không nhận được lời, cần kiểm tra âm thanh")
    confirmed = [h for h in report["hits"] if h["layer"] != "asr" or h["confirmed"]]
    report["status"] = "FAIL" if confirmed else "REVIEW" if report["hits"] else "PASS"
    if report["companions"] != companions(base) or report["sha256"] != digest(video):
        raise ValueError("Video hoặc tệp đi kèm thay đổi trong lúc QA")
    report["complete"] = not (skip_asr or skip_ocr)
    report["seconds"] = round(time.monotonic() - t0, 1)
    report["tools"] = dict(ocr="tesseract vie", asr=f"faster-whisper {ASR_MODEL}/{CONFIRM_MODEL} int8")
    out = base.with_suffix(".namegate.json")
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n")
    if report["status"] != "PASS":
        raise ValueError(("QA " + report["status"] + " tên MC", out.name, report["hits"][:5]))
    return report


def digest_text(s):
    import hashlib

    return hashlib.sha256(s.encode()).hexdigest()


def passed(video):
    """Đóng gói/giao chỉ khi cổng sau render PASS, đủ lớp và khớp đúng tệp video."""
    video = Path(video)
    p = stem(video).with_suffix(".namegate.json")
    if not p.is_file():
        return False
    r = json.loads(p.read_text())
    if "companions" in r:
        layers = r.get("layers", {})
        if (r["companions"] != companions(stem(video)) or r.get("hits") != []
                or not layers.get("ocr_frames") or not layers.get("asr_segments")
                or r.get("names") != len(NAMES) or not r.get("asr_text_sha256")):
            return False
    return r.get("status") == "PASS" and r.get("complete") and r.get("sha256") == digest(video)


if __name__ == "__main__":
    mode, target = sys.argv[1], sys.argv[2]
    threads = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--threads=")), "4"))
    if mode == "pre":
        print(json.dumps(pre(target), ensure_ascii=False))
    else:
        r = post(target, threads)
        print(json.dumps({k: r[k] for k in ("file", "status", "layers", "seconds")}, ensure_ascii=False))
