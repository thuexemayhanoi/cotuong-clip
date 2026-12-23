"""Gói SEO trước khi đăng cho từng video: SRT căn theo mẫu tiếng, bìa JPG, JSON metadata.

Không đăng, không gọi mạng. Mỗi gói phải qua cổng tên MC (chữ, phụ đề, OCR bìa).
python -m klib.seopack out/v5/goi  → out/v5/goi/NN_CODE/{NN_CODE.srt,.jpg,.json}
"""

import json, math, re, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
from . import digest
from .namegate import hits, strings, ocr
from .speech import voiced
from .vo import raw
from .studio import character, table, cream, gold, DARK, font, label, COL, RATE

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "out/v5"
ORDER = ["PV01M", "C01", "C02", "B01", "B02"] + [f"TH{i:02}" for i in range(1, 21)]
RELEASE = "TH03 TH01 TH06 TH07 TH02 TH04 TH08 TH09 TH05 TH11 TH10 TH12 TH14 TH13 TH15 TH17 TH16 TH18 TH19 TH20".split()
LINE, CUE = 42, 80
RESULT = {"1-0": "Đỏ thắng", "0-1": "Đen thắng", "1/2-1/2": "hòa"}
GENERIC_TH = ["ván cờ tướng kinh điển", "trận cờ tướng kinh điển", "kỳ phổ cờ tướng",
              "cờ tướng trung quốc", "phân tích ván cờ tướng", "cờ tướng hay nhất",
              "giải cờ tướng trung quốc", "lịch sử cờ tướng", "tam hùng kỳ đài",
              "kỳ đài phong vân", "xiangqi", "chinese chess", "co tuong"]
GENERIC_AI = ["cờ tướng ai vs ai", "cờ tướng máy tính", "phân tích ván cờ tướng",
              "bình luận cờ tướng", "kỳ đài phong vân", "fairy-stockfish", "xiangqi ai", "co tuong"]


def stamp(t, comma=True):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02}{',' if comma else '.'}{ms:03}"


def clock(sec):
    sec = int(sec)
    h, r = divmod(sec, 3600)
    return f"{h}:{r // 60:02}:{r % 60:02}" if h else f"{r // 60}:{r % 60:02}"


# ---------- Phụ đề ----------

def split(text, limit=CUE):
    """Chia câu dài thành các đoạn ≤ limit ký tự, ưu tiên sau dấu câu, cân hai nửa."""
    text = " ".join(text.split())
    words = text.split(" ")
    if len(text) <= limit and (len(text) <= LINE or any(
            max(len(" ".join(words[:i])), len(" ".join(words[i:]))) <= LINE for i in range(1, len(words)))):
        return [text]
    if len(words) == 1:
        return [text]
    best = None
    for i in range(1, len(words)):
        left, right = " ".join(words[:i]), " ".join(words[i:])
        punct = words[i - 1][-1] in ",;:.?!"
        cost = max(len(left), len(right)) - (25 if punct else 0)
        if best is None or cost < best[0]:
            best = (cost, i)
    i = best[1]
    return split(" ".join(words[:i]), limit) + split(" ".join(words[i:]), limit)


def wrap(text, limit=LINE):
    """Tối đa 2 dòng ≤ limit; không tách giữa hai chữ viết hoa liền nhau (tên riêng), ưu tiên sau dấu câu."""
    if len(text) <= limit:
        return [text]
    words = text.split(" ")

    def cost(i):
        left, right = " ".join(words[:i]), " ".join(words[i:])
        name = words[i - 1][:1].isupper() and words[i][:1].isupper() and words[i - 1][-1] not in ",;:.?!"
        return (max(len(left), len(right)) > limit, abs(len(left) - len(right))
                + 40 * name - 12 * (words[i - 1][-1] in ",;:"))

    pick = min(range(1, len(words)), key=cost)
    return [" ".join(words[:pick]), " ".join(words[pick:])]


def speech_shape(path, scale):
    """Đầu, cuối tiếng nói và các chỗ ngắt hơi (giây, đã nhân hệ số atempo)."""
    hz, a = wavfile.read(path)
    a = a.astype(float) / (32768 if a.dtype == np.int16 else 1)
    n = hz // 100
    rms = np.sqrt(np.mean(a[: len(a) // n * n].reshape(-1, n) ** 2, axis=1))
    on = rms > max(0.08 * np.percentile(rms, 95), 1e-4)
    idx = np.flatnonzero(on)
    if not len(idx):
        return 0.0, len(a) / hz * scale, []
    first, last = idx[0], idx[-1]
    pauses, run = [], 0
    for k in range(first, last + 1):
        if not on[k]:
            run += 1
        else:
            if run >= 9:
                pauses.append((k - run / 2) / 100 * scale)
            run = 0
    return first / 100 * scale, (last + 1) / 100 * scale, pauses


def cues(timeline, seconds):
    out = []
    scenes = [c for c in timeline["scenes"] if c["text"]]
    for j, c in enumerate(scenes):
        base = c["voice_start"] / RATE
        length = c["voice_samples"] / RATE
        path = raw(timeline["style"], c["role"], c["text"])
        hz, a = wavfile.read(path)
        lo, hi, pauses = speech_shape(path, length / (len(a) / hz))
        chunks = split(c["text"])
        weights = [max(1, len(voiced(x).split())) for x in chunks]
        bounds, total, acc = [lo], sum(weights), 0
        for w in weights[:-1]:
            acc += w
            guess = lo + (hi - lo) * acc / total
            near = [p for p in pauses if abs(p - guess) <= 0.6 and p > bounds[-1] + 0.6]
            bounds.append(min(near, key=lambda p: abs(p - guess)) if near else guess)
        bounds.append(hi)
        nxt = scenes[j + 1]["voice_start"] / RATE if j + 1 < len(scenes) else seconds
        for k, x in enumerate(chunks):
            start = base + bounds[k] - (0.10 if k == 0 else 0.08)  # đo bằng ASR: lời vào sớm ~0,05–0,1 giây
            end = base + bounds[k + 1] + (0.35 if k == len(chunks) - 1 else 0)
            out.append([max(start, 0), min(end, nxt - 0.04, seconds - 0.01), x])
    for k in range(1, len(out)):  # không chồng lấn: cắt đuôi câu trước
        out[k][0] = max(out[k][0], out[k - 1][0] + 0.3)
        out[k - 1][1] = min(out[k - 1][1], out[k][0])
    return out


def srt(items):
    return "".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n" + "\n".join(wrap(t)) + "\n\n"
                   for i, (a, b, t) in enumerate(items, 1))


def check_srt(items, seconds):
    lines = [l for _, _, t in items for l in wrap(t)]
    dur = [b - a for a, b, _ in items]
    cps = [len(t) / max(b - a, 0.01) for a, b, t in items]
    bad = [i for i in range(1, len(items)) if items[i][0] < items[i - 1][1] - 1e-6]
    return dict(cues=len(items), max_line=max(map(len, lines)), max_lines=max(len(wrap(t)) for *_, t in items),
                min_seconds=round(float(min(dur)), 2), max_cps=round(float(max(cps)), 1), overlaps=len(bad),
                last_end=round(float(items[-1][1]), 2), within_video=bool(items[-1][1] <= seconds))


# ---------- Bìa ----------

def key_scene(rows):
    return next((x for x in reversed(rows) if x["kind"] == "main" and x["check"] and x["ply"] <= 90),
                rows[len(rows) // 2])


def fit(text, size, width, bold=1):
    return min(size, int(width * size / font(size, bold).getlength(text)))


def thumbnail(plan, timeline, hook, path, ply=None):
    """`ply`: lượt được chọn tay khi chữ trên bìa nói về một nước cụ thể; để trống thì lấy nước chiếu cuối cùng trong 90 lượt đầu."""
    h = plan.get("history")
    rows = timeline["scenes"]
    key = key_scene(rows) if ply is None else next(
        c for c in rows if c["kind"] == "main" and c.get("move") and c["ply"] == ply)
    im = Image.new("RGB", (1280, 720), DARK)
    for side, x in enumerate([0, 830]):
        pic = character(plan, side, 6 + side * 12, 1).resize((450, 498), Image.Resampling.LANCZOS)
        im.paste(pic, (x, 31))
    d = ImageDraw.Draw(im)
    d.line((0, 27, 1280, 27), gold, 3)
    d.rectangle((0, 516, 1279, 719), fill="#071620")
    d.line((0, 514, 1280, 514), gold, 4)
    im.paste(table(key)(50).resize((440, 488), Image.Resampling.LANCZOS), (420, 27))
    names = plan["players"]
    for side, x in enumerate([210, 1070]):
        d.rounded_rectangle((x - 195, 447, x + 195, 506), 10, fill=DARK)
        label(d, x, 474, names[side], fit(names[side], 39, 370), COL[side], 1)
    label(d, 640, 582, hook, fit(hook, 96, 1200), gold, 1)
    sub = (f"{plan.get('brand', 'Tam Hùng Kỳ Đài').upper()}   ·   KỲ PHỔ THẬT {h.get('year') or (h.get('era') or '').upper()}" if h
           else "KỲ ĐÀI PHONG VÂN   ·   AI ĐẤU AI")
    label(d, 640, 677, sub, 32, cream)
    im.save(path, quality=92, optimize=True)
    return key["ply"]


# ---------- Metadata ----------

def chapters(timeline, seconds):
    out = []
    for c in timeline["scenes"]:
        if c["kind"] != "main" or (out and out[-1]["title"] == c["label"]):
            continue
        sec = c["from_frame"] // 30
        if not out or sec - out[-1]["seconds"] >= 10:
            out.append(dict(seconds=sec, time=clock(sec), title=c["label"]))
    while out and seconds - out[-1]["seconds"] < 10:
        out.pop()
    out[0].update(seconds=0, time="0:00")
    return out


def tag_chars(tags):
    return sum(len(t) + (2 if " " in t else 0) for t in tags) + max(len(tags) - 1, 0)


def tags_within(tags, limit=500):
    seen, out = set(), []
    for t in tags:
        t = t.strip().lower() if not re.search(r"[\u4e00-\u9fff]", t) else t.strip()
        if t and t not in seen and tag_chars(out + [t]) <= limit:
            seen.add(t)
            out.append(t)
    return out


def sites(record):
    names = []
    for s in record["sources"]:
        s = s if isinstance(s, str) else (s.get("site") or s.get("name") or "")
        s = s.split("/")[0]
        if s and s not in names:
            names.append(s)
    return names


def metadata(n, code, plan, timeline, qa, gate, ed, record, context=(), more_notes=(), research=None):
    """context (câu bối cảnh đã kiểm), more_notes và research chỉ dùng cho gói TH21–TH38 của ldseo; bỏ trống thì như cũ."""
    seconds = qa["seconds"]
    plies = qa["plies_checked"]
    red, black = plan["players"]
    result = RESULT[plan["result"]]
    chap = chapters(timeline, seconds)
    toc = "\n".join(f"{c['time']} {c['title']}" for c in chap)
    if record:
        rz, bz = record["red"], record["black"]
        about = (f"Tập trong loạt Tam Hùng Kỳ Đài, tái hiện ván cờ tướng có thật. "
                 f"Đỏ: {red} ({rz['zh']}, đội {rz['team']}). Đen: {black} ({bz['zh']}, đội {bz['team']}). "
                 f"Sự kiện: {record['event']}"
                 + (f", {record['place']}" if record.get("place") and record["place"] not in record["event"] else "")
                 + f". Kết quả theo kỳ phổ: {result} sau {plies} lượt ({math.ceil(plies / 2)} hiệp).")
        src = sites(record)
        from .history import single
        notes = [f"Kỳ phổ theo một nguồn ({', '.join(src)}), chưa có nguồn thứ hai đối chiếu đủ ván." if single(record) else
                 f"Kỳ phổ được đối chiếu từng nước, điểm dừng và kết quả với ít nhất 2 nguồn khác nhau: {', '.join(src)}."]
        if single(record):
            notes.append("Năm và kết quả theo kho kỳ phổ này; tên giải và bối cảnh theo kho hoặc theo các nguồn ghi ở mục Bối cảnh.")
        elif "theo sách" in record["event"] or record.get("date") is None:
            notes.append("Ngày, tên giải hoặc nơi đấu không đủ hai nguồn thì video không khẳng định; chỗ nào theo một nguồn sách đã ghi rõ.")
        notes += ["Phân tích sau ván bằng Fairy-Stockfish NNUE chạy cục bộ. Nhánh viền xanh là biến minh họa, không thay đổi kỳ phổ gốc.",
                  "Lời bình do kênh tự viết, giọng đọc tổng hợp (TTS). Video không dùng ảnh, giọng hay lời trích của các kỳ thủ."]
        series, playlist = "Tam Hùng Kỳ Đài", "Tam Hùng Kỳ Đài · Ván cờ tướng có thật của Hồ Vinh Hoa, Dương Quan Lân, Vương Gia Lương"
        line1 = f"Ván cờ tướng có thật: {red} (Đỏ) gặp {black} (Đen), {record['year']}."
        cta = "Xem trọn loạt trong playlist Tam Hùng Kỳ Đài và đăng ký kênh để theo dõi các ván cờ tướng kinh điển tiếp theo."
        names = [red, black]
        tags = [ed["keyword"], f"{red} vs {black}", f"{black} vs {red}", red, black,
                *(f"cờ tướng {x}" for x in names), rz["zh"], bz["zh"]] + GENERIC_TH + \
               [re.sub(r"[^a-z ]", "", voiced_ascii(x)) for x in names]
        hashtags = ["#CờTướng", "#" + red.replace(" ", ""), "#" + black.replace(" ", ""), "#TamHùngKỳĐài"]
        intent = "Thông tin/giải trí: xem lại và hiểu ván cờ tướng kinh điển có thật giữa các danh thủ."
        facts = dict(red=red, red_zh=rz["zh"], red_team=rz["team"], black=black, black_zh=bz["zh"],
                     black_team=bz["team"], event=record["event"], year=record["year"],
                     place=record.get("place"), date=record.get("date"), result=plan["result"],
                     plies=plies, sources=src)
    else:
        about = (f"Ván cờ tướng AI đấu AI tại Kỳ Đài Phong Vân. Xích Long cầm quân Đỏ, Huyền Cơ cầm quân Đen; "
                 f"cả hai là tên vai của máy cờ, không phải người thật. Kết quả: {result} sau {plies} lượt "
                 f"({math.ceil(plies / 2)} hiệp).")
        notes = ["Mọi nước sau thế xuất phát do máy tự chọn, kênh không sửa nước đi; biên bản ván được niêm phong để kiểm lại.",
                 "Nhánh viền xanh là biến minh họa tính riêng bằng Fairy-Stockfish NNUE.",
                 "Lời bình do kênh tự viết, giọng đọc tổng hợp (TTS)."]
        series, playlist = "Kỳ Đài Phong Vân", "Kỳ Đài Phong Vân · Cờ tướng AI đấu AI"
        line1 = f"Cờ tướng AI đấu AI: Xích Long (Đỏ) gặp Huyền Cơ (Đen), {result} sau {plies} lượt."
        cta = "Đăng ký kênh Kỳ Đài Phong Vân để xem thêm ván AI đấu AI, khai cuộc và cờ thế."
        tags = [ed["keyword"]] + ed.get("extra_tags", []) + GENERIC_AI
        hashtags = ed["hashtags"]
        intent = "Học cờ: khai cuộc, cờ thế và cách máy chấm từng phương án."
        facts = dict(red=red, black=black, players_are="tên vai của máy cờ (AI đấu AI)",
                     result=plan["result"], plies=plies)
    tags = tags_within(tags + ed.get("extra_tags", []))
    background = ["Bối cảnh (theo nguồn):", *("- " + x for x in context), ""] if context else []
    desc = "\n".join([line1, ed["angle"], "", about, "", *background, "Mục lục:", toc, "",
                      "Nguồn và cách làm:", *("- " + x for x in [*notes, *more_notes]), "",
                      ed["ask"], cta, "", " ".join(hashtags[:4])])
    return dict(
        stt=n, code=code, series=series,
        youtube=dict(
            snippet=dict(title=ed["title"], description=desc, tags=tags, categoryId="20",
                         defaultLanguage="vi", defaultAudioLanguage="vi"),
            status=dict(privacyStatus="private", madeForKids=False, selfDeclaredMadeForKids=False,
                        license="youtube", embeddable=True, containsSyntheticMedia=False),
        ),
        seo=dict(primary_keyword=ed["keyword"], secondary_keywords=tags[1:8], search_intent=intent,
                 hashtags=hashtags[:4], chapters=chap, playlist=playlist, thumbnail_text=ed["hook"],
                 pinned_comment=ed["ask"], cta=cta,
                 keyword_research=research or dict(source="YouTube Autocomplete (vi, VN)", date="2026-12-17",
                                                   note="Gợi ý tìm kiếm thật, không có lượng tìm kiếm.")),
        facts=facts,
        file=dict(video=f"{code}_master.mp4", sha256=gate["sha256"], seconds=round(seconds, 1),
                  duration=clock(round(seconds)), resolution="1920x1080"),
        qa=dict(name_gate=gate["status"], plies_checked=plies,
                min_audio_correlation=round(qa["min_audio_correlation"], 4)),
        notes=dict(category="Đề xuất 20 (Gaming); có thể chọn 27 (Education). CHỜ DUYỆT.",
                   made_for_kids="Đề xuất: không dành cho trẻ em. CHỜ DUYỆT.",
                   synthetic_media="Giọng đọc tổng hợp nhưng không mô phỏng người thật; đề xuất không bật nhãn nội dung chỉnh sửa/tổng hợp. CHỜ DUYỆT.",
                   privacy="Tải lên ở chế độ riêng tư; không tự đăng."),
        blockers=ed.get("blockers", []),
        post_publish=["Ghim bình luận: " + ed["ask"],
                      "Thêm vào playlist: " + playlist,
                      "End screen và cards trỏ tới tập kế tiếp đã công khai",
                      "Kiểm tra hiển thị, phụ đề và số liệu sau 24–72 giờ"],
        release="REVIEW, chưa đăng",
    )


def voiced_ascii(s):
    import unicodedata
    s = s.replace("đ", "d").replace("Đ", "D")
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def build(dest):
    dest = Path(dest)
    editorial = json.loads((ROOT / "scripts/seo.json").read_text())
    report = []
    keywords = [editorial[c]["keyword"] for c in ORDER]
    if len(set(keywords)) != len(keywords):
        raise ValueError("Trùng từ khóa chính giữa các video")
    for n, code in enumerate(ORDER, 1):
        name = f"{n:02}_{code}"
        folder = dest / name
        folder.mkdir(parents=True, exist_ok=True)
        plan = json.loads((OUT / f"{code}.json").read_text())
        timeline = json.loads((OUT / f"{code}.timeline.json").read_text())
        qa = json.loads((OUT / f"{code}.qa.json").read_text())
        gate = json.loads((OUT / f"{code}.namegate.json").read_text())
        if gate["status"] != "PASS" or gate["sha256"] != digest(OUT / f"{code}_master.mp4"):
            raise ValueError("Video chưa qua cổng tên MC hoặc khác bản đã kiểm: " + code)
        record = json.loads((ROOT / f"records/{code}.json").read_text()) if code.startswith("TH") else None
        ed = editorial[code]
        items = cues(timeline, qa["seconds"])
        text = srt(items)
        (folder / f"{name}.srt").write_text(text, encoding="utf-8")
        cover = thumbnail(plan, timeline, ed["hook"], folder / f"{name}.jpg")
        meta = metadata(n, code, plan, timeline, qa, gate, ed, record)
        meta["file"].update(subtitles=f"{name}.srt", subtitles_sha256=digest(folder / f"{name}.srt"),
                            thumbnail=f"{name}.jpg", thumbnail_sha256=digest(folder / f"{name}.jpg"),
                            cover_ply=cover)
        meta["release_order"] = RELEASE.index(code) + 1 if code in RELEASE else None
        sq = check_srt(items, qa["seconds"])
        # Cổng tên MC trên toàn gói: chữ JSON, từng dòng phụ đề, OCR bìa.
        found = [t for _, t in strings(meta) if hits(t)]
        found += [t for *_, t in items if hits(t)]
        seen = ocr(folder / f"{name}.jpg")
        found += [seen] if hits(seen) else []
        snippet = meta["youtube"]["snippet"]
        meta["qa"].update(
            srt=sq, package_name_gate="PASS" if not found else "FAIL",
            title_chars=len(snippet["title"]), description_chars=len(snippet["description"]),
            tags_chars=tag_chars(snippet["tags"]), thumbnail_ocr=" ".join(seen.split())[:200],
        )
        if found:
            raise ValueError(("QA FAIL tên MC trong gói", code, found[:3]))
        if "<" in snippet["description"] or ">" in snippet["description"]:
            raise ValueError("Mô tả có ký tự < >: " + code)
        if not (sq["overlaps"] == 0 and sq["within_video"] and sq["max_line"] <= 46 and sq["max_lines"] <= 2):
            raise ValueError(("SRT lỗi", code, sq))
        (folder / f"{name}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        report.append(meta)
        print(name, snippet["title"], sq, flush=True)
    return report


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else OUT / "goi")
