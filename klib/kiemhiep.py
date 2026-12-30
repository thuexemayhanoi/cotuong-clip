"""Loạt "Kiếm Hiệp Kỳ Đài" (KH001–KH200): ván danh thủ có thật, lời bình kiểu kiếm hiệp, phim chưởng.

Lời viết gọn ở klib/scripts/kh/<MÃ>.txt, máy bung ra đúng khuôn tập dài (klib/scripts/ep):
    #title, #chapters lượt=tên|…, #windows a-b|…, #pauses lượt=giây|…
    lượt|mã|lời      mã A/B/C như longform; "@" được thay bằng ký hiệu nước đi của lượt đó, lấy từ kỳ phổ
    >lượt|nước nước|câu 1|câu 2|câu trở về      nhánh "Nếu đổi nước" (phải có trong lượt đo sâu)

Theo ý chủ kênh 31/12/2026: hạn chế nhắc tới máy. Lời không nêu điểm máy; mô tả video vẫn ghi rõ máy chấm sau ván.

    python -m klib.kiemhiep bung KH008    # ghi ep/KH008.txt, ep/KH008.json rồi kiểm
    python -m klib.kiemhiep pack KH008    # sau khi qua namegate: SRT, JPG, JSON vào klib/scripts/kh/goi/KH008/
"""
import json
import re
import sys
from pathlib import Path
from engine import START, step
from .audit import require

HERE = Path(__file__).parent / "scripts"
MACHINE = re.compile(r"\bmáy (chấm|khen|ghi|thích|chọn|muốn|đánh giá|tính|thử)\b", re.I)


def bung(code):
    from .longform import EP, notation

    rec = json.loads((Path(__file__).parent / "records" / f"{code}.json").read_text())
    fen, fens = START, [START]
    for m in rec["moves"]:
        fen = step(fen, m)
        fens.append(fen)
    head, lines, branches = {}, [], {}
    for raw in (HERE / "kh" / f"{code}.txt").read_text().splitlines():
        if not raw.strip():
            continue
        if raw[0] == "#":
            k, v = raw[1:].split(" ", 1)
            head[k] = v
        elif raw[0] == ">":
            n, line, *texts = raw[1:].split("|")
            require(len(texts) == 3, ("Nhánh cần 3 câu", n))
            branches[n] = dict(line=line.split(), text=texts[:2], back=texts[2])
        else:
            n, tone, text = raw.split("|")
            if "@" in text:
                text = text.replace("@", notation(fens[int(n) - 1], rec["moves"][int(n) - 1]))
            require(not MACHINE.search(text), ("Chủ kênh yêu cầu hạn chế nhắc máy", n))
            lines.append(f"{n}|{tone}|{text}")
    pairs = lambda s: [x.split("=") for x in s.split("|")] if s else []
    old = EP / f"{code}.json"
    keep = json.loads(old.read_text()) if old.exists() else {}
    data = dict(code=code, source=f"history/{code}", history=code, brand="Kỳ Đài Phong Vân", title=head["title"], opening="",
                seconds=[900, 1500], whole_film=True, chapters=dict(pairs(head["chapters"])),
                windows=[[int(x) for x in w.split("-")] for w in head["windows"].split("|")],
                pauses={k: int(v) for k, v in pairs(head.get("pauses"))}, branches=branches)
    if keep.get("alternatives"):
        data["alternatives"] = keep["alternatives"]
    (EP / f"{code}.txt").write_text("\n".join(lines) + "\n")
    old.write_text(json.dumps(data, ensure_ascii=False, indent=1))


def pack(code):
    """SRT, JPG, JSON của một phim vào klib/scripts/kh/goi/<MÃ>/ (đẩy lên repo được, không có MP4)."""
    from . import OUT, hdseo

    hdseo.SEO = HERE / "kh" / "seo.json"
    hdseo.pack(code)
    src, dst = OUT / "goi_hd" / code, HERE / "kh" / "goi" / code
    dst.mkdir(parents=True, exist_ok=True)
    for name in (f"{code}.srt", f"{code}.jpg", f"{code}.json"):
        (dst / name).write_bytes((src / name).read_bytes())


def do(code, limit=16):
    """Đo sâu ít lượt hơn longform (16 thay vì 36): đủ cho 12 nhánh, đỡ nửa thời gian máy."""
    from . import longform as L

    g = L.game(L.spec(code))
    L.deep(code, sorted(L.candidates(g, limit)), 2)


def soi(code):
    """Gom hết lỗi lời viết trong một lượt, thay vì dừng ở lỗi đầu."""
    from . import longform as L

    errors, keep = [], L.require

    def gather(ok, label):
        if not ok and any(x in str(label) for x in ("Thiếu điểm", "Tìm kiếm sâu")):
            raise ValueError(label)  # longform tự bỏ qua lượt đo dở
        ok or errors.append(label)

    L.require = gather
    try:
        got = L.check(code)
        for tone, low, high in (("A", 0.56, 0.64), ("B", 0.275, 0.34), ("C", 0.073, 0.12)):
            if not low <= got["share"][tone] <= high:  # tỷ lệ đo trên tiếng thật lệch lời khoảng 1,5 điểm
                errors.append(("Tỷ lệ nên nằm trong", tone, low, high, got["share"][tone]))
        if got["seconds"] < 935:  # dựng thật ngắn hơn ước lượng khoảng 3%, luật tập dài cần đủ 900 giây
            errors.append(("Ước thời lượng nên từ 935 giây", got["seconds"]))
    except Exception as e:
        errors.append(("dừng giữa chừng", repr(e)[:200]))
    finally:
        L.require = keep
    return errors


if __name__ == "__main__":
    from .longform import check, check_opening

    if sys.argv[1] == "do":
        for code in sys.argv[2:]:
            do(code)
        sys.exit()
    if sys.argv[1] == "pack":
        for code in sys.argv[2:]:
            pack(code)
        sys.exit()
    for code in sys.argv[2:]:
        bung(code)
        errors = soi(code)
        if errors:
            print(code, len(errors), "lỗi", *errors, sep="\n  ")
            continue
        print(code, "giới thiệu", check_opening(code), "giây")
        print(json.dumps(check(code), ensure_ascii=False))
