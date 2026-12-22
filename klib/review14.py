"""Kiểm các bản thử đã dựng và đóng gói duyệt cục bộ, không gọi mạng."""

from zipfile import ZipFile, ZIP_STORED, ZIP_DEFLATED
from pathlib import Path
import json, subprocess, re
from . import OUT, digest, save
from .audit import require
from .arts import export
from .duel import TARGET
from .story import game_for, HOME
from .vo import STYLES, ROLES, SCRIPTS
from .videoqa import sequence
from .studio import subtitles


def levels(path):
    data = subprocess.run(
        [
            "ffmpeg",
            "-nostats",
            "-hide_banner",
            "-i",
            str(path),
            "-vn",
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stderr.split("Summary:")[-1]
    numbers = [
        float(re.search(pattern, data).group(1))
        for pattern in [r"I:\s+(-?[\d.]+) LUFS", r"LRA:\s+([\d.]+) LU", r"Peak:\s+(-?[\d.]+) dBFS"]
    ]
    return dict(zip(("lufs", "range_lu", "peak_db_tp"), numbers))


def report():
    result = {}
    reference = None
    game = game_for("rapid/first")
    for k, (name, voice, bpm, _) in STYLES.items():
        path = TARGET / (k + ".mp4")
        qa = json.loads(path.with_suffix(".qa.json").read_text())
        plan = json.loads(path.with_suffix(".timeline.json").read_text())
        cs = plan["scenes"]
        require(
            qa["sha256"] == digest(path) and qa["frames"] == 2400 and plan["style"] == k,
            "Sai bản dựng",
        )
        sequence(plan, game)
        require(path.with_suffix(".srt").read_text() == subtitles(cs), "Phụ đề")
        require(len(set(c["text"] for c in cs)) == len(cs), "Lặp câu")
        projection = [
            [
                c[x]
                for x in (
                    "from_frame",
                    "to_frame",
                    "hit_frame",
                    "before",
                    "after",
                    "role",
                    "kind",
                    "move",
                    "marks",
                )
            ]
            for c in cs
        ]
        if reference is not None:
            require(reference == projection, "Lệch các bản dựng")
        reference = projection
        duration = {
            r: sum(c["to_frame"] - c["from_frame"] for c in cs if c["role"] == r) / 30
            for r in ROLES
        }
        require(list(duration.values()) == [48, 24, 8], "Tỷ lệ cảnh")
        voice_seconds = {
            r: round(sum(c["voice_samples"] for c in cs if c["role"] == r) / 48000, 3)
            for r in ROLES
        }
        result[k] = dict(
            style=name,
            preset=voice,
            bpm=bpm,
            scene_seconds=duration,
            voice_seconds=voice_seconds,
            audio=levels(path),
            render_seconds=json.loads(path.with_suffix(".timing.json").read_text()),
            qa=qa,
        )
    save(TARGET / "compare.json", dict(clips=result, lines=plan["lines"], approval="REVIEW"))
    export(TARGET / "chieu.csv")
    print("3 × 2.400 khung, cùng trục thời gian và bàn cờ")


def bundle():
    report()
    files = [TARGET / s for s in ("compare.json", "chieu.csv")]
    for k in STYLES:
        files.extend(
            TARGET / (k + ext)
            for ext in (".srt", ".json", ".timeline.json", ".timing.json", ".qa.json")
        )
    files.extend(
        OUT / "rapid/first" / k
        for k in ("black.uci", "red.uci", "seal.json", "game.json", "game.pgn")
    )
    files.extend(OUT / "first-deep" / k for k in ("042.json", "045.json", "analyse0.uci"))
    files.extend(
        (HOME / "evidence" / (k + ".pgn")).relative_to(Path.cwd()) for k in ("return", "masters")
    )
    files.extend(
        [
            Path("klib/evidence/CP14/MASTER_MATRIX.xlsx"),
            Path("klib/evidence/CP14/analysis.sha256.json"),
            Path("klib/evidence/CP14/benchmark.json"),
            Path("klib/evidence/first.pgn"),
            Path("klib/evidence/CP14/regression.txt"),
            Path("QA-CP14.md"),
            Path("BENCHMARK.md"),
            Path("CHECKPOINT.md"),
        ]
    )
    files.extend(sorted(p.relative_to(Path.cwd()) for p in SCRIPTS.glob("*.txt")))
    videos = [TARGET / (k + ".mp4") for k in STYLES]
    dest = TARGET / "Phong-Van-CP14.zip"
    with ZipFile(dest, "w", compression=ZIP_DEFLATED) as z:
        for p in files + videos:
            z.write(p, compress_type=ZIP_STORED if p in videos else ZIP_DEFLATED)
        html = SCRIPTS / "review.html"
        z.write(html, "index.html")
        z.writestr(
            "SHA256SUMS",
            "".join(f"{digest(p)}  {p}\n" for p in files + videos)
            + f"{digest(html)}  index.html\n",
        )
    with ZipFile(dest) as z:
        require(z.testzip() is None, "Lỗi ZIP")
    print(dest, digest(dest))


if __name__ == "__main__":
    bundle()
