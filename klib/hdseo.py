"""Gói SEO cho loạt phim ván hiện đại HD (matrix 100 ván). Không đăng, không gọi mạng.

    python -m klib.hdseo pack HD007   → out/v5/goi_hd/HD007/{HD007.srt,.jpg,.json}

Tiêu đề, từ khóa, chữ bìa lấy từ klib/scripts/hd/seo.json; bối cảnh và nguồn lấy từ klib/records/HDxxx.json.
Gói phải qua cổng tên MC (chữ, phụ đề, OCR bìa) và video phải khớp sha256 đã qua cổng.
"""

import json, math, re, sys
from pathlib import Path
from . import digest
from .audit import require
from .namegate import hits, strings
from .seopack import cues, srt, check_srt, thumbnail, chapters, tags_within, tag_chars, clock, RESULT, voiced_ascii
from .ldseo import gate_package, site

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out/v5"
SEO = ROOT / "klib/scripts/hd/seo.json"
CHANNEL = "https://www.youtube.com/@kydaiphongvan"
GENERIC = ["cờ tướng", "ván cờ tướng hay", "cờ tướng đỉnh cao", "bình luận cờ tướng", "phân tích ván cờ tướng",
           "kỳ phổ cờ tướng", "cao thủ cờ tướng", "kỳ đài phong vân", "xiangqi", "chinese chess", "co tuong"]


def day(d):
    return "/".join(str(int(x)) for x in reversed(d.split("-"))) if d else None


def metadata(code, plan, timeline, qa, gate, ed, rec):
    red, black = plan["players"]
    r, b = rec["red"], rec["black"]
    plies, seconds = qa["plies_checked"], qa["seconds"]
    result = RESULT[plan["result"]]
    chap = chapters(timeline, seconds)
    where = ", ".join(x for x in [rec["event"], rec.get("place"), day(rec.get("date"))] if x)
    sites = sorted({s["site"] for s in rec["sources"]})
    line1 = f"Ván cờ tướng có thật: {red} (Đỏ) gặp {black} (Đen). {where}. Kết quả: {result} sau {math.ceil(plies / 2)} hiệp."
    about = f"Đỏ: {red} ({r['zh']}, {r['team']}). Đen: {black} ({b['zh']}, {b['team']}). Khai cuộc: {ed['opening']}."
    ctx = [f"{c['text']} (nguồn: {site(c['url']).replace('github.com', 'kho kỳ phổ trên GitHub')})" for c in rec.get("context", [])]
    notes = [f"Từng nước, điểm dừng và kết quả được đối chiếu ở {len(sites)} kho kỳ phổ: {', '.join(sites)}. Không loại trừ khả năng các kho cùng một gốc xa.",
             "Máy cờ Fairy-Stockfish NNUE chấm lại sau ván. Biến viền xanh là phương án của máy, không phải nước của ván thật.",
             "Lời bình do kênh tự viết, giọng đọc tổng hợp (TTS). Video không dùng ảnh, giọng hay lời của các kỳ thủ."]
    hashtags = ["#CờTướng", "#" + red.replace(" ", ""), "#" + black.replace(" ", ""), "#Xiangqi"]
    cta = f"Đăng ký kênh Kỳ Đài Phong Vân: {CHANNEL}"
    desc = "\n".join([line1, ed["angle"], "", about, "", "Bối cảnh:", *("- " + x for x in ctx), "",
                      "Mục lục:", *(f"{c['time']} {c['title']}" for c in chap), "",
                      "Nguồn và cách làm:", *("- " + x for x in notes), "", ed["ask"], cta, "", " ".join(hashtags)])
    names = [red, black]
    tags = tags_within([ed["keyword"], *ed["more"], f"{red} vs {black}", *names, *(f"cờ tướng {x}" for x in names),
                        r["zh"], b["zh"], *GENERIC, *(re.sub(r"[^a-z ]", "", voiced_ascii(x)) for x in names)])
    require(len(ed["title"]) <= 100 and len(desc) <= 5000 and len(chap) >= 3, ("Quá giới hạn YouTube", code, len(ed["title"]), len(desc)))
    return dict(code=code, youtube=dict(title=ed["title"], description=desc, tags=tags, category="20", language="vi"),
                seo=dict(keyword=ed["keyword"], playlist=ed["playlist"], cover=ed["cover"], pinned_comment=ed["ask"],
                         next=ed["next"], hashtags=hashtags, chapters=chap),
                file=dict(video=f"{code}_master.mp4", sha256=gate["sha256"], seconds=round(seconds, 1), duration=clock(round(seconds))),
                qa=dict(name_gate=gate["status"], plies=plies))


def pack(code):
    folder = OUT / "goi_hd" / code
    folder.mkdir(parents=True, exist_ok=True)
    read = lambda s: json.loads((OUT / f"{code}{s}").read_text())
    plan, timeline, qa, gate = read(".json"), read(".timeline.json"), read(".qa.json"), read(".namegate.json")
    require(gate["status"] == "PASS" and gate["sha256"] == digest(OUT / f"{code}_master.mp4"), ("Video chưa qua cổng hoặc khác bản đã kiểm", code))
    ed = json.loads(SEO.read_text())[code]
    rec = json.loads((ROOT / f"klib/records/{code}.json").read_text())
    items = cues(timeline, qa["seconds"])
    (folder / f"{code}.srt").write_text(srt(items), encoding="utf-8")
    ply = thumbnail(dict(plan, brand="Kỳ Đài Phong Vân"), timeline, ed["cover"], folder / f"{code}.jpg", ed.get("cover_ply"))
    meta = metadata(code, plan, timeline, qa, gate, ed, rec)
    gate_package(meta, items, folder / f"{code}.jpg")
    meta["qa"].update(srt=check_srt(items, qa["seconds"]), cover_ply=ply, tags_chars=tag_chars(meta["youtube"]["tags"]),
                      description_chars=len(meta["youtube"]["description"]))
    require(meta["qa"]["srt"]["overlaps"] == 0 and meta["qa"]["srt"]["within_video"], ("SRT lỗi", meta["qa"]["srt"]))
    (folder / f"{code}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(code, meta["file"]["duration"], meta["qa"]["srt"], len(meta["youtube"]["description"]))


if __name__ == "__main__":
    for c in sys.argv[2:]:
        pack(c)
