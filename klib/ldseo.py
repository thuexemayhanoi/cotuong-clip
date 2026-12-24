"""Gói SEO cho hai loạt của klib/ldseries.py và Shorts cho loạt «Lâm Dịch Tiên – Vô Địch Trung Pháo». Không đăng, không gọi mạng.

    python -m klib.ldseo pack LD01    → out/v5/goi_ldt/01_LD01/{01_LD01.srt,.jpg,.json}
    python -m klib.ldseo pack TH21    → out/v5/goi_hv/01_TH21/{01_TH21.srt,.jpg,.json}   (TH21–TH38, không làm Shorts)
    python -m klib.ldseo short LD01   → out/v5/shorts/LD01S_master.mp4 (+ LD01S.srt, LD01S.json, LD01S.namegate.json)
    Mọi Short mở bằng INTRO SHORTS 10 giây (klib/brand_intro.py), nối trước thủy vân, master và cổng tên MC.

Shorts 1080×1920 cắt từ chính bản master của tập dài: bàn cờ (đã đồng bộ với lời), phụ đề đốt chữ lấy từ
lời đọc thật, điểm dừng đố khán giả rút còn 3 giây. Thủy vân bản quyền gắn lại cho tệp dọc, rồi master
−14 LUFS và cổng tên MC (chữ, phụ đề, OCR, ASR) như tập dài.
"""

import json, math, re, subprocess, sys
from pathlib import Path
import av
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
from . import digest
from .audit import require
from .namegate import hits, strings, ocr
from .seopack import cues, srt, check_srt, thumbnail, chapters, tags_within, tag_chars, clock, RESULT, voiced_ascii
from .longform import notation
from .ldseries import LD, TH, series
from . import seopack
from . import brand_intro
from film import font, label, gold, cream

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out/v5"
WORK = ROOT / "klib/scripts/ldt"
CACHE = ROOT / "cache/ldt"
ORDER = list(LD.codes)
SERIES = LD.brand
CHANNEL = "Kỳ Đài Phong Vân"
PLAYLIST = "Lâm Dịch Tiên – Vô Địch Trung Pháo · Ván cờ tướng có thật của danh thủ cận đại"
GENERIC = ["lâm dịch tiên", "林弈仙", "vô địch trung pháo", "pháo đầu", "trung pháo", "ván cờ tướng kinh điển",
           "kỳ phổ cờ tướng", "danh thủ cờ tướng", "cờ tướng cận đại", "phân tích ván cờ tướng",
           "kỳ đài phong vân", "xiangqi", "chinese chess", "co tuong"]
DARK, RED, BLUE = "#07121b", "#ff9272", "#80e8ee"
FPS, RATE = 30, 48000
BOARD = (540, 4, 1380, 932)      # vùng bàn cờ trong khung 1920×1080 của tập dài
W, H = 1080, 1920


def editorial(code="LD01"):
    """Biên tập SEO của loạt chứa mã này."""
    return json.loads((WORK / series(code).seo).read_text())


def record_of(code):
    return json.loads((ROOT / f"klib/records/{code}.json").read_text())


def site(url):
    return re.sub(r"^https?://(www\.|m\.)?", "", url).split("/")[0]


# ---------- Gói SEO tập dài ----------

def metadata(n, code, plan, timeline, qa, gate, ed, record):
    seconds = qa["seconds"]
    plies = qa["plies_checked"]
    red, black = plan["players"]
    rz, bz = record["red"], record["black"]
    result = RESULT[plan["result"]]
    when = record.get("year") or record.get("era")
    chap = chapters(timeline, seconds)
    toc = "\n".join(f"{c['time']} {c['title']}" for c in chap)
    move_sites = [s["site"] for s in record["sources"]]
    about = (f"Tập {n} loạt {SERIES}, tái hiện một ván cờ tướng có thật theo kỳ phổ lịch sử (không phải AI đấu AI). "
             f"Đỏ: {red} ({rz['zh']}, {rz['team']}). Đen: {black} ({bz['zh']}, {bz['team']}). "
             f"Mục kỳ phổ: {record['event']}"
             + (f", {record['place']}" if record.get("place") else "")
             + f". Kết quả theo kỳ phổ: {result} sau {plies} lượt ({math.ceil(plies / 2)} hiệp).")
    ctx = [c["text"] + f" (nguồn: {site(c['url'])})" for c in record.get("context", [])]
    notes = [f"Kỳ phổ được đối chiếu từng nước, điểm dừng và kết quả với 2 trang kỳ phổ khác nhau: {', '.join(move_sites)}. "
             "Hai trang trùng từng nước; không loại trừ khả năng cùng một gốc xa.",
             "Phân tích sau ván bằng Fairy-Stockfish NNUE chạy cục bộ. Nhánh viền xanh là biến máy minh họa, không phải nước của ván thật.",
             "Hoạt cảnh 3D chỉ minh họa nước vừa đi trên bàn cờ, đồng bộ từng khung hình với kỳ phổ.",
             "Lời bình do kênh tự viết, giọng đọc tổng hợp (TTS). Video không dùng ảnh, giọng hay lời trích của các kỳ thủ."]
    if not record.get("year"):
        notes.insert(1, "Kho kỳ phổ không ghi năm, nơi đấu hay tên giải của ván này, nên video không khẳng định các chi tiết đó.")
    line1 = f"Ván cờ tướng có thật: {red} (Đỏ) gặp {black} (Đen), {when}. {result} sau {plies} lượt."
    cta = f"Xem trọn loạt trong playlist {SERIES} và đăng ký kênh {CHANNEL} để theo dõi các ván tiếp theo."
    names = [red, black]
    tags = [ed["keyword"], f"{red} vs {black}", red, black, *(f"cờ tướng {x}" for x in names), rz["zh"], bz["zh"]] \
        + ed.get("extra_tags", []) + GENERIC + [re.sub(r"[^a-z ]", "", voiced_ascii(x)) for x in names]
    tags = tags_within(tags)
    hashtags = ["#CờTướng", "#PháoĐầu", "#" + red.replace(" ", ""), "#" + black.replace(" ", "")]
    desc = "\n".join([line1, ed["angle"], "", about, "", "Bối cảnh (theo nguồn, các nguồn có chỗ không thống nhất):",
                      *("- " + x for x in ctx), "", "Mục lục:", toc, "",
                      "Nguồn và cách làm:", *("- " + x for x in notes), "",
                      ed["ask"], cta, "", " ".join(hashtags)])
    return dict(
        stt=n, code=code, series=SERIES,
        youtube=dict(
            snippet=dict(title=ed["title"], description=desc, tags=tags, categoryId="20",
                         defaultLanguage="vi", defaultAudioLanguage="vi"),
            status=dict(privacyStatus="private", madeForKids=False, selfDeclaredMadeForKids=False,
                        license="youtube", embeddable=True, containsSyntheticMedia=False),
        ),
        seo=dict(primary_keyword=ed["keyword"], secondary_keywords=tags[1:8],
                 search_intent="Thông tin/học cờ: xem lại ván có thật của danh thủ cận đại và cách đánh Pháo đầu.",
                 hashtags=hashtags, chapters=chap, playlist=PLAYLIST, thumbnail_text=ed["hook"],
                 pinned_comment=ed["ask"], cta=cta,
                 keyword_research=dict(source="YouTube Autocomplete (vi, VN)", date="2026-12-18",
                                       file="klib/scripts/ldt/keywords_2026-12-18.json",
                                       note="Gợi ý tìm kiếm thật, không có lượng tìm kiếm.")),
        facts=dict(red=red, red_zh=rz["zh"], red_from=rz["team"], black=black, black_zh=bz["zh"], black_from=bz["team"],
                   event=record["event"], year=record.get("year"), era=record.get("era"), place=record.get("place"),
                   result=plan["result"], plies=plies, move_sources=move_sites,
                   context_sources=sorted({site(c["url"]) for c in record.get("context", [])})),
        file=dict(video=f"{code}_master.mp4", sha256=gate["sha256"], seconds=round(seconds, 1),
                  duration=clock(round(seconds)), resolution="1920x1080", fps=FPS),
        qa=dict(name_gate=gate["status"], plies_checked=plies,
                min_audio_correlation=round(qa["min_audio_correlation"], 4)),
        notes=dict(category="Đề xuất 20 (Gaming); có thể chọn 27 (Education). CHỜ DUYỆT.",
                   made_for_kids="Đề xuất: không dành cho trẻ em. CHỜ DUYỆT.",
                   synthetic_media="Giọng đọc tổng hợp, không mô phỏng người thật; đề xuất không bật nhãn nội dung tổng hợp. CHỜ DUYỆT.",
                   privacy="Tải lên ở chế độ riêng tư; không tự đăng."),
        post_publish=["Ghim bình luận: " + ed["ask"], "Thêm vào playlist: " + PLAYLIST,
                      f"Liên kết Shorts {code}S với video dài này (Related video) sau khi cả hai công khai",
                      "End screen và cards trỏ tới tập kế tiếp đã công khai",
                      "Kiểm tra hiển thị, phụ đề và số liệu sau 24–72 giờ"],
        release="REVIEW, chưa đăng",
    )


FOREIGN = re.compile(r"Lâm Dịch Tiên|Trung Pháo|林弈仙|danh thủ cận đại|LâmDịchTiên|\bshorts?\b|\bTH\d\d\b", re.I)


def check_title(title):
    require(not re.match(r"\W*(\d|tập\s*\d|[A-Z]{1,2}\d)", title, re.I), ("Tiêu đề không được mở đầu bằng số hay mã tập", title))


def metadata_hv(n, code, plan, timeline, qa, gate, ed, record):
    """JSON gói TH21–TH38: dùng chung seopack.metadata (đã có cách ghi một nguồn), thêm bối cảnh có nguồn và ghi chú 3D."""
    check_title(ed["title"])
    meta = seopack.metadata(
        n, code, plan, timeline, qa, gate, ed, record,
        context=[f"{c['text']} (nguồn: {site(c['url'])})" for c in record.get("context") or []],
        more_notes=["Hoạt cảnh 3D chỉ minh họa nước vừa đi trên bàn cờ, đồng bộ từng khung hình với kỳ phổ."],
        research=dict(source="vidIQ, sheet Tu_khoa trong MATRIX_100.xlsx", date="2026-12-16", note="Từ khóa chính có vai trò «Chính»."))
    meta["release_order"] = n
    meta["seo"]["thumbnail_text"] = ed["title"]
    meta["facts"]["context_sources"] = sorted({site(c["url"]) for c in record.get("context") or []})
    said = [t for _, t in strings({k: meta[k] for k in ("youtube", "seo", "post_publish", "series")})]
    bad = [t[:120] for t in said if FOREIGN.search(t)]
    require(not bad, ("Gói TH nhắc loạt khác, Shorts hoặc mã tập", code, bad[:3]))
    require("theo một nguồn" in meta["youtube"]["snippet"]["description"], ("Mô tả phải ghi kỳ phổ theo một nguồn", code))
    return meta


# ---------- Bìa loạt TH21–TH38 ----------

COVER_FRAME = 237               # khung 7,9 giây của intro kênh: hai tướng bắt chéo kiếm
COVER_BOX = (0, 66, 1920, 1014)  # bỏ hai dải đen trên và dưới của intro
WHOLE = re.compile(r"Hồ Vinh Hoa|Vương Gia Lương|Hàng Châu|Nam Bắc|Hạ Môn|vô địch|cờ tướng|năm \d{4}", re.I)  # không ngắt dòng giữa cụm


def split_title(title, head=None):
    """Tách tiêu đề thành phần chữ lớn và phần chữ nhỏ; ghép lại vẫn đủ nguyên tiêu đề."""
    if not head:
        m = re.search(r"[:?]\s+", title)
        require(m, ("Tiêu đề không có dấu : hoặc ?, cần cover_head", title))
        head = title[:m.end()].strip()
    require(title.startswith(head) and len(head) < len(title), ("cover_head phải là phần đầu của tiêu đề", title, head))
    return head.rstrip(":,").strip(), title[len(head):].strip()


def rows_of(text, size, width, most):
    """Cỡ chữ lớn nhất (tới `size`) để chữ vừa `width` trong tối đa `most` dòng, chia dòng cho đều."""
    words = WHOLE.sub(lambda m: m[0].replace(" ", "\u00a0"), text).split(" ")
    for z in range(size, 23, -1):
        f = font(z)
        for k in range(1, most + 1):
            cuts = [[" ".join(words[:i]), " ".join(words[i:])] for i in range(1, len(words))] if k == 2 else [[text]]
            best = min(cuts, key=lambda r: max(f.getlength(t) for t in r), default=None)
            if best and max(f.getlength(t) for t in best) <= width:
                return z, best
    raise ValueError(("Chữ trên bìa quá dài", text))


def thumbnail_hv(title, path, head=None):
    """Bìa TH21–TH38 (chủ kênh chọn 24/12/2026): một khung giao chiến trong intro kênh, ghi đủ tiêu đề."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "assets/brand/mo-man-10s.mp4"), "-vf",
                          f"select=eq(n\\,{COVER_FRAME})", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         check=True, stdout=subprocess.PIPE).stdout
    pic = Image.frombytes("RGB", (1920, 1080), raw).crop(COVER_BOX).resize((1280, 632), Image.Resampling.LANCZOS)
    im = Image.new("RGB", (1280, 720), DARK)
    im.paste(pic, (0, 0))
    big, small = split_title(title, head)
    q, low = rows_of(small, 50, 950, 1)              # hẹp hơn để ô thời lượng YouTube ở góc phải không đè chữ
    if q < 40:
        q, low = rows_of(small, 46, 950, 2)
    wide = len(big) > 24
    z, top = rows_of(big.upper(), 84 if wide and len(low) == 2 else 104, 1200, 2 if wide else 1)
    step, gap = z * 1.12, q * 1.25
    y = 700 - gap * len(low) - step * len(top)
    shade = np.repeat((np.clip((np.arange(720) - y + 90) / 120, 0, 1) * 235).astype(np.uint8)[:, None], 1280, 1)
    im.paste(Image.new("RGB", im.size, DARK), (0, 0), Image.fromarray(shade))
    d = ImageDraw.Draw(im)
    d.line((390, y - 12, 890, y - 12), fill=gold, width=3)
    for i, t in enumerate(top):
        d.text((640, y + step * (i + .5)), t, font=font(z), fill=gold, anchor="mm", stroke_width=5, stroke_fill="#04090e")
    for i, t in enumerate(low):
        d.text((640, y + step * len(top) + gap * (i + .5)), t, font=font(q), fill=cream, anchor="mm", stroke_width=3, stroke_fill="#04090e")
    d.rounded_rectangle((446, 14, 834, 62), 10, fill=DARK)
    d.text((640, 38), CHANNEL.upper(), font=font(30, 1), fill=gold, anchor="mm")
    im.save(path, quality=93, optimize=True)


def gate_package(meta, items, jpg):
    found = [t for _, t in strings(meta) if hits(t)]
    found += [t for *_, t in items if hits(t)]
    seen = ocr(jpg) if jpg else ""
    found += [seen] if hits(seen) else []
    require(not found, ("QA FAIL tên MC trong gói", found[:3]))
    return seen


def pack(code):
    s = series(code)
    n, name = s.number(code), s.package_name(code)
    folder = OUT / s.package / name
    folder.mkdir(parents=True, exist_ok=True)
    plan = json.loads((OUT / f"{code}.json").read_text())
    timeline = json.loads((OUT / f"{code}.timeline.json").read_text())
    qa = json.loads((OUT / f"{code}.qa.json").read_text())
    gate = json.loads((OUT / f"{code}.namegate.json").read_text())
    require(gate["status"] == "PASS" and gate["sha256"] == digest(OUT / f"{code}_master.mp4"),
            ("Video chưa qua cổng tên MC hoặc khác bản đã kiểm", code))
    ed = editorial(code)[code]
    items = cues(timeline, qa["seconds"])
    (folder / f"{name}.srt").write_text(srt(items), encoding="utf-8")
    if s is TH:
        thumbnail_hv(ed["title"], folder / f"{name}.jpg", ed.get("cover_head"))
        cover = dict(cover_source="assets/brand/mo-man-10s.mp4", cover_frame=COVER_FRAME)
    else:
        cover = dict(cover_ply=thumbnail(plan, timeline, ed["hook"], folder / f"{name}.jpg", ed.get("cover_ply")))
    meta = (metadata_hv if s is TH else metadata)(n, code, plan, timeline, qa, gate, ed, record_of(code))
    meta["file"].update(subtitles=f"{name}.srt", subtitles_sha256=digest(folder / f"{name}.srt"),
                        thumbnail=f"{name}.jpg", thumbnail_sha256=digest(folder / f"{name}.jpg"), **cover)
    sq = check_srt(items, qa["seconds"])
    seen = gate_package(meta, items, folder / f"{name}.jpg")
    sn = meta["youtube"]["snippet"]
    meta["qa"].update(srt=sq, package_name_gate="PASS", title_chars=len(sn["title"]),
                      description_chars=len(sn["description"]), tags_chars=tag_chars(sn["tags"]),
                      chapters=len(meta["seo"]["chapters"]), thumbnail_ocr=" ".join(seen.split())[:200])
    require("<" not in sn["description"] and ">" not in sn["description"], "Mô tả có ký tự < >")
    require(len(sn["title"]) <= 100 and len(sn["description"]) <= 5000 and tag_chars(sn["tags"]) <= 500, "Vượt giới hạn YouTube")
    require(len(meta["seo"]["chapters"]) >= 3, "Ít hơn 3 chương")
    require(sq["overlaps"] == 0 and sq["within_video"] and sq["max_line"] <= 46 and sq["max_lines"] <= 2, ("SRT lỗi", sq))
    (folder / f"{name}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    extra = {f.name for f in folder.iterdir()} - {name + x for x in (".srt", ".jpg", ".json")}
    require(s is LD or not extra, ("Gói phải có đúng 3 tệp, thừa", sorted(extra)))
    print(name, sn["title"], len(sn["title"]), sq, flush=True)
    return meta


# ---------- Shorts ----------

def window(timeline, ply, lo=45.0, hi=60.0, pause_s=3.0):
    """Đoạn quanh điểm dừng trước lượt `ply`: lời của lượt trước (câu đố), dừng 3 giây, rồi lời giải và các lượt sau.
    Bỏ cảnh nhánh/quay lại để bàn cờ liền mạch; cắt ở ranh giới cảnh để không cụt lời."""
    seq = [c for c in timeline["scenes"] if c["kind"] in ("main", "pause")]
    k = next(i for i, c in enumerate(seq) if c["kind"] == "pause" and c["ply"] == ply - 1)
    starts = [i for i in range(k) if seq[i]["ply"] == ply - 1 and seq[i]["kind"] == "main"]
    require(starts, ("Không có lời trước điểm dừng", ply))

    def dur(c):
        return pause_s if c["kind"] == "pause" else (c["to_frame"] - c["from_frame"]) / FPS

    for s in starts:
        total, best = 0.0, None
        for e in range(s, len(seq)):
            total += dur(seq[e])
            if total > hi:
                break
            if total >= lo and seq[e]["kind"] == "main":
                best = (e, total)
        if best:
            return seq[s:best[0] + 1], round(best[1], 2)
    require(False, ("Không tìm được đoạn 45–60 giây", ply))


def frame_plan(scenes, pause_s=3.0):
    """Danh sách (khung nguồn, cảnh, giây trong cảnh) theo thứ tự phát của Shorts."""
    out = []
    for c in scenes:
        a = c["from_frame"]
        b = a + int(pause_s * FPS) if c["kind"] == "pause" else c["to_frame"]
        out += [(f, c, (f - a) / FPS) for f in range(a, b)]
    return out


def audio_of(master, plan_frames, dest):
    """Ghép tiếng theo đúng danh sách khung; mỗi mối nối có fade 15 ms để không lách tách."""
    f0, f1 = plan_frames[0][0], max(f for f, *_ in plan_frames) + 1
    tmp = dest.with_suffix(".src.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{f0 / FPS:.6f}", "-i", str(master), "-t", f"{(f1 - f0) / FPS:.6f}",
                    "-vn", "-ac", "2", "-ar", str(RATE), "-c:a", "pcm_s16le", str(tmp)], check=True)
    hz, a = wavfile.read(tmp)
    tmp.unlink()
    per = RATE // FPS
    runs, cur = [], [plan_frames[0][0], plan_frames[0][0]]
    for f, *_ in plan_frames[1:]:
        if f == cur[1] + 1:
            cur[1] = f
        else:
            runs.append(cur)
            cur = [f, f]
    runs.append(cur)
    fade = int(0.015 * RATE)
    ramp = np.linspace(0, 1, fade)[:, None]
    parts = []
    for x, y in runs:
        seg = a[(x - f0) * per:(y + 1 - f0) * per].astype(np.float32)
        if len(seg) < (y + 1 - x) * per:
            seg = np.pad(seg, ((0, (y + 1 - x) * per - len(seg)), (0, 0)))
        seg[:fade] *= ramp
        seg[-fade:] *= ramp[::-1]
        parts.append(seg)
    out = np.concatenate(parts)
    require(len(out) == len(plan_frames) * per, "Tiếng lệch khung")
    wavfile.write(dest, RATE, np.clip(out, -32768, 32767).astype(np.int16))
    return len(runs)


def text_lines(d, text, size, width):
    words, lines, cur = text.split(), [], ""
    f = font(size, 0)
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur] if cur else lines


def short_cues(items, plan_frames):
    """Đổi mốc phụ đề tập dài sang mốc Shorts: một câu thuộc cảnh nào thì đi theo cảnh đó."""
    start = {}
    for i, (f, c, s) in enumerate(plan_frames):
        start.setdefault(id(c), (i, c))
    out = []
    for i, c in start.values():
        if c["kind"] != "main":
            continue
        a, b = c["from_frame"] / FPS, c["to_frame"] / FPS
        for x, y, t in items:
            if a - 0.2 <= x < b:
                out.append([i / FPS + max(x - a, 0), i / FPS + min(y, b) - a, t])
    for k in range(1, len(out)):
        out[k - 1][1] = min(out[k - 1][1], out[k][0])
    return out


def compose(src, c, sec, cue_text, info, revealed):
    im = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(im)
    label(d, W // 2, 50, info["kicker"], 34, gold)
    label(d, 270, 118, info["red"], min(58, int(500 * 58 / font(58, 1).getlength(info["red"]))), RED, 1)
    label(d, 810, 118, info["black"], min(58, int(500 * 58 / font(58, 1).getlength(info["black"]))), BLUE, 1)
    label(d, 270, 176, "QUÂN ĐỎ", 30, cream)
    label(d, 810, 176, "QUÂN ĐEN", 30, cream)
    label(d, W // 2, 147, "vs", 34, cream)
    hook = info["after"] if revealed else info["hook"]
    label(d, W // 2, 262, hook, min(86, int(86 * 980 / font(86, 1).getlength(hook))), gold, 1)
    board = src.crop(BOARD).resize((W, round(W * (BOARD[3] - BOARD[1]) / (BOARD[2] - BOARD[0]))), Image.Resampling.LANCZOS)
    top = 330
    im.paste(board, (0, top))
    y = top + board.height + 18
    if c["kind"] == "pause":
        side = "Đỏ" if (c["ply"] + 1) % 2 else "Đen"  # cảnh dừng mang số lượt trước nước sắp đi
        n = max(1, 3 - int(sec))
        label(d, W // 2, y + 50, "DỪNG LẠI SUY NGHĨ", 58, gold, 1)
        label(d, W // 2, y + 150, str(n), 120, cream, 1)
        label(d, W // 2, y + 255, f"Quý vị sẽ đi nước nào cho {side}?", 48, cream, 1)
    else:
        if c["move"]:
            label(d, W // 2, y + 30, f"Lượt {c['ply']} · {notation(c['before'], c['move'])}", 40, gold, 1)
        if cue_text:
            size = 52
            lines = text_lines(d, cue_text, size, 1000)
            # dòng cuối phải dừng trên dòng "Xem trọn ván" ở đáy (câu 4 dòng cỡ 52 từng đè lên nó)
            while (len(lines) > 4 or y + 110 + (len(lines) - 1) * (size + 16) > H - 100) and size > 36:
                size -= 4
                lines = text_lines(d, cue_text, size, 1000)
            for j, t in enumerate(lines):
                label(d, W // 2, y + 110 + j * (size + 16), t, size, cream)
    label(d, W // 2, H - 42, f"Xem trọn ván trong video dài · {CHANNEL}", 36, cream)
    return im


def short(code):
    require(series(code).shorts, ("Loạt này không làm Shorts", code))
    ed = editorial()[code]["short"]
    plan = json.loads((OUT / f"{code}.json").read_text())
    timeline = json.loads((OUT / f"{code}.timeline.json").read_text())
    master = OUT / f"{code}_master.mp4"
    record = record_of(code)
    dest = OUT / "shorts"
    dest.mkdir(exist_ok=True)
    tag = f"{code}S"
    scenes, seconds = window(timeline, ed["ply"])
    pf = frame_plan(scenes)
    wav = CACHE / f"{tag}.wav"
    splices = audio_of(master, pf, wav)
    items = short_cues(cues(timeline, timeline["frames"] / FPS), pf)
    info = dict(kicker=f"KỲ PHỔ THẬT · {(record.get('year') or record.get('era') or '')}".upper().replace("CẬN ĐẠI", "DANH GIA CẬN ĐẠI"),
                red=plan["players"][0], black=plan["players"][1], hook=ed["hook"], after=ed["after"])
    reveal = next(i for i, (f, c, s) in enumerate(pf) if c["kind"] == "main" and c["ply"] == ed["ply"])
    raw = dest / f"{tag}_raw.mp4"
    joined = dest / f"{tag}_intro.mp4"
    for p in (raw, joined, dest / f"{tag}.mp4", dest / f"{tag}_master.mp4"):
        require(not p.exists(), ("Không ghi đè", p.name))
    lo, hi = pf[0][0], pf[-1][0]
    require(all(b[0] > a[0] for a, b in zip(pf, pf[1:])), "Khung nguồn phải tăng dần")
    writer = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-video_size", f"{W}x{H}",
                               "-framerate", str(FPS), "-i", "-", "-i", str(wav), "-map", "0:v", "-map", "1:a",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(raw)], stdin=subprocess.PIPE)
    i = 0  # giải mã tuần tự, ghép ngay từng khung (không giữ cả đoạn trong RAM)
    with av.open(str(master)) as box:
        vs = box.streams.video[0]
        box.seek(int(max(lo / FPS - 2, 0) / vs.time_base), stream=vs, backward=True)
        for fr in box.decode(vs):
            idx = round(float(fr.pts * vs.time_base) * FPS)
            if i < len(pf) and idx == pf[i][0]:
                f, c, s = pf[i]
                t = i / FPS
                cue = c["text"] if c["kind"] == "main" else ""  # đốt nguyên câu (SRT riêng vẫn chia nhỏ theo nhịp đọc)
                writer.stdin.write(compose(fr.to_image(), c, s, cue, info, i >= reveal).tobytes())
                i += 1
            if idx >= hi:
                break
    require(i == len(pf), ("Thiếu khung nguồn", i, len(pf)))
    writer.stdin.close()
    require(writer.wait() == 0, "Lỗi mã hóa Shorts")
    wav.unlink()
    # INTRO SHORTS 10 giây (khóa SHA-256 ở klib/brand_intro.py) nối trước nội dung; phụ đề và mốc giây dời theo.
    lead = brand_intro.FRAMES / FPS
    intro = dict(file=str(brand_intro.SHORT_FILE.relative_to(ROOT)), sha256=brand_intro.SHORT_SHA256, seconds=lead,
                 **brand_intro.prepend_short(raw, joined))
    raw.unlink()
    items = [(a + lead, b + lead, t) for a, b, t in items]
    (dest / f"{tag}.srt").write_text(srt(items), encoding="utf-8")
    sq = check_srt(items, lead + len(pf) / FPS)
    require(sq["overlaps"] == 0 and sq["within_video"], ("SRT Shorts lỗi", sq))
    # Thủy vân bản quyền cho tệp dọc, phủ cả intro (bản dài đã có, nhưng cắt/co làm mất), rồi master tiếng, rồi cổng tên MC.
    subprocess.run([sys.executable, "-m", "klib.copyright_guard", "mark", str(joined), str(dest / f"{tag}.mp4")],
                   check=True, cwd=ROOT, stdout=(CACHE / f"{tag}_mark.log").open("w"))
    joined.unlink()
    lufs = json.loads(subprocess.run([sys.executable, "-m", "klib.master", str(dest / f"{tag}.mp4")], check=True, cwd=ROOT,
                                     capture_output=True, text=True).stdout.strip().splitlines()[-1])
    meta = dict(code=tag, parent=code, series=SERIES, format="YouTube Shorts 1080x1920 30fps",
                youtube=dict(snippet=dict(title=ed["title"],
                                          description="\n".join([
                                              f"Ván cờ có thật: {info['red']} (Đỏ) gặp {info['black']} (Đen). Dừng 3 giây: Đỏ đi nước nào?",
                                              "Kỳ phổ đối chiếu 2 trang khác nhau; máy Fairy-Stockfish chấm sau ván. Giọng đọc tổng hợp.",
                                              f"Xem trọn ván trong video dài của loạt {SERIES}.", "",
                                              "#shorts #CờTướng #PháoĐầu #LâmDịchTiên"]),
                                          tags=tags_within([editorial()[code]["keyword"], "cờ tướng shorts", "pháo đầu", "lâm dịch tiên",
                                                            "đố cờ tướng", "chiếu bí cờ tướng", "kỳ đài phong vân"]),
                                          categoryId="20", defaultLanguage="vi", defaultAudioLanguage="vi"),
                             status=dict(privacyStatus="private", madeForKids=False, selfDeclaredMadeForKids=False)),
                window=dict(plies=[scenes[0]["ply"], scenes[-1]["ply"]], source_frames=[lo, hi + 1], splices=splices,
                            pause_seconds=3, seconds=round(len(pf) / FPS, 2), reveal_second=round(lead + reveal / FPS, 2)),
                intro=intro, seconds=round(lead + len(pf) / FPS, 2), audio=lufs, srt=sq, related_video=f"{code} (video dài) — gắn sau khi công khai", release="REVIEW, chưa đăng")
    (dest / f"{tag}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    gate_package(meta, items, None)
    out = subprocess.run([sys.executable, "-m", "klib.namegate", "post", str(dest / f"{tag}_master.mp4"), "--threads=2"],
                         cwd=ROOT, capture_output=True, text=True)
    require(out.returncode == 0, ("Cổng tên MC Shorts", out.stdout[-300:], out.stderr[-300:]))
    meta["name_gate"] = json.loads((dest / f"{tag}.namegate.json").read_text())["status"]
    meta["intro"].update(check=brand_intro.verify_short(dest / f"{tag}_master.mp4"))
    meta["file"] = dict(video=f"{tag}_master.mp4", sha256=digest(dest / f"{tag}_master.mp4"))
    (dest / f"{tag}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(tag, meta["window"], lufs, meta["name_gate"])
    return meta


if __name__ == "__main__":
    {"pack": pack, "short": short}[sys.argv[1]](sys.argv[2])
