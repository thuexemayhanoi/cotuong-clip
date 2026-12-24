"""Bản thử giọng độc lập từ PV01. Chỉ tạo WAV và SRT nội bộ, không đổi tập đã duyệt."""
import json
import subprocess
import wave

from . import CACHE, OUT, digest, save
from .audit import require
from .editorial import line_checks
from .mix import TONES
from .namegate import pre
from .preview import source
from .score import mix
from .studio import subtitles
from .videoqa import sequence
from .vo import SCRIPTS

WORK = CACHE / "chien_quoc"
SCRIPT = SCRIPTS / "chien_quoc.txt"
MOVES = ("b3g3", "h6c6", "b9b0", "", "b0b9", "c7b9", "f0e1", "g9e7", "h6c6")


def prepare():
    src = OUT / "PV01.timeline.json"
    tl = json.loads(src.read_text())
    game = source(tl)
    sequence(tl, game)
    line_checks(tl, game, OUT / "first-deep")
    plan = dict(style="M", delivery="chien_quoc", format="short", source=tl["source"],
                players=tl["players"], result=tl["result"], scenes=[])
    rows = SCRIPT.read_text().splitlines()
    for i, (line, move) in enumerate(zip(rows, MOVES, strict=True), 14):
        index, tone, text = line.split("|", 2)
        scene = tl["scenes"][i]
        require(int(index) == i and scene["move"] == move, "Sai đoạn cờ PV01")
        scene.update(text=text, role=TONES[tone], tone=tone, theme="C" if tone == "C" else "B")
        plan["scenes"].append(scene)
    WORK.mkdir(exist_ok=True, parents=True)
    save(WORK / "script.json", plan)
    pre(WORK / "script.json")
    return plan, game, digest(src)


def audition():
    plan, game, src_hash = prepare()
    audio = WORK / "chien-quoc.wav"
    mix(plan, audio)
    # Đoạn nghe thử theo lượt 12–17, không phải tập M dài. Kiểm đủ đường đi,
    # biến, FEN, khung, phụ đề và MultiPV của đoạn vừa phối.
    segment = {k: plan[k] for k in ("players", "result", "frames", "scenes", "brand_intro") if k in plan}  # Short mở bằng intro Shorts
    logic = sequence(segment, game)
    proof = line_checks(segment, game, OUT / "first-deep")
    require(logic == dict(main=6, variation=2, returns=1) and len(proof) == 1, "Sai biến")
    save(WORK / "timeline.json", plan)
    pre(WORK / "timeline.json")
    audio.with_suffix(".srt").write_text(subtitles(plan["scenes"]))
    metrics = dict(seconds=plan["frames"]/30, mix=plan["mix"], logic=logic,
                   source_sha256=src_hash, script_sha256=digest(SCRIPT), audio_sha256=digest(audio))
    save(WORK / "mix.json", metrics)
    return metrics


def master_audio():
    """Đo từng bản nghe, không thay thế các cổng giao MP4."""
    from .master import measure
    from .namegate import asr_video, digest_text, require_clean, srt_lines

    source_wav = WORK / "chien-quoc.wav"
    target = WORK / "chien-quoc-master.wav"
    srt = source_wav.with_suffix(".srt")
    metrics = json.loads((WORK / "mix.json").read_text())
    require(metrics["audio_sha256"] == digest(source_wav) and metrics["script_sha256"] == digest(SCRIPT),
            "Lời hoặc WAV thay đổi")
    require_clean(srt_lines(srt), "SRT")
    gain = 5.5
    for _ in range(6):
        filt = (f"aresample=192000,volume={gain:.3f}dB,"
                "alimiter=limit=0.8:attack=2:release=95:level=false:latency=true,aresample=48000")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-y", "-i", str(source_wav),
                        "-af", filt, "-ar", "48000", "-c:a", "pcm_s16le", str(target)], check=True)
        loud, peak = measure(target)
        if abs(loud + 14) <= 0.35 and peak <= -1:
            break
        gain += -14 - loud
    else:
        raise ValueError("Mức âm ngoài chuẩn")
    with wave.open(str(target)) as stream:
        samples, hz = stream.getnframes(), stream.getframerate()
        require(hz == 48000 and samples == round(metrics["seconds"] * hz), "Độ dài tiếng")
    hits, segments = asr_video(target, 4)
    require(not hits and segments, "Cần kiểm tra tên MC trong tiếng")
    metrics.update(master_sha256=digest(target), srt_sha256=digest(srt), lufs=loud, peak_dbfs=peak,
                   samples=samples, hz=hz, asr_segments=len(segments), name_hits=0,
                   asr_text_sha256=digest_text(" ".join(t for _, _, t in segments)))
    save(WORK / "qa.json", metrics)
    return metrics


if __name__ == "__main__":
    import sys

    if "--prepare" in sys.argv:
        prepare()
    elif "--master" in sys.argv:
        print(json.dumps(master_audio()))
    else:
        print(json.dumps(audition()))
