"""Loạt "Lâm Dịch Tiên – Vô Địch Trung Pháo": dựng một tập từ kỳ phổ đã kiểm (klib/records/LDxx.json).

    python -m klib.ldt prep LD01     # hồ sơ tập, chấm máy (nếu chưa), nhánh đo sâu, bảng sự kiện, nhịp từng lượt
    python -m klib.ldt brief LD01    # đề bài 2 phần cho người viết (API)
    python -m klib.ldt write LD01    # gọi API qua v6.claude_api (sổ chi phí có trần), ghép lời
    python -m klib.ldt fix LD01      # bộ kiểm lời + sửa qua API (tối đa 2 vòng), cân tỷ lệ A/B/C
    python -m klib.ldt pace LD01     # báo cáo nhịp từng lượt sau khi phối tiếng (cần timeline)

Máy chỉ chấm sau ván, không chọn nước. Lời không gán suy nghĩ, cảm xúc hay lời nói cho người thật.
Không nêu tên người dẫn. Không tự đăng.
"""

import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from engine import legal
from . import OUT
from . import history as H
from . import longform as L
from .audit import require
from .brand_intro import SUMMARY_SECONDS, SUMMARY_WORDS
from .mix import words

ROOT = Path(__file__).resolve().parent.parent
EP = ROOT / "klib/scripts/ep"
WORK = ROOT / "klib/scripts/ldt"
CACHE = ROOT / "cache/ldt"
BRAND = "Lâm Dịch Tiên – Vô Địch Trung Pháo"
CHANNEL = "Kỳ Đài Phong Vân"
CUT = {"1-0": "Đỏ thắng", "0-1": "Đen thắng", "1/2-1/2": "hòa"}
OPEN_PLIES = 12
WPS = 4.37  # tốc độ đọc đo trên các tập trước (từ/giây)
TARGET_WORDS = {"opening": 22, "middle": 55, "key": 115}
SPAN = (900, 1790)  # đề bài: 15–30 phút; chừa 10 giây cho sai số giọng
MIN_BRANCHES = 4
INTRO_WORDS, OUTRO_WORDS = SUMMARY_WORDS, 150  # GIỚI THIỆU VÁN, số đo đặt ở brand_intro.py


def sh(cmd, log=None):
    with open(log, "w") if log else open("/dev/null", "w") as f:
        r = subprocess.run(cmd, shell=True, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    require(r.returncode == 0, ("Lỗi lệnh", cmd, str(log)))


def classes(g):
    """Phân loại từng lượt cho nhịp bình luận. Then chốt: máy gắn nhãn, chiếu, hoặc lượt cuối."""
    j = L.judge(g)
    rows = g["rows"]
    out = {}
    for r in rows:
        k = r["ply"]
        if j[k]["label"] or r["check"] or k == len(rows):
            out[k] = "key"
        elif k <= OPEN_PLIES and not r["capture"]:
            out[k] = "opening"
        else:
            out[k] = "middle"
    return out


def pause_candidates(g, pace):
    """Lượt đáng dừng cho khán giả tự tìm: nước then chốt trùng nước máy chọn (nước hay hoặc mở đường chiếu bí)."""
    j = L.judge(g)
    out = []
    for r in g["rows"]:
        k = r["ply"]
        kind, value = j[k]["after"]
        if pace[k] == "key" and j[k]["played_best"] and len(legal(r["before"])) > 1 and (
            (j[k]["label"] or "").startswith("nước hay") or kind == "mate"
        ):
            out.append(k)
    return out


def prep(code):
    data = H.record(code)
    n = len(data["moves"])
    if not (H.folder(code) / "seal.json").exists():
        sh(f"python3 -m klib.history analyse {code} 1", CACHE / f"analyse_{code}.log")
    g = H.audit(code)
    pace = classes(g)
    spec = EP / f"{code}.json"
    if not spec.exists():
        count = {x: sum(v == x for v in pace.values()) for x in TARGET_WORDS}
        words_main = INTRO_WORDS + OUTRO_WORDS + sum(TARGET_WORDS[x] * count[x] for x in count)
        want = round(words_main / WPS * 1.13 + 140)  # khoảng lặng đầu/cuối câu, nhánh, cảnh dừng
        spec.write_text(json.dumps({
            "code": code, "source": f"history/{code}", "history": code, "brand": BRAND,
            "title": f"{' – '.join(H.players(data))}", "opening": "",
            "seconds": list(SPAN), "want": want, "chapters": {"0": "Ván cờ có thật"},
            "windows": [], "branches": {}, "pauses": {}, "engine_panel": True,
            "pace": {"classes": {str(k): v for k, v in pace.items()}, "seconds": {k: list(v) for k, v in L.PACE.items()}},
        }, ensure_ascii=False, indent=1) + "\n")
    CACHE.mkdir(parents=True, exist_ok=True)
    if not (OUT / f"history-{code}-deep").exists():
        sh(f"python3 -m klib.longform deep {code}", CACHE / f"deep_{code}.log")
    WORK.mkdir(parents=True, exist_ok=True)
    sh(f"python3 -m klib.longform facts {code} > {WORK / (code.lower() + '_facts.txt')}")
    print(code, n, "lượt", {x: sum(v == x for v in pace.values()) for x in TARGET_WORDS})


def plan_table(g, pace):
    j = L.judge(g)
    out = []
    for r in g["rows"]:
        k = r["ply"]
        side = "Đỏ" if r["side"] == "w" else "Đen"
        tags = [x for x in ("ăn quân" if r["capture"] else "", "chiếu" if r["check"] else "",
                            ("máy: " + j[k]["label"]) if j[k]["label"] else "") if x]
        lo, hi = L.PACE[pace[k]]
        out.append(f"- Lượt {k} ({side}) {L.notation(r['before'], r['move'])}: {pace[k]} → {lo}–{hi} giây, "
                   f"khoảng {TARGET_WORDS[pace[k]]} từ" + (f" [{', '.join(tags)}]" if tags else ""))
    return out


SYSTEM = (WORK / "system.txt") if (WORK / "system.txt").exists() else None


def brief(code):
    spec = L.spec(code)
    g = L.game(spec)
    data = H.record(code)
    rows = g["rows"]
    n = len(rows)
    pace = {int(k): v for k, v in spec["pace"]["classes"].items()}
    split = n // 2 + (n // 2) % 2
    deep = sorted(L.branch_facts(spec, g))
    cands = pause_candidates(g, pace)
    red, black = data["red"], data["black"]
    lin = "Đỏ" if red["zh"] == "林弈仙" else "Đen"
    head = f"""MÃ TẬP: {code} (loạt {BRAND}, kênh {CHANNEL})
Ván có thật: Đỏ {red['name']} (quê {red['team']}), Đen {black['name']} (quê {black['team']}). Lâm Dịch Tiên cầm quân {lin}.
{data['event']}. Kết quả ghi nhận: {CUT[data['result']]}. Kỳ phổ {n} lượt.
TIÊU ĐỀ: đề xuất trong khóa "title" của khối json một tiêu đề tiếng Việt 50–85 ký tự, gây tò mò nhưng đúng sự thật, có tên Lâm Dịch Tiên; không gán năm, giải, nơi đấu nếu dòng lượt 0 không ghi.
TRỌNG TÂM CHUYÊN MÔN: sở trường được tiểu sử ghi nhận của Lâm Dịch Tiên là Pháo đầu, Xe ngang, Mã bàn đầu và tấn công trung lộ. Khi bàn cờ cho thấy đúng các thế đó (xem facts), hãy chỉ rõ trên bàn: quân nào, ô nào, mục đích gì về thế cờ; không gán ý nghĩ cho người.
NHỊP (bắt buộc, giọng đọc khoảng {WPS} từ mỗi giây): khai cuộc 5–8 giây mỗi lượt (1 câu 18–26 từ), trung cuộc 10–20 giây (2–3 câu), nước then chốt 20–40 giây (4–6 câu: vì sao nước này, vì sao không nước khác theo máy, bên kia có thể đáp thế nào). Không đọc liền như biên bản kỳ phổ; mỗi lượt phải có ít nhất 1 câu.
DỪNG SUY NGHĨ: chọn 3 hoặc 4 lượt trong danh sách {cands} để video dừng 5 giây cho khán giả tự tìm nước, ghi vào khóa "pauses" của json dạng {{"lượt": 5}}. Câu CUỐI của lượt liền trước mỗi lượt dừng phải là câu hỏi mời khán giả tự tìm nước, kết thúc bằng dấu hỏi, không lộ đáp án.
MÁY: Fairy-Stockfish NNUE chấm SAU ván, không chọn nước; nhãn sai lầm, nước hay là cái nhìn của máy ngày nay. Phương án máy đề xuất phải nói rõ là của máy, tách khỏi nước lịch sử.
Người dẫn KHÔNG nêu tên mình, không xưng tên; xưng "tôi" hoặc "chúng ta", gọi khán giả "quý vị".

BẢNG NHỊP TỪNG LƯỢT (máy tính rút từ facts; mọi chi tiết vẫn phải khớp facts):
""" + "\n".join(plan_table(g, pace)) + f"""

NHÁNH: chọn 6 đến 10 nhánh từ các dòng "biến" của facts (đã đo sâu ở các lượt: {', '.join(map(str, deep))}), ưu tiên lượt máy gắn nhãn; chép đúng line.
CHƯƠNG: 8 đến 14 chương theo diễn biến ván, tên 1–5 từ, chương đầu là "0".
WINDOWS (câu C chỉ ở đây): tối đa 6 đoạn, chọn quanh các lượt ăn quân hoặc chiếu quan trọng.
"""
    p1 = head + f"""
PHẦN 1/2: viết khối json cho CẢ TẬP (title, chapters phủ tới lượt {n}, windows, pauses, 6 đến 10 branches) và khối text CHỈ cho lượt 0 đến {split}.
Lượt 0 là phần GIỚI THIỆU VÁN, tóm tắt trận đấu: TỐI ĐA {INTRO_WORDS} từ, 5 đến 6 câu, đọc hết trong {SUMMARY_SECONDS} giây (vượt là bị cổng QA chặn). Trước đó video đã có INTRO KÊNH và GIÔNG do máy tự chèn, MC không nói ở hai phần này, nên KHÔNG viết lời cho chúng và không tả sấm sét. Nội dung lượt 0: câu móc theo tiêu đề; ván có thật; hai kỳ thủ và quê; máy chỉ chấm sau ván; mời vào nước đầu.
Phần còn lại dời sang các lượt sau, xen vào lượt trung cuộc ít biến, mỗi lượt một ý, vẫn đúng bảng nhịp: cách kỳ phổ ghi sự kiện và nguồn kỳ phổ (theo dòng lượt 0); các câu Bối cảnh đã kiểm (nói đúng như nguồn, nêu cả chỗ nguồn không thống nhất); giới thiệu loạt {BRAND} và sở trường Pháo đầu của Lâm Dịch Tiên theo tiểu sử.
Tỷ lệ theo số từ: A khoảng 60%, B khoảng 30%, C khoảng 10% (C chỉ trong windows).
"""
    p2 = head + f"""
PHẦN 2/2: phần 1 (khối json và lời lượt 0 đến {split}) đã viết xong, nằm trong file {code.lower()}_out1.txt. KHÔNG viết lại json, KHÔNG lặp lời phần 1.
Chỉ viết MỘT khối ```text cho lượt {split + 1} đến {n}, nối mạch kể, đúng bảng nhịp. Câu hỏi trước lượt dừng (nếu lượt dừng thuộc phần này) đặt ở cuối lượt liền trước.
Lượt {n} có thêm khoảng {OUTRO_WORDS} từ câu kết: kỳ phổ dừng ở đâu và kết quả ghi nhận như dòng lượt 0; tóm tắt bài học về Pháo đầu và trung lộ của ván; nhắc nhãn của máy là cái nhìn ngày nay; mời khán giả bình luận nước đáng nhớ nhất; chào loạt "{BRAND}" trên kênh "{CHANNEL}", hẹn tập sau (không nêu tên tập).
"""
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / f"{code.lower()}_brief1.txt").write_text(p1)
    (WORK / f"{code.lower()}_brief2.txt").write_text(p2)
    print(code, "brief", n, "lượt, chia ở", split, "ứng viên dừng", cands)


def api(task, system_path, out, *inputs, effort="high", max_tokens=48000):
    from v6 import claude_api as C

    body = "\n\n".join(f'<file path="{Path(p).name}">\n{Path(p).read_text()}\n</file>' for p in inputs)
    res = C.ask("script", Path(system_path).read_text(), body + "\n\nThực hiện đúng nhiệm vụ trong hướng dẫn hệ thống.",
                max_tokens=max_tokens, effort=effort, model="claude-opus-5-5", label=task)
    require(res.stop_reason in ("end_turn", "stop_sequence"), ("API dừng", task, res.stop_reason))
    Path(out).write_text(res.text)
    print(task, "USD", round(res.cost_usd, 4), "cache" if res.cached else "", "đã chi", round(C.spent_usd(), 4), "/", C.budget_usd())


# Ván dài (60+ lượt mỗi phần) cần chỗ cho suy nghĩ và lời: 48k từng bị cắt ở LD04 phần 1.
TOKENS = 96000


def write(code):
    c = code.lower()
    sysf = WORK / "system.txt"
    if not (WORK / f"{c}_out1.txt").exists():
        api(f"{c}_part1", sysf, WORK / f"{c}_out1.txt", WORK / f"{c}_brief1.txt", WORK / f"{c}_facts.txt", WORK / "style_sample.txt",
            max_tokens=TOKENS)
    if not (WORK / f"{c}_out2.txt").exists():
        api(f"{c}_part2", sysf, WORK / f"{c}_out2.txt", WORK / f"{c}_brief2.txt", WORK / f"{c}_facts.txt", WORK / f"{c}_out1.txt",
            max_tokens=TOKENS)
    merge(code)


def merge(code):
    c = code.lower()
    spec = json.loads((EP / f"{code}.json").read_text())
    lines = []
    for i, o in enumerate([WORK / f"{c}_out1.txt", WORK / f"{c}_out2.txt"]):
        s = o.read_text()
        if i == 0:
            js = json.loads(re.search(r"```json\s*(.*?)```", s, re.S).group(1))
            spec.update({k: v for k, v in js.items() if k in ("title", "chapters", "windows", "branches", "pauses")})
        for block in re.findall(r"```text\s*(.*?)```", s, re.S):
            lines += [x.strip() for x in block.splitlines() if x.strip() and not x.startswith("lượt|") and x.count("|") >= 2]
    (EP / f"{code}.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n")
    (EP / f"{code}.txt").write_text("\n".join(lines) + "\n")
    print(code, "merge", len(lines), "dòng")


def problems(code):
    data = L.spec(code)
    g = L.game(data)
    base = L.facts(data, g)
    n = len(g["rows"])
    side = L.branch_facts(data, g)
    win = [tuple(w) for w in data["windows"]]
    bad = []
    for i, (k, tone, text) in enumerate(L.load_script(code)):
        e = []
        if not 0 <= k <= n:
            e.append("lượt ngoài ván")
        else:
            extra = L.numbers(text) - L.numbers(base[k]) - L.numbers(base[0]) - L.numbers(side.get(k, ""))
            if extra:
                e.append(f"số không có trong facts {dict(extra)}")
            try:
                L.claims(text, k, base, g["rows"], 0, side.get(k, ""))
            except ValueError as x:
                e.append(f"sai sự kiện {x.args[0]}")
        w = words(L.spoken(text))
        if not 6 <= w <= 34:
            e.append(f"câu {w} từ khi đọc (phải 6–34; năm đọc thành nhiều chữ)")
        if tone not in ("A", "B", "C"):
            e.append("mã phải là A, B hoặc C")
        if tone == "C" and not any(a <= k <= b for a, b in win):
            e.append("câu C ngoài windows")
        if "|" in text or re.search(r"[\u4e00-\u9fff]", text):
            e.append("ký tự cấm")
        if re.search(r"hải\s*đăng", text, re.I):
            e.append("không nêu tên người dẫn trong lời đọc")
        hit = L.INNER.search(text)
        if hit:
            e.append(f"gán suy nghĩ/lời cho người thật ({hit.group()})")
        if e:
            bad.append((i, k, tone, text, e))
    return bad


def cleanup(code):
    """Bỏ nhánh, cửa sổ, chương, lượt dừng không hợp lệ (không sửa kỳ phổ)."""
    data = L.spec(code)
    g = L.game(data)
    base = L.facts(data, g)
    side = L.branch_facts(data, g)
    n = len(g["rows"])
    keep = {}
    for k, b in data["branches"].items():
        k_ = int(k)
        ok = k_ in side and len(b.get("text", [])) == 2
        if ok:
            try:
                L.proof(data, g, k_, b["line"])
                for t in b["text"] + [b["back"]]:
                    require(4 <= words(L.spoken(t)) <= 30 and "|" not in t and not L.INNER.search(t), "nhánh")
                    require(not (L.numbers(t) - L.numbers(side[k_]) - L.numbers(base[k_])), "số nhánh")
                    L.claims(t, k_, base, g["rows"], 0, side[k_])
            except (ValueError, AssertionError):
                ok = False
        if ok:
            keep[k] = b
    spec = json.loads((EP / f"{code}.json").read_text())
    dropped = sorted(set(data["branches"]) - set(keep), key=int)
    spec["branches"] = keep
    win = []
    for a, b in sorted(tuple(w) for w in spec["windows"]):
        if 1 <= a <= b <= n and b - a <= 5 and (not win or a > win[-1][1]) and \
                any(g["rows"][k - 1]["capture"] or g["rows"][k - 1]["check"] for k in range(a, b + 1)):
            win.append([a, b])
    spec["windows"] = win[:6]
    ch = {k: v for k, v in spec["chapters"].items() if 0 <= int(k) <= n and 1 <= len(v.split()) <= 5}
    ch.setdefault("0", "Ván cờ có thật")
    spec["chapters"] = dict(sorted(ch.items(), key=lambda x: int(x[0]))[:18])
    pace = {int(k): v for k, v in spec["pace"]["classes"].items()}
    cands = pause_candidates(g, pace)
    spec["pauses"] = {k: min(6, max(3, int(v))) for k, v in spec.get("pauses", {}).items() if int(k) in cands}
    spec["pauses"] = dict(sorted(spec["pauses"].items(), key=lambda x: int(x[0]))[:4])
    (EP / f"{code}.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n")
    if dropped:
        print(code, "bỏ nhánh lỗi", dropped)


REPAIR = """Bạn sửa từng câu lời bình cờ tướng (tiếng Việt) bị bộ kiểm từ chối. Mỗi câu kèm lỗi và dòng facts của đúng lượt đó (và lượt 0).
Viết lại câu cho đúng: chỉ dùng sự kiện, ký hiệu nước, số quân, số có trong facts của cùng lượt hoặc lượt 0; số viết bằng chữ số; 6–34 từ khi đọc (một năm như 1950 đọc thành nhiều chữ, nên câu có năm phải ngắn); không gán suy nghĩ, cảm xúc, lời nói cho kỳ thủ thật; không dấu ngoặc kép; không nêu tên người dẫn; giữ ý và giọng văn, giữ nguyên lượt. Nếu câu C nằm ngoài windows thì đổi mã thành B.
Nếu không thể sửa cho đúng, trả lời DROP cho câu đó.
ĐẦU RA: chỉ một khối ```text, mỗi dòng: số_thứ_tự|lượt|mã|lời (hoặc số_thứ_tự|DROP). Không viết gì khác."""


def fix(code, rounds=2):
    c = code.lower()
    cleanup(code)
    (WORK / "system_repair.txt").write_text(REPAIR)
    for r in range(rounds + 1):
        bad = problems(code)
        print(code, "vòng sửa", r, "câu lỗi", len(bad))
        if not bad:
            break
        lines = (EP / f"{code}.txt").read_text().splitlines()
        if r == rounds:
            drop = {i for i, *_ in bad}
            lines = [x for i, x in enumerate(lines) if i not in drop or x.startswith("0|")]
            (EP / f"{code}.txt").write_text("\n".join(lines) + "\n")
            print(code, "bỏ", len(drop), "câu không sửa được")
            break
        data = L.spec(code)
        g = L.game(data)
        base = L.facts(data, g)
        side = L.branch_facts(data, g)
        req = ["windows: " + json.dumps(data["windows"]), "dòng facts lượt 0: " + base[0], ""]
        for i, k, tone, text, e in bad:
            req.append(f"[{i}] {k}|{tone}|{text}\n  lỗi: {'; '.join(e)}\n  facts lượt {k}: {base[k]}" +
                       (f"\n  biến lượt {k}: {side[k]}" if k in side else ""))
        (WORK / f"{c}_repair{r}_in.txt").write_text("\n".join(req))
        api(f"{c}_repair{r}", WORK / "system_repair.txt", WORK / f"{c}_repair{r}_out.txt", WORK / f"{c}_repair{r}_in.txt",
            effort="medium", max_tokens=24000)
        out = (WORK / f"{c}_repair{r}_out.txt").read_text()
        block = re.search(r"```text\s*(.*?)```", out, re.S)
        new = {}
        for x in (block.group(1) if block else out).splitlines():
            m = re.match(r"\[?(\d+)\]?\|(.*)$", x.strip())
            if m:
                new[int(m.group(1))] = m.group(2).strip()
        result = []
        for i, x in enumerate(lines):
            if i in new:
                if new[i] != "DROP" and re.match(r"\d+\|[ABC]\|", new[i]) and new[i].split("|")[0] == x.split("|")[0]:
                    result.append(new[i])
                elif new[i] == "DROP" and not x.startswith("0|"):
                    continue
                else:
                    result.append(x)
            else:
                result.append(x)
        (EP / f"{code}.txt").write_text("\n".join(result) + "\n")
    balance(code)
    res = L.check(code)
    print(code, "check OK", json.dumps(res, ensure_ascii=False))


def ply_seconds(code):
    """Ước giây cho từng lượt (lời + nhánh + cảnh dừng) theo cách longform.estimate xếp cảnh."""
    data = L.spec(code)
    n = len(L.game(data)["rows"])
    lines = L.load_script(code)
    per = defaultdict(float)
    for k in range(n + 1):
        per[k] += L.estimate(0, [(0, t, x) for kk, t, x in lines if kk == k], [])
    for k, b in data["branches"].items():
        per[int(k)] += L.estimate(0, [], [[L.spoken(t) for t in b["text"] + [b["back"]]]])
    for k, v in data.get("pauses", {}).items():
        per[int(k)] += v
    total = L.estimate(n, lines, [[L.spoken(t) for t in b["text"] + [b["back"]]] for b in data["branches"].values()])
    return per, total


PAD = """Bạn bổ sung lời bình cờ tướng (tiếng Việt) cho những lượt nói quá ngắn so với nhịp video. Mỗi mục cho: lượt, số từ cần thêm, các câu hiện có của lượt đó, dòng facts của lượt đó và lượt 0.
Viết đúng MỘT câu mới cho mỗi lượt, dài khoảng số từ yêu cầu (đọc thành tiếng). Câu mới giải thích thêm trên bàn cờ: mục đích thế cờ của nước vừa đi, quân nào bị đe dọa hoặc được giải phóng, hoặc phương án máy thích nếu facts có (nói rõ là của máy). Không lặp ý câu sẵn có.
Chỉ dùng sự kiện, ký hiệu nước, số có trong facts của lượt đó hoặc lượt 0; số viết bằng chữ số; không gán suy nghĩ, cảm xúc, lời nói cho kỳ thủ thật; không dấu ngoặc kép; không nêu tên người dẫn; không câu hỏi. Mã giọng A (kể chuyên môn) hoặc B (bình luận sôi nổi), không dùng C.
ĐẦU RA: chỉ một khối ```text, mỗi dòng: lượt|mã|lời. Không viết gì khác."""


def tune(code):
    """Cân nhịp trước khi tổng hợp giọng: tập quá dài thì bỏ nhánh ở lượt vượt khung nhiều nhất;
    lượt quá ngắn thì nhờ API viết thêm một câu bám facts (rồi kiểm lại bằng fix)."""
    L.check_opening(code)
    spec = json.loads((EP / f"{code}.json").read_text())
    if spec.get("seconds") != list(SPAN):
        spec["seconds"] = list(SPAN)
        (EP / f"{code}.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n")
    cls = {int(k): v for k, v in spec["pace"]["classes"].items()}
    per, total = ply_seconds(code)
    dropped = []
    while total > SPAN[1]:
        spec = json.loads((EP / f"{code}.json").read_text())
        require(len(spec["branches"]) > MIN_BRANCHES, ("Tập vẫn quá dài dù đã bỏ nhánh", code, round(total)))
        over = sorted(spec["branches"], key=lambda k: -(per[int(k)] - L.PACE[cls.get(int(k), "key")][1]))
        k = over[0]
        dropped.append(int(k))
        del spec["branches"][k]
        (EP / f"{code}.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n")
        per, total = ply_seconds(code)
    if dropped:
        print(code, "bỏ nhánh cho vừa 30 phút", dropped, "còn", round(total), "giây")
    thin = [(k, L.PACE[v][0] - per[k]) for k, v in sorted(cls.items()) if per[k] < L.PACE[v][0] - 0.5]
    if thin:
        data = L.spec(code)
        g = L.game(data)
        base = L.facts(data, g)
        lines = (EP / f"{code}.txt").read_text().splitlines()
        req = ["dòng facts lượt 0: " + base[0], ""]
        for k, need in thin:
            have = [x for x in lines if x.split("|")[0] == str(k)]
            req.append(f"lượt {k}: thêm khoảng {max(8, min(26, round((need + 1) * L.WPS)))} từ\n  câu sẵn có: " +
                       " / ".join(x.split("|", 2)[2] for x in have) + f"\n  facts lượt {k}: {base[k]}")
        c = code.lower()
        (WORK / "system_pad.txt").write_text(PAD)
        (WORK / f"{c}_pad_in.txt").write_text("\n".join(req))
        api(f"{c}_pad", WORK / "system_pad.txt", WORK / f"{c}_pad_out.txt", WORK / f"{c}_pad_in.txt",
            effort="medium", max_tokens=24000)
        out = (WORK / f"{c}_pad_out.txt").read_text()
        block = re.search(r"```text\s*(.*?)```", out, re.S)
        add = {}
        for x in (block.group(1) if block else out).splitlines():
            m = re.match(r"(\d+)\|([AB])\|(.+)$", x.strip())
            if m and int(m.group(1)) in dict(thin) and "?" not in m.group(3):
                add[int(m.group(1))] = f"{m.group(1)}|{m.group(2)}|{m.group(3).strip()}"
        pauses = {int(k) for k in data.get("pauses", {})}
        result = []
        for i, x in enumerate(lines):
            k = int(x.split("|")[0])
            last = i + 1 == len(lines) or lines[i + 1].split("|")[0] != str(k)
            if k in add and last and (k + 1) in pauses:
                result.append(add.pop(k))  # câu hỏi trước lượt dừng phải là câu cuối của lượt
            result.append(x)
            if k in add and last:
                result.append(add.pop(k))
        (EP / f"{code}.txt").write_text("\n".join(result) + "\n")
        print(code, "thêm câu cho", len(thin) - len(add), "/", len(thin), "lượt ngắn")
    fix(code)
    per, total = ply_seconds(code)
    inside = sum(L.PACE[v][0] - 0.5 <= per[k] <= L.PACE[v][1] + 0.5 for k, v in cls.items())
    print(code, "nhịp ước", round(inside / len(cls), 3), "thời lượng ước", round(total))


def shares(code):
    lines = L.load_script(code)
    data = L.spec(code)
    tw = {x: sum(words(L.spoken(t)) for _, y, t in lines if y == x) for x in "ABC"}
    bw = sum(words(L.spoken(t)) for b in data["branches"].values() for t in b["text"] + [b["back"]])
    tot = sum(tw.values()) + bw
    return {"A": (tw["A"] + bw) / tot, "B": tw["B"] / tot, "C": tw["C"] / tot}


def retone(code, frm, to, idx):
    lines = (EP / f"{code}.txt").read_text().splitlines()
    k, tone, text = lines[idx].split("|", 2)
    require(tone == frm, "retone")
    lines[idx] = f"{k}|{to}|{text}"
    (EP / f"{code}.txt").write_text("\n".join(lines) + "\n")


def balance(code, c_max=0.105):
    """Giữ tỷ lệ từ để tỷ lệ thời lượng qua bộ phối: C ≤ 10,5%, B 26–34%, A 56–64%."""
    for _ in range(80):
        s = shares(code)
        lines = (EP / f"{code}.txt").read_text().splitlines()
        tones = [x.split("|", 2)[1] for x in lines]
        if s["C"] > c_max:
            idx = [i for i, t in enumerate(tones) if t == "C"]
            retone(code, "C", "B", next((i for i in idx if "máy" in lines[i].lower()), idx[-1]))
        elif s["C"] < 0.075:
            # Câu C chỉ được nằm trong cửa sổ cao trào: nâng câu B có dấu chấm than trong cửa sổ, tránh câu nhắc máy.
            wins = [tuple(w) for w in L.spec(code)["windows"]]
            idx = [i for i, t in enumerate(tones) if t == "B" and any(a <= int(lines[i].split("|")[0]) <= b for a, b in wins)
                   and "máy" not in lines[i].lower()]
            require(idx, ("Không còn câu B trong cửa sổ để nâng C", s))
            retone(code, "B", "C", next((i for i in idx if "!" in lines[i]), idx[0]))
        elif s["B"] > 0.34:
            idx = [i for i, t in enumerate(tones) if t == "B"]
            retone(code, "B", "A", next((i for i in idx if "máy chấm" in lines[i].lower()), idx[len(idx) // 2]))
        elif s["B"] < 0.26:
            idx = [i for i, t in enumerate(tones) if t == "A" and not lines[i].startswith("0|")]
            retone(code, "A", "B", next((i for i in idx if "!" in lines[i]), idx[len(idx) // 2]))
        elif s["A"] > 0.645:
            idx = [i for i, t in enumerate(tones) if t == "A" and not lines[i].startswith("0|")]
            retone(code, "A", "B", idx[len(idx) // 3])
        else:
            break
    print(code, "tỷ lệ từ", {k: round(v, 3) for k, v in shares(code).items()})


def pace_report(code):
    """Đo nhịp thật sau phối tiếng: thời lượng mỗi lượt (cảnh dừng, nhánh, lời) so với khoảng của loại nước."""
    tl = json.loads((OUT / f"{code}.timeline.json").read_text())
    spec = L.spec(code)
    cls = {int(k): v for k, v in spec["pace"]["classes"].items()}
    spent = defaultdict(float)
    for c in tl["scenes"]:
        k = c["ply"] + (c["kind"] in ("pause", "variation", "return"))
        spent[k] += (c["to_frame"] - c["from_frame"]) / 30
    rows = []
    ok = 0
    for k, v in sorted(cls.items()):
        lo, hi = L.PACE[v]
        inside = lo - 0.5 <= spent[k] <= hi + 0.5
        ok += inside
        rows.append(dict(ply=k, kind=v, seconds=round(spent[k], 1), low=lo, high=hi, ok=inside))
    by = {x: [r for r in rows if r["kind"] == x] for x in L.PACE}
    report = dict(code=code, seconds=round(tl["frames"] / 30, 1), plies=len(rows), within=ok, share=round(ok / len(rows), 3),
                  by_kind={x: dict(count=len(v), within=sum(r["ok"] for r in v),
                                   median=sorted(r["seconds"] for r in v)[len(v) // 2] if v else None) for x, v in by.items()},
                  pauses={k: v for k, v in spec.get("pauses", {}).items()}, rows=rows)
    (OUT / f"{code}.pace.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, ensure_ascii=False))
    return report


# ---------- dựng ----------
ENV1 = "OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1"


def voice(code):
    """Giọng đọc 4 tiến trình song song rồi một lượt kiểm đủ (preset giọng nội bộ, không đọc tên MC)."""
    L.check_opening(code)
    sh(f"python3 -m klib.longform build {code}", CACHE / f"build_{code}.log")
    plan = f"out/v5/{code}.json"
    procs = [subprocess.Popen(f"{ENV1} cache/v5/tts/bin/python -m klib.speech {plan} --shard={k}/4 > {CACHE}/tts_{code}_{k}.log 2>&1",
                              shell=True, cwd=ROOT) for k in range(4)]
    for x in procs:
        x.wait()
    sh(f"{ENV1} cache/v5/tts/bin/python -m klib.speech {plan}", CACHE / f"tts_{code}.log")
    print(code, "giọng xong")


def timeline(code):
    """Phối tiếng và dựng timeline (không mã hóa hình) để chọn đoạn 3D và đo nhịp."""
    sh(f"python3 -c \"from pathlib import Path; from klib.studio import render; render(Path('out/v5/{code}.json'), preview=True)\"",
       CACHE / f"timeline_{code}.log")
    # Bản xem trước không vẽ phụ đề: kiểm trước mọi câu vừa 2 dòng, để không hỏng ở bước dựng hình dài.
    from .studio import caption
    bad = []
    for c in json.loads((OUT / f"{code}.timeline.json").read_text())["scenes"]:
        try:
            c["text"] and caption(c["text"])
        except ValueError:
            bad.append((c["ply"], c["text"][:80]))
    require(not bad, ("Câu quá dài cho phụ đề 2 dòng, tách câu trong kịch bản", bad))
    return pace_report(code)


def pick_3d(code, limit=3, cap=16 * 30):
    """Chọn tối đa 3 đoạn cho hoạt cảnh 3D: nước then chốt có ăn quân của ván thật, ưu tiên lượt dừng và nước hay."""
    tl = json.loads((OUT / f"{code}.timeline.json").read_text())
    spec = L.spec(code)
    cls = {int(k): v for k, v in spec["pace"]["classes"].items()}
    pauses = {int(k) for k in spec.get("pauses", {})}
    by = defaultdict(list)
    for c in tl["scenes"]:
        if c["kind"] == "main":
            by[c["ply"]].append(c)
    cands = []
    for k, cs in by.items():
        mv = cs[0]
        if k and mv["move"] and cls.get(k) == "key" and (mv["capture"] or mv["check"]):
            score = (3 if k in pauses or (k - 1) in pauses else 0) + (2 if mv["capture"] else 0) + (1 if mv["check"] else 0)
            cands.append((score, k, mv["from_frame"], min(cs[-1]["to_frame"], mv["from_frame"] + cap)))
    chosen = []
    for score, k, a, b in sorted(cands, key=lambda x: (-x[0], x[1])):
        if all(b <= x[2] or a >= x[3] for x in chosen):
            chosen.append((score, k, a, b))
        if len(chosen) == limit:
            break
    return sorted(chosen, key=lambda x: x[2])


def battle(code):
    """Dựng các đoạn 3D bằng V6 từ chính timeline, kiểm đồng bộ ≤ 1 khung, rồi ghi out/v5/<mã>.pip.json."""
    pip = []
    for _, k, a, b in pick_3d(code):
        tag = f"{code}_3d_{k:03}"
        if not (ROOT / "out/v6" / f"{tag}.make.json").exists():
            sh(f"python3 -m v6.make {code} --from {a} --to {b} --tag {tag} --no-watermark --jobs 4", CACHE / f"v6_{tag}.log")
        res = json.loads((ROOT / "out/v6" / f"{tag}.make.json").read_text())
        require(res["gates"]["sync"]["pass"], ("3D lệch nhịp", tag, res["gates"]["sync"]))
        pip.append({"file": f"out/v6/{tag}.battle.mp4", "from": a, "to": b, "ply": k, "sync": res["gates"]["sync"]})
    (OUT / f"{code}.pip.json").write_text(json.dumps(pip, ensure_ascii=False, indent=1))
    print(code, "3D", [(x["ply"], x["from"], x["to"], x["sync"]["max_offset_frames"]) for x in pip])


LEFT3D = dict(width=504, height=526)  # khung 3D cột trái của studio (Left3D.BOX trừ dải nhãn)
SEG3D = 150  # mỗi nước thật: 5 giây chiến trường tính từ đầu cảnh, va chạm ở hit_frame
INTRO3D = 300  # mở đầu: 10 giây toàn cảnh hai đạo quân
# Góc quay cột trái. "ban": máy đặt cao, đứng yên, thấy trọn bàn ô đậm nhạt như bàn cờ vua (chủ kênh duyệt 22/12/2026).
# "can": mẫu B cũ, quay sát quân đi và quân bị bắt. Đổi lại bằng XQ_LEFT3D=can.
VIEW3D = "ban"


def left_episode(code, kind, a, b, view=None, timeline=None):
    """Cảnh 3D của một đoạn cột trái và hậu tố tệp (mỗi góc quay một bộ nhớ đệm riêng, không dùng lẫn MP4)."""
    from v6 import episode
    view = view or os.environ.get("XQ_LEFT3D") or VIEW3D
    require(view in ("ban", "can"), ("Góc quay cột trái không hợp lệ", view))
    if view == "ban":
        ep = episode.build(code, a, b, theme="hanso_ban", timeline=timeline, **LEFT3D)
        ep["boardView"] = True
        return ep, "_ban2"
    ep = episode.build(code, a, b, timeline=timeline, **LEFT3D)
    if kind == "main":  # mẫu B: giữ quân đi và quân bị bắt trong khung
        ep["focusMove"] = True
        ep["exposure"] = 1.1  # cảnh cận tối trên điện thoại (Vision QA); mặc định sân 0,92
        return ep, "_focus2"  # focus2: biển ghi phe, phơi sáng 1,1 (focus1 = mẫu B gốc)
    return ep, ""


def left_segments(code):
    """Các đoạn 3D cột trái: một đoạn toàn cảnh mở đầu và một đoạn cho MỌI nước của ván thật (không dựng nhánh máy:
    lúc chiếu nhánh, cột trái là bàn thế gốc V5)."""
    tl = json.loads((OUT / f"{code}.timeline.json").read_text())
    sc = tl["scenes"]
    segs = []
    if not sc[0].get("move"):
        a = sc[0]["from_frame"]  # sau INTRO KÊNH; "intro" ở đây là toàn cảnh 3D, không phải INTRO KÊNH
        segs.append(("intro", 0, a, min(sc[0]["to_frame"], a + INTRO3D)))
    for c in sc:
        if c.get("move") and c["kind"] == "main":
            segs.append(("main", c["ply"], c["from_frame"], min(c["to_frame"], c["from_frame"] + SEG3D)))
    return segs


def sync_of(ep_path, ep):
    """Đo lệch giữa va chạm 3D và hit_frame của bàn 2D (cùng cách v6.make.gates)."""
    from v6.make import check_sync
    from v6.render.render import NODE
    probe = ep_path.with_suffix("").with_suffix(".probe.json")
    subprocess.run([NODE, str(ROOT / "v6/render/capture.mjs"), "probe", "--episode", str(ep_path),
                    "--out", str(probe)], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    return check_sync(ep, json.loads(probe.read_text()))


def battle3d(code, workers=4):
    """Chiến trường V6 ở cột trái cho mọi nước thật, dựng song song từng đoạn (tiếp tục được), kiểm đồng bộ ≤ 1 khung,
    ghi out/v5/<mã>.left3d.json. Bàn 2D V5 giữ nguyên; bảng máy chấm ở cột phải luôn hiện."""
    from concurrent.futures import ThreadPoolExecutor
    from v6.render.render import render
    from .render_cache import workers as capacity, write_json
    (ROOT / "out/v6").mkdir(parents=True, exist_ok=True)

    def one(sg):
        kind, ply, a, b = sg
        ep, suffix = left_episode(code, kind, a, b)
        ep_path = ROOT / "out/v6" / f"{code}_L{a:06d}_{b:06d}{suffix}.ep.json"
        battle = ep_path.with_suffix("").with_suffix(".battle.mp4")
        write_json(ep_path, ep)
        # render xác minh băm mỗi đoạn, kể cả khi MP4 đã tồn tại.
        render(ep_path, jobs=1, seg=b - a)
        return {"file": str(battle.relative_to(ROOT)), "from": a, "to": b, "ply": ply, "kind": kind, "sync": sync_of(ep_path, ep)}

    segs = left_segments(code)
    with ThreadPoolExecutor(capacity(workers)) as pool:
        res = list(pool.map(one, segs))
    bad = [(x["ply"], x["sync"]) for x in res if not x["sync"]["pass"]]
    require(not bad, ("3D lệch nhịp", bad))
    write_json(OUT / f"{code}.left3d.json", res)
    old = OUT / f"{code}.pip.json"
    if old.exists():
        old.rename(CACHE / f"{code}.pip.v1.json")  # bố cục cũ: 3D nhỏ ở cột phải, thay bằng cột trái
    print(code, "3D cột trái", len(res), "đoạn,", sum(x["to"] - x["from"] for x in res), "khung, lệch tối đa",
          max(x["sync"]["max_offset_frames"] for x in res))


def final(code):
    """Dựng hình có thủy vân + khung 3D, kiểm video, master −14 LUFS, cổng tên MC, bản xem trước 720p."""
    before = json.loads((OUT / f"{code}.timeline.json").read_text())
    for x in (".timeline.json", ".srt"):
        (OUT / f"{code}{x}").rename(CACHE / f"{code}{x}.pre")
    sh(f"python3 -m klib.studio out/v5/{code}.json", CACHE / f"studio_{code}.log")
    after = json.loads((OUT / f"{code}.timeline.json").read_text())
    require([(c["from_frame"], c["to_frame"]) for c in before["scenes"]] == [(c["from_frame"], c["to_frame"]) for c in after["scenes"]],
            "Timeline đổi giữa bản chọn 3D và bản dựng")
    sh(f"python3 -m klib.videoqa out/v5/{code}.mp4", CACHE / f"qa_{code}.log")
    sh(f"python3 -m klib.master out/v5/{code}.mp4", CACHE / f"master_{code}.log")
    sh(f"python3 -m klib.namegate post out/v5/{code}_master.mp4 --threads=2", CACHE / f"namegate_{code}.log")
    sh(f"ffmpeg -v error -y -i out/v5/{code}_master.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -preset veryfast "
       f"-crf 30 -tune stillimage -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 128k "
       f"-movflags +faststart out/v5/{code}_preview720.mp4")
    print(code, "dựng xong", (CACHE / f"qa_{code}.log").read_text().strip().splitlines()[-1][:200])


def run(code):
    """Trọn chuỗi một tập sau khi đã prep/brief: lời (API) → sửa → giọng → timeline → 3D → dựng → gói SEO → Shorts → QA.
    Bước nào đã có đầu ra hợp lệ thì bỏ qua; dừng ngay ở bước lỗi (không hạ chuẩn để chạy tiếp)."""
    from . import ldseo, ldqa
    if not (EP / f"{code}.txt").exists():
        write(code)
        fix(code)
    if not (ROOT / "out/v5" / f"{code}.json").exists():
        tune(code)
    if not (ROOT / "out/v5" / f"{code}.json").exists() or not (OUT / f"{code}.timeline.json").exists():
        voice(code)
        timeline(code)
    if not (OUT / f"{code}.left3d.json").exists():
        battle3d(code)
    if not (OUT / f"{code}_master.mp4").exists():
        final(code)
    require(code in ldseo.editorial(), ("Thiếu biên tập SEO trong klib/scripts/ldt/seo.json", code))
    if not list((OUT / "goi_ldt").glob(f"*_{code}/*_{code}.json")):
        ldseo.pack(code)
    if not (OUT / "shorts" / f"{code}S_master.mp4").exists():
        ldseo.short(code)
    rep = ldqa.score(code)
    require(rep["passed"], ("QA chưa đạt", code, rep["total"]))
    return rep


if __name__ == "__main__":
    stage, code = sys.argv[1], sys.argv[2]
    {"prep": prep, "brief": brief, "write": write, "merge": merge, "fix": fix, "balance": balance,
     "pace": pace_report, "tune": tune, "voice": voice, "timeline": timeline, "battle": battle, "battle3d": battle3d, "final": final, "run": run}[stage](code)
