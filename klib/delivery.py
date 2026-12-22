"""Bìa từ mô hình nhân vật và bàn ở chính ván đấu, metadata chưa xuất bản."""

import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
from . import digest, save
from .studio import character, table, cream, gold, DARK, font, label, COL


def package(path):
    p = json.loads(path.with_suffix(".timeline.json").read_text())
    qa = json.loads(path.with_suffix(".qa.json").read_text())
    if digest(path) != qa["sha256"]:
        raise ValueError("MP4 khác bản đã kiểm")
    vertical = p.get("format") == "short"
    title = p["title"]
    names = p["players"]
    rows = p["scenes"]
    key = next(
        (
            x
            for x in reversed(rows)
            if x["kind"] == "main" and x["check"] and (vertical or x["ply"] <= 90)
        ),
        rows[len(rows) // 2],
    )
    im = Image.new("RGB", (1280, 720), DARK)
    for side, x in enumerate([0, 830]):
        pic = character(p, side, 6 + side * 12, 1).resize((450, 498), Image.Resampling.LANCZOS)
        im.paste(pic, (x, 31))
    d = ImageDraw.Draw(im)
    d.line((0, 27, 1280, 27), gold, 3)
    d.rectangle((0, 516, 1279, 719), fill="#071620")
    d.line((0, 514, 1280, 514), gold, 4)
    im.paste(table(key)(50).resize((440, 488), Image.Resampling.LANCZOS), (420, 27))
    for side, x in enumerate([210, 1070]):
        d.rounded_rectangle((x - 195, 447, x + 195, 506), 10, fill=DARK)
        label(d, x, 474, names[side], 39, COL[side], 1)
    label(
        d,
        640,
        578,
        title.upper(),
        min(87, int(1180 * 87 / font(87, 1).getlength(title.upper()))),
        gold,
        1,
    )
    label(d, 640, 677, "KỲ ĐÀI PHONG VÂN    /    AI ĐẤU AI", 32, cream)
    thumb = path.with_suffix(".jpg")
    im.save(thumb, quality=94, optimize=True)
    official = " • ".join([title, " gặp ".join(names), "AI đấu AI"])
    desc = (
        rows[0]["text"]
        + " "
        + ("Đoạn chiến thuật" if vertical else "Ván đấu trọn vẹn")
        + " tại Kỳ Đài Phong Vân. Quân đỏ do "
        + names[0]
        + " cầm. Quân đen do "
        + names[1]
        + " cầm."
    )
    if not vertical:
        desc += " Phần có viền xanh là biến minh họa được tính riêng bằng Fairy-Stockfish."
    chapters = []
    for c in rows:
        if c["kind"] != "main" or (chapters and chapters[-1]["title"] == c["label"]):
            continue
        sec = c["from_frame"] // 30
        if not chapters or sec - chapters[-1]["time"] >= 10:
            chapters.append(dict(time=sec, stamp=f"{sec // 60:02}:{sec % 60:02}", title=c["label"]))
    if vertical or len(chapters) < 3:
        chapters = []
    if chapters:
        chapters[0].update(time=0, stamp="00:00")  # YouTube cần chương đầu ở 0:00, gồm cả intro
    while chapters and qa["seconds"] - chapters[-1]["time"] < 10:
        chapters.pop()
    meta = dict(
        title=official,
        description=desc,
        tags=["#CoTuong", "#KyDaiPhongVan", "#Xiangqi"] + (["#Shorts"] if vertical else []),
        chapters=chapters,
        file=path.name,
        sha256=qa["sha256"],
        thumbnail=thumb.name,
        cover_ply=key["ply"],
        thumbnail_sha256=digest(thumb),
        release="REVIEW",
        manual=qa["manual"],
    )
    proof = path.with_suffix(".copyright.json")
    if proof.is_file():
        evidence = json.loads(proof.read_text())
        if evidence["sha256"] != qa["sha256"]:
            raise ValueError("Hồ sơ bản quyền khác MP4 đã kiểm")
        meta["copyright_video_id"] = evidence["video_id"]
    save(path.with_suffix(".seo.json"), meta)
    return meta


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        print(package(Path(arg))["title"])
