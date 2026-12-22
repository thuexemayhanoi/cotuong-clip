"""Đóng gói chứng cứ cục bộ, loại MP4, âm thanh, trọng số và sách."""

import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from . import OUT, digest
from .audit import require
from . import namegate
from .import_game import APPROVED, EVIDENCE

MOVIES = ("PV01", "S02", "S03", "S04")


def bundle():
    films = []
    files = [
        Path(s)
        for s in [
            "README.md",
            "BENCHMARK.md",
            "QA-V5.md",
            "CHECKPOINT.md",
            "KLIB-V5.md",
            "LICENSE_REGISTER.md",
        ]
    ]
    files.extend(
        OUT / s
        for s in [
            "MASTER_MATRIX.xlsx",
            "SOURCE_REGISTER.xlsx",
            "knowledge.sqlite",
            "knowledge.counts.json",
            "krk-summary.json",
            "ranking.json",
            "editorial.json",
            "games.qa.json",
            "levels.json",
            "xqf-summary.json",
            "test-final.log",
        ]
    )
    editorial = {r["code"]: r for r in json.loads((OUT / "editorial.json").read_text())}
    for k in MOVIES:
        base = OUT / k
        quality = json.loads(base.with_suffix(".qa.json").read_text())
        meta = json.loads(base.with_suffix(".seo.json").read_text())
        sha = digest(base.with_suffix(".mp4"))
        require(namegate.passed(base.with_suffix(".mp4")), "QA Gate tên MC chưa PASS: " + k)
        require(sha == quality["sha256"] == meta["sha256"], "Sai phim " + k)
        require(meta["thumbnail_sha256"] == digest(base.with_suffix(".jpg")), "Sai bìa")
        for ext, key in [(".srt", "srt"), (".json", "script"), (".timeline.json", "timeline")]:
            require(
                digest(base.with_suffix(ext)) == editorial[k][key + "_sha256"], "Sai tệp " + ext
            )
        films.append(sha + "  " + k + ".mp4")
        files.extend(
            base.with_suffix(ext)
            for ext in [".srt", ".jpg", ".json", ".timeline.json", ".qa.json", ".seo.json"]
        )
        if base.with_suffix(".timing.json").is_file():
            files.append(base.with_suffix(".timing.json"))
    mobile = OUT / "PV01-mobile.mp4"
    if mobile.is_file():
        films.append(digest(mobile) + "  " + mobile.name)
    (OUT / "video.sha256").write_text("\n".join(films) + "\n")
    files.append(OUT / "video.sha256")
    for name, src in dict(APPROVED, control="control").items():
        folder = OUT / src
        require(
            digest(folder / "seal.json") == digest(EVIDENCE / (name + ".sha256.json")), "Sai bản kê"
        )
        files.append(folder / "seal.json")
        for f, sha in json.loads((folder / "seal.json").read_text()).items():
            require(digest(folder / f) == sha, "Sai niêm phong")
            files.append(folder / f)
    for folder in ["first-deep", "return-deep", "masters-deep", "compared"]:
        files.extend(p for p in sorted((OUT / folder).iterdir()) if p.suffix in (".json", ".uci"))
    files += [
        OUT / "cpu/measurements.json",
        OUT / "control/review.json",
        EVIDENCE / "S05.stages.json",
        EVIDENCE / "S05.qa.json",
    ]
    target = OUT / "Phong-Van-QA.zip"
    temp = target.with_suffix(".new.zip")
    checks = []
    with ZipFile(temp, "w", ZIP_DEFLATED, compresslevel=6) as z:
        for p in files:
            require(not p.is_symlink() and p.is_file(), p)
            z.write(p)
            checks.append(digest(p) + "  " + str(p))
        z.writestr("SHA256SUMS", "\n".join(checks) + "\n")
    with ZipFile(temp) as z:
        require(z.testzip() is None and len(z.namelist()) == len(set(z.namelist())), "Lỗi ZIP")
    temp.replace(target)
    print(target, len(files), target.stat().st_size, digest(target))


if __name__ == "__main__":
    bundle()
