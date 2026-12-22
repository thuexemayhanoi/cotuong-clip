"""Chuỗi ldt cho hai loạt: LD giữ nguyên từng chữ, TH21–TH38 đúng loạt mới, nhịp gọn, và chế độ XQ_NO_API.

Không cần mạng, không cần biên bản chấm máy: ván LD dựng lại từ bảng facts đã lưu trong Git.
"""

import hashlib
import json
import re
from types import SimpleNamespace

import pytest

from engine import START, board, step, ff, V, up
from klib import ldseries as S, ldt, longform as L
from klib.brand_intro import SUMMARY_SECONDS, SUMMARY_WORDS

SCRIPTS = ldt.ROOT / "klib/scripts/ldt"
# Băm đề bài do mã trước khi tách loạt tạo ra (commit 6d69d07) từ đúng dữ liệu này.
GOLD = {
    "LD01": ("bf06a18aa070985b5024d70d947760800f8586671bc45115cd41c4e017b3e6cd", "6972d3b3424419bfaa0fb5c83df0f0c62979ccecc7f7965ff46e90393e32437d"),
    "LD02": ("4ba042d1d0346dd1f211859e7339047637d17c5c58c9ea7bf72625d757c20860", "48bcbed527d6e3d2ea701d87807499bfc938c60816eea96f8be1e4b9d5e0aae8"),
    "LD03": ("af88f0dbacc20c16a185bf4f1059ea9d237977a9db791e487374baf054a94368", "17c490d37d12532ae9e9cc959f23e3bb5af985af32d8c596dc9015a6f154237c"),
    "LD04": ("74b2ffd86e8668b5ceca9ce3d755dff0f971a5754463d365ebb7cf63749eba25", "8d00571a1457b84905c85ca3eb545a91080137b7e34b13fcb13ad14400e70683"),
}


def record(code):
    return json.loads((ldt.ROOT / f"klib/records/{code}.json").read_text())


def replay(code, keys=()):
    """Ván và nhận xét máy giả: từ facts đã lưu (LD) hoặc chỉ từ kỳ phổ, với keys là các lượt có nhãn máy (TH)."""
    facts, deep, rows, judge, fen = {}, {}, [], {}, START
    saved = SCRIPTS / f"{code.lower()}_facts.txt"
    if code.startswith("LD"):
        for x in saved.read_text().splitlines():
            k, t = x.split("|", 1)
            if t.startswith("biến|"):
                deep[int(k)] = t[5:]
            else:
                facts[int(k)] = t
    for i, m in enumerate(record(code)["moves"], 1):
        after, t = step(fen, m), facts.get(i, "")
        rows.append(dict(ply=i, side=fen.split()[1], move=m, before=fen, after=after, capture=board(fen).get(m[2:]),
                         check=ff.gives_check(V, fen, [up(m)])))
        label = re.search(r"máy đánh giá: ([^;]+)", t)
        judge[i] = dict(label=label.group(1) if label else ("nước hay" if i in keys else None),
                        played_best="trùng nước máy chọn" in t.split("máy đánh giá")[0] or i in keys,
                        after=("mate" if "sau nước này máy thấy chiếu bí" in t else "cp", 0))
        fen = after
    deep = deep or {k: "biến" for k in keys}
    return dict(rows=rows, mode="history", history=dict(single_source=code.startswith("TH"))), judge, deep, facts


@pytest.fixture
def stage(monkeypatch, tmp_path):
    """Thư mục làm việc tạm; trả hàm nạp một ván giả."""
    monkeypatch.setattr(ldt, "WORK", tmp_path)
    monkeypatch.setattr(ldt, "EP", tmp_path)
    monkeypatch.setattr(L, "EP", tmp_path)
    monkeypatch.delenv("XQ_NO_API", raising=False)

    def load(code, keys=()):
        g, judge, deep, facts = replay(code, keys)
        monkeypatch.setattr(L, "game", lambda spec: g)
        monkeypatch.setattr(L, "judge", lambda _: judge)
        monkeypatch.setattr(L, "branch_facts", lambda spec, _: deep)
        monkeypatch.setattr(L, "facts", lambda spec, _=None: facts)
        return g, facts
    return load


def th_brief(stage, tmp_path, code, share=.15):
    n = len(record(code)["moves"])
    keys = tuple(range(13, n, max(1, round(1 / share))))
    g, _ = stage(code, keys)
    pace = ldt.classes(g)
    plan = ldt.budget(pace)
    (tmp_path / f"{code}.json").write_text(json.dumps(dict(
        code=code, source=f"history/{code}", history=code, brand="Tam Hùng Kỳ Đài", title="x",
        pace=dict(classes=pace, mode=plan["mode"], words=plan["words"]))))
    ldt.brief(code)
    return [(tmp_path / f"{code.lower()}_brief{p}.txt").read_text() for p in (1, 2)], plan


# ---------- cấu hình loạt ----------

def test_series_by_code():
    ld, th = S.series("LD01"), S.series("TH21")
    assert (ld.brand, ld.system, ld.model, ld.seo, ld.package, ld.shorts) == \
        ("Lâm Dịch Tiên – Vô Địch Trung Pháo", "system.txt", "claude-opus-5-5", "seo.json", "goi_ldt", True)
    assert (th.brand, th.system, th.model, th.effort, th.seo, th.package, th.shorts) == \
        ("Tam Hùng Kỳ Đài", "system_hv.txt", "claude-opus-5-6", "high", "seo_hv.json", "goi_hv", False)
    assert th.package_name("TH21") == "01_TH21" and th.package_name("TH38") == "18_TH38" and ld.package_name("LD04") == "04_LD04"
    for bad in ("TH01", "TH20", "TH39", "C01"):
        with pytest.raises(ValueError):
            S.series(bad)


@pytest.mark.parametrize("code", sorted(GOLD))
def test_ld_brief_is_unchanged(stage, tmp_path, code):
    (tmp_path / f"{code}.json").write_text((ldt.ROOT / f"klib/scripts/ep/{code}.json").read_text())
    stage(code)
    ldt.brief(code)
    for part, gold in zip((1, 2), GOLD[code]):
        assert hashlib.sha256((tmp_path / f"{code.lower()}_brief{part}.txt").read_bytes()).hexdigest() == gold, part
    assert (tmp_path / f"{code.lower()}_brief2.txt").read_text() == (SCRIPTS / f"{code.lower()}_brief2.txt").read_text()


# ---------- đề bài TH ----------

def test_th_brief_belongs_to_its_series(stage, tmp_path):
    (p1, p2), _ = th_brief(stage, tmp_path, "TH21")
    for text in (p1, p2):
        assert not re.search(r"Lâm Dịch Tiên|Trung Pháo|\bquê\b|Shorts", text)
        assert "Đỏ Hồ Vinh Hoa (đội Thượng Hải), Đen Vương Gia Lương (đội Hắc Long Giang)" in text
        assert "theo một nguồn" in text and "loạt Tam Hùng Kỳ Đài, kênh Kỳ Đài Phong Vân" in text
        assert "CHỐNG LẶP" not in text
    assert f"TỐI ĐA {SUMMARY_WORDS} từ" in p1 and f"trong {SUMMARY_SECONDS} giây" in p1 and "trước giây 43" in p1 and '"có thật"' in p1
    assert "đăng ký kênh" in p2 and "bình luận" in p2 and "bài học" in p2


def test_th_brief_includes_the_shared_table(stage, tmp_path):
    table = (SCRIPTS / "hv_chong_lap.md").read_text()
    (tmp_path / "hv_chong_lap.md").write_text(table)
    for text in th_brief(stage, tmp_path, "TH23")[0]:
        assert "Chuyện riêng: Một ván, hai độ dài" in text and "Kiểu câu móc: Con số: 151 và 179." in text and "- TH23: kho cụt" in text
        assert "## Luật lời" in text and "| TH16 | Nhà vô địch năm 1977" in text and "CHỈ kể chuyện tiểu sử được giao cho TH23" in text
        assert "Đông Bắc Hổ" not in text and "http" not in text and "dự phòng" not in text
    for code in S.TH.codes:
        assert f"## Phần giao riêng cho {code}" in ldt.apart_for(code, table)
    with pytest.raises(ValueError, match="chống lặp"):
        ldt.apart_for("TH21", table.replace("| TH21 |", "| TH99 |"))


@pytest.mark.parametrize("code", S.TH.codes)
def test_next_episode_teaser_is_true_and_hides_the_result(stage, tmp_path, code):
    lead, secret = ldt.closing(code)
    nxt = S.next_code(code)
    if code == "TH38":
        assert nxt is None and S.teaser(code) is None and "tập CUỐI" in lead and "từ tập đầu" in lead and not secret
        return
    r = record(nxt)
    said = S.teaser(code)
    assert str(r["year"]) in said and f"{r['red']['name']} cầm Đỏ" in said and S.plain(r["event"]) in said and "(" not in said
    assert not re.search(r"thắng|thua|\bhòa\b|TH\d", said) and said in lead
    assert ldt.CUT[r["result"]] in secret and "tuyệt đối không đưa vào lời" in secret


def test_teaser_reaches_the_facts_table_only_for_this_group():
    """Năm và tên giải của ván kế phải nằm trong facts lượt cuối, nếu không câu dẫn bị chặn là số liệu mới."""
    g = replay("TH21")[0]
    h = dict(record("TH21"), sources=[], support=dict(min_per_ply=1, ends=[], results=[]), single_source=True)
    pv = [dict(kind="cp", value=0, line=[r["move"]]) for r in g["rows"]]
    for r, p in zip(g["rows"], pv):
        r["search"] = dict(pv=[p], bestmove=r["move"])
    g.update(history=h, final=g["rows"][-1]["search"], result=h["result"], nodes=1)
    spec = dict(source="history/khong-co")
    last = L.history_facts(spec, g)[len(g["rows"])]
    assert S.teaser("TH21") in last and L.numbers("năm 1960") <= L.numbers(last)
    for other in ("TH05", "LD01", "TH38"):
        g["history"] = dict(h, id=other)
        assert "tập sau" not in L.history_facts(spec, g)[len(g["rows"])]


def test_system_prompt_for_th():
    text, old = (SCRIPTS / "system_hv.txt").read_text(), (SCRIPTS / "system.txt").read_text()
    assert not re.search(r"Lâm Dịch Tiên|Trung Pháo|\bquê\b|đối chiếu nhiều nguồn", text)
    assert '"theo một nguồn"' in text and "đăng ký kênh" in text and "Tam Hùng Kỳ Đài" in text
    assert f"tối đa {SUMMARY_SECONDS} giây" in text and f"không quá {SUMMARY_WORDS} từ" in text
    keep = [x for x in old.splitlines() if x not in text.splitlines()]
    assert len(keep) == 5, "chỉ đổi đoạn mở, luật A, F, 2 và 4; mọi luật cứng khác giữ nguyên"


# ---------- nhịp ----------

def fake_pace(n, share):
    keys = round(n * share)
    return {k: "opening" if k <= 10 else "key" if k > n - keys else "middle" for k in range(1, n + 1)}


@pytest.mark.parametrize("code", S.TH.codes)
@pytest.mark.parametrize("share", [.08, .15, .3, .45, .55])
def test_budget_fits_fifteen_to_thirty_minutes(code, share):
    n = len(record(code)["moves"])
    plan = ldt.budget(fake_pace(n, share))
    assert ldt.SPAN[0] + 30 <= plan["seconds"] <= ldt.AIM[1], plan
    assert n <= ldt.COMPACT_PLIES or plan["mode"] == "compact"
    limits = L.pace_range({"pace": plan})
    for x, w in plan["words"].items():
        assert limits[x][0] <= ldt.line_seconds(w) <= limits[x][1], (x, w)
    assert plan["min_words"] < plan["total_words"] < plan["max_words"]


def test_long_games_use_the_compact_rhythm_and_others_do_not(stage, tmp_path):
    assert [c for c in S.TH.codes if len(record(c)["moves"]) > ldt.COMPACT_PLIES] == ["TH23", "TH26", "TH35", "TH36"]
    (p1, _), plan = th_brief(stage, tmp_path, "TH23")
    assert plan["mode"] == "compact" and "NHỊP GỌN" in p1 and "middle → 5–12 giây" in p1 and "key → 10–24 giây" in p1
    (p1, _), plan = th_brief(stage, tmp_path, "TH28")
    assert plan["mode"] == "standard" and "NHỊP GỌN" not in p1 and "middle → 10–20 giây" in p1


def test_pace_range_has_only_two_sets():
    assert L.pace_range({}) == L.pace_range({"pace": {"classes": {}}}) == L.PACE == {"opening": (5, 8), "middle": (10, 20), "key": (20, 40)}
    assert L.pace_range({"pace": {"mode": "compact", "seconds": {"key": [1, 99]}}}) == L.PACE_COMPACT
    with pytest.raises(ValueError):
        L.pace_range({"pace": {"mode": "tự đặt"}})


# ---------- không API ----------

LINE = "Nước này giữ thế trận vững vàng và mở thêm đường ra cho các quân phía sau, chờ dịp phản công."
INTRO = ["Đây là một ván cờ có thật, chép lại từ kỳ phổ còn lưu.", "Kỳ phổ này theo một nguồn, kênh nói rõ để quý vị biết.",
         "Hai kỳ thủ ngồi trước bàn cờ với đủ quân hai bên.", "Máy chỉ chấm điểm sau ván, không chọn nước thay ai.",
         "Mời quý vị cùng tôi bước vào nước đầu tiên."]


def script(stage, tmp_path, monkeypatch, code="LD01"):
    """Kịch bản sạch viết bằng máy cho ván LD01: đủ lượt, đúng nhịp, có câu C trong cửa sổ."""
    from klib import namegate
    monkeypatch.setenv("XQ_NO_API", "1")
    monkeypatch.setattr(ldt, "api", lambda *a, **k: pytest.fail("đã gọi API"))
    monkeypatch.setattr(L, "found_arts", lambda g: {})
    g, facts = stage(code)
    spec = json.loads((ldt.ROOT / f"klib/scripts/ep/{code}.json").read_text())
    spec.update(branches={}, pauses={}, windows=[[14, 19]], chapters={"0": "Ván cờ có thật"}, title="Ván cờ có thật")
    (tmp_path / f"{code}.json").write_text(json.dumps(spec, ensure_ascii=False))
    lines = [f"0|A|{x}" for x in INTRO]
    for k in range(1, len(g["rows"]) + 1):
        for j in range({"opening": 1, "middle": 3, "key": 8}[spec["pace"]["classes"][str(k)]]):
            lines.append(f"{k}|{'C' if 14 <= k <= 19 and j % 2 else 'AAB'[(k + j) % 3]}|{LINE}")
    path = tmp_path / f"{code}.txt"
    path.write_text("\n".join(lines) + "\n")
    return path


def test_no_api_clean_script_passes_and_clears_the_todo(stage, tmp_path, monkeypatch, capsys):
    path = script(stage, tmp_path, monkeypatch)
    before = [x.split("|", 2)[2] for x in path.read_text().splitlines()]
    ldt.todo_path("LD01").write_text("việc cũ")
    ldt.tune("LD01")
    out = capsys.readouterr().out
    assert "check OK" in out and "thời lượng ước" in out and "tỷ lệ từ" in out
    assert not ldt.todo_path("LD01").exists()
    assert [x.split("|", 2)[2] for x in path.read_text().splitlines()] == before


@pytest.mark.parametrize("step_", ["fix", "tune"])
def test_no_api_lists_every_fault_and_deletes_nothing(stage, tmp_path, monkeypatch, capsys, step_):
    path = script(stage, tmp_path, monkeypatch)
    lines = path.read_text().splitlines()
    lines = [x for x in lines if not x.startswith("5|")]                       # lượt không có lời
    first = next(i for i, x in enumerate(lines) if x.startswith("13|"))
    lines[first:first + 4] = ["13|A|Nước này được 777 điểm trong mắt người xem hôm ấy."]  # số bịa, và lượt quá ngắn
    path.write_text("\n".join(lines) + "\n")
    spec = json.loads((tmp_path / "LD01.json").read_text())
    spec["branches"] = {"3": {"line": ["a", "b"], "text": ["x"], "back": "y"}}
    spec["windows"].append([1, 2])
    (tmp_path / "LD01.json").write_text(json.dumps(spec, ensure_ascii=False))
    held = path.read_text(), (tmp_path / "LD01.json").read_text()
    with pytest.raises(SystemExit) as stop:
        getattr(ldt, step_)("LD01")
    todo = ldt.todo_path("LD01").read_text()
    assert stop.value.code == 1 and todo.strip() in capsys.readouterr().out
    assert "777" in todo and "lượt 5: chưa có câu nào" in todo and "nhánh lượt 3" in todo and "windows [1, 2]" in todo
    assert path.read_text() == held[0]
    now, old = json.loads((tmp_path / "LD01.json").read_text()), json.loads(held[1])
    assert now["branches"] == old["branches"] and now["windows"] == old["windows"]
    if step_ == "tune":
        need = re.search(r"lượt 13 \(middle\) quá ngắn.*thêm khoảng (\d+) từ", todo)
        assert need and 10 <= int(need.group(1)) <= 45


def test_no_api_blocks_every_call(monkeypatch, tmp_path):
    monkeypatch.setenv("XQ_NO_API", "1")
    with pytest.raises(ValueError, match="không gọi API"):
        ldt.api("x", tmp_path / "s", tmp_path / "o")


# ---------- model ----------

def fake_client(calls, stop):
    class Stream:
        def __init__(self, kw):
            calls.append(kw)

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def get_final_message(self):
            return SimpleNamespace(usage=SimpleNamespace(input_tokens=1_000_000, output_tokens=1_000_000), model=calls[-1]["model"],
                                   content=[SimpleNamespace(type="text", text="xong")], stop_reason=stop)

    plain = SimpleNamespace(stream=lambda **k: pytest.fail("phải gọi nhánh fallbacks"))
    client = SimpleNamespace(messages=plain, beta=SimpleNamespace(messages=SimpleNamespace(stream=lambda **k: Stream(k))))
    return SimpleNamespace(APIStatusError=RuntimeError, APIConnectionError=OSError), client


@pytest.mark.parametrize("stop", ["end_turn", "refusal", "schema_enforcement_failed"])
def test_new_model_request_price_and_stop_reasons(monkeypatch, tmp_path, stop):
    from v6 import claude_api as C
    calls = []
    for name, file in (("LEDGER", "l"), ("RESERVE", "r"), ("LOCK", "k"), ("CACHE_DIR", "c")):
        monkeypatch.setattr(C, name, tmp_path / file)
    monkeypatch.setenv("V6_API_BUDGET_USD", "100")
    monkeypatch.setattr(C, "_client", lambda: fake_client(calls, stop))
    monkeypatch.setattr(ldt, "WORK", tmp_path)
    monkeypatch.delenv("XQ_NO_API", raising=False)
    for x in ("system_hv.txt", "th21_brief1.txt", "th21_brief2.txt", "th21_facts.txt", "style_sample.txt"):
        (tmp_path / x).write_text(x)
    monkeypatch.setattr(ldt, "merge", lambda code: None)
    if stop == "end_turn":
        ldt.write("TH21")
        assert C.spent_usd() == 48 and len(calls) == 2
    else:
        with pytest.raises(C.ApiUnavailable, match=stop):
            ldt.write("TH21")
        assert not (tmp_path / "th21_out1.txt").exists() and not (tmp_path / "c").exists()
    kw = calls[0]
    assert kw["model"] == "claude-opus-5-6" and kw["fallbacks"] == "default" and kw["betas"] == ["server-side-fallback-2026-07-01"]
    assert kw["output_config"] == {"effort": "high"} and "thinking" not in kw and "temperature" not in kw
    assert kw["system"][0]["text"] == "system_hv.txt"
    assert C.PRICING["claude-opus-5-6"] == {"input": 4.0, "output": 20.0, "cache_write": 5.0, "cache_read": .2}


# ---------- run ----------

def test_run_skips_shorts_for_th(monkeypatch, tmp_path):
    from klib import ldqa, ldseo
    (tmp_path / "TH21.txt").write_text("x")
    for x in (".json", ".timeline.json", ".left3d.json", "_master.mp4"):
        (tmp_path / f"TH21{x}").write_text("x")
    done = []
    monkeypatch.setattr(ldt, "EP", tmp_path)
    monkeypatch.setattr(ldt, "OUT", tmp_path)
    monkeypatch.setattr(ldt, "tune", lambda code: done.append("tune"))
    monkeypatch.setattr(ldt, "voice", lambda code: done.append("voice"))
    monkeypatch.setattr(ldt, "timeline", lambda code: done.append("timeline"))
    monkeypatch.setattr(ldseo, "editorial", lambda code: {code: {}})
    monkeypatch.setattr(ldseo, "pack", lambda code: done.append("pack"))
    monkeypatch.setattr(ldseo, "short", lambda code: done.append("short"))
    monkeypatch.setattr(ldqa, "score", lambda code: dict(passed=True, total=90))
    ldt.run("TH21")
    assert "pack" in done and "short" not in done
