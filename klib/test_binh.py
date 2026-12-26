"""Kiểm PV9 bằng kỳ phổ B15 đã lưu. Không cần dịch vụ ngoài hoặc biên bản tìm kiếm sâu."""
import json
from pathlib import Path

import pytest

from engine import board, ff, legal, load, step, up, V
from klib import binh as B, ldt, longform as L, m100, mix


def replay(name):
    tags, moves, fens = load(Path(__file__).parent / "evidence/M100" / (name + ".pgn"))
    rows = [dict(ply=i + 1, side=fens[i].split()[1], move=m, before=fens[i], after=fens[i + 1],
                 capture=board(fens[i]).get(m[2:]), check=ff.gives_check(V, fens[i], [up(m)]))
            for i, m in enumerate(moves)]
    return dict(rows=rows, start=fens[0], result=tags["Result"], players=[tags["Red"], tags["Black"]])


@pytest.fixture
def pilot(monkeypatch):
    monkeypatch.setattr(L, "EP", B.GUIDE.parent)
    return L.spec("B15"), L.load_script("B15")


@pytest.fixture(scope="module")
def game():
    return L.join(replay("b15"), [replay("b15b")])


def test_game_and_all_variations(pilot, game):
    data, lines = pilot
    archived = json.loads((B.SCRIPTS / "ep/B15.json").read_text())
    assert data["fen"] == game["start"] and data["more"][0]["fen"] == game["parts"][1][1]["start"]
    assert len(game["rows"]) == 119 and game["rows"][55]["bridge"]
    assert [r["ply"] for r in game["rows"] if r["check"] and not legal(r["after"])] == [55, 119]
    for row in game["rows"]:
        texts = [t for k, _, t in lines if k == row["ply"]]
        assert texts
        if row["move"]:
            assert L.notation(row["before"], row["move"]) in " ".join(texts)
    assert set(archived["branches"]) == set(data["branches"]) and len(data["branches"]) == 10
    for k, b in data["branches"].items():
        assert b["line"] == archived["branches"][k]["line"] and len(b["line"]) == 2
        row = game["rows"][int(k) - 1]
        assert row["move"] != b["line"][0]
        fen = row["before"]
        for move, txt in zip(b["line"], b["text"], strict=True):
            assert L.notation(fen, move) in txt
            fen = step(fen, move)


def test_board_reasons(game):
    rows = game["rows"]
    notes = B.enrich(dict.fromkeys(range(1, 120), ""), game)
    assert "g9g8" not in legal(step(rows[26]["after"], "g3g8"))
    assert "quân chắn thứ hai" in notes[31] and "chỉ có" in notes[31]
    assert "chỉ còn" in notes[43] and not notes[56]
    assert "ngòi Mã đỏ" in notes[61] and "ngòi Xe đen" in notes[66]
    fen = rows[57]["before"]
    after = step(fen, "g3h3")
    assert ff.gives_check(V, after, [up("g8g0")]) and not legal(step(after, "g8g0"))
    assert "chiếu bí" in B.variation(fen, ["g3h3", "g8g0"])


def test_count_all_lines_and_no_retag(pilot, monkeypatch):
    data, lines = pilot
    report = B.audit(data, lines, L.spoken)
    assert not report["issues"] and report["percent"] == B.TARGET
    assert (report["words"], report["branch_words"], len(report["climax_plies"])) == (3950, 407, 31)
    assert L.check_opening("B15") < 30
    monkeypatch.setattr(ldt, "retone", lambda *args: pytest.fail("Không tự đổi nhãn"))
    ldt.balance("B15")
    bad = [(k, "A" if tone == "C" else tone, text) for k, tone, text in lines]
    monkeypatch.setattr(L, "load_script", lambda code: bad)
    with pytest.raises(ValueError, match="không tự đổi"):
        ldt.balance("B15")


def test_mechanical_checks(pilot):
    data, lines = pilot
    bad = lines + [(1, "C", "Trời đen như mực bóng đêm phủ kín đất trời."),
                   (2, "B", "Trời đen như mực bóng đêm phủ kín đất trời.")]
    bad += [(k, "A", "máy") for k in range(1, 50)]
    errors = " ".join(B.audit(data, bad, L.spoken)["issues"])
    for needle in ("ngoài cửa sổ", "quân cờ", "Lặp nguyên", "Nhắc máy", "câu hỏi"):
        assert needle in errors


def sheet_for_test(data, lines):
    sheet = B.form(data, lines)
    sheet["reviewer"] = "pytest"
    for i, (key, row) in enumerate(sheet["criteria"].items(), 1):
        row.update(score=9, ply=i, evidence="kiểm thử " + key)
    return sheet


def test_review_cannot_round_up_or_hide_low_score(pilot):
    data, lines = pilot
    sheet = sheet_for_test(data, lines)
    assert B.review(data, lines, sheet)["passed"]
    sheet["criteria"]["tu_nhien"]["score"] = 8.99
    assert not B.review(data, lines, sheet)["passed"]
    sheet["criteria"]["tu_nhien"]["score"] = 7.99
    sheet["criteria"]["kiem_hiep"]["score"] = sheet["criteria"]["de_hieu"]["score"] = 10
    result = B.review(data, lines, sheet)
    assert result["mean"] > 9 and result["below8"] == ["tu_nhien"] and not result["passed"]
    sheet["criteria"]["kiem_hiep"]["evidence"] = ""
    with pytest.raises(ValueError, match="dẫn chứng"):
        B.review(data, lines, sheet)
    with pytest.raises(ValueError, match="chấm lại"):
        B.review(data, lines[:-1], sheet)
    data["branches"]["58"]["back"] += "!"
    with pytest.raises(ValueError, match="chấm lại"):
        B.review(data, lines, sheet)


def test_timeline_and_approved_text_match(pilot, monkeypatch, tmp_path):
    data, lines = pilot
    monkeypatch.setattr(m100, "OUT", tmp_path)
    for ext in ("txt", "json"):
        name = "B15." + ext
        (tmp_path / name).write_bytes((L.EP / name).read_bytes())
    monkeypatch.setattr(L, "EP", tmp_path)
    with pytest.raises(ValueError, match="Chưa chấm"):
        m100.check_resume("B15")
    sheet = sheet_for_test(data, lines)
    (tmp_path / "B15.review.json").write_text(json.dumps(sheet))
    plan = tmp_path / "plans"
    plan.mkdir()
    monkeypatch.setattr(m100, "OUT", plan)
    saved = dict(commentary=B.PROFILE, commentary_sha256=sheet["sha256"])
    for suffix in (".json", ".timeline.json"):
        (plan / ("B15" + suffix)).write_text(json.dumps(saved))
    m100.check_resume("B15")
    (plan / "B15.timeline.json").write_text("{}")
    with pytest.raises(ValueError, match="không khớp"):
        m100.check_resume("B15")


def test_legacy_and_new_scripts(tmp_path):
    path = tmp_path / "EX.json"
    path.write_text('{"code":"EX"}')
    text = tmp_path / "EX.txt"
    text.write_text("lời đã giao")
    B.enable_unwritten(tmp_path, "EX")
    assert path.read_text() == '{"code":"EX"}'
    text.unlink()
    B.enable_unwritten(tmp_path, "EX")
    data = json.loads(path.read_text())
    assert B.active(data)
    assert B.annotated_brief({}, "cũ") == "cũ"
    assert "20% phim chưởng" in B.annotated_brief(data, "mới")
    with pytest.raises(ValueError):
        B.active({"commentary": "?"})


def test_duration_and_technical_floor():
    def plan(lengths):
        return dict(scenes=[dict(text="x", tone=t, from_frame=0, to_frame=n)
                            for t, n in zip("ABC", lengths, strict=True)])

    new, old = plan([50, 30, 20]), plan([60, 30, 10])
    assert mix.check_duration(old)["C"] == .1
    assert mix.check_duration(dict(new, commentary=B.PROFILE))["C"] == .2
    for bad in (new, dict(old, commentary=B.PROFILE)):
        with pytest.raises(ValueError):
            mix.check_duration(bad)
    assert B.video_floor([("sync", 12, 15), ("board", 15.99, 20)], {"art": 7.99}) == ["board", "art"]
    assert not B.video_floor([("sync", 12, 15), ("board", 16, 20)], {"art": 8})


def test_delivery_requires_same_qa_and_master(pilot, tmp_path, monkeypatch):
    data, lines = pilot
    monkeypatch.setattr(m100, "OUT", tmp_path)
    src, master = tmp_path / "B15.mp4", tmp_path / "B15_master.mp4"
    src.write_bytes(b"fixture src")
    master.write_bytes(b"fixture master")
    gate = dict(complete=True, sha256=m100.digest(master))
    qa = dict(sha256=m100.digest(src), commentary_sha256=B.fingerprint(data, lines),
              min_audio_correlation=.99, max_pcm_lag_ms=1)
    m100.check_delivery("B15", data, gate, qa)
    for change in (dict(commentary_sha256=""), dict(max_pcm_lag_ms=2), dict(min_audio_correlation=.98)):
        with pytest.raises(ValueError):
            m100.check_delivery("B15", data, gate, dict(qa, **change))
    master.write_bytes(b"changed")
    with pytest.raises(ValueError):
        m100.check_delivery("B15", data, gate, qa)


def test_build_with_replayed_pgn(pilot, game, tmp_path, monkeypatch):
    """Chỉ kiểm tích hợp kịch bản và cảnh. Dùng dữ liệu thử thay cho UCI ngoài Git."""
    data, lines = pilot
    for ext in ("txt", "json"):
        name = "B15." + ext
        (tmp_path / name).write_bytes((L.EP / name).read_bytes())
    monkeypatch.setattr(L, "EP", tmp_path)
    monkeypatch.setattr(L, "game", lambda data: game)
    facts = {r["ply"]: L.notation(r["before"], r["move"]) if r["move"] else "" for r in game["rows"]}
    facts[0] = "AI đấu AI"
    monkeypatch.setattr(L, "facts", lambda data, g: facts)
    side = {}
    for k, b in data["branches"].items():
        fen = game["rows"][int(k) - 1]["before"]
        a, c = b["line"]
        side[int(k)] = L.notation(fen, a) + " " + L.notation(step(fen, a), c)

    def proof_fixture(data, g, k, line):
        assert line == data["branches"][str(k)]["line"]
        return {"cache_key": "pytest"}, line, {m: ("cp", 0) for m in [g["rows"][k - 1]["move"], line[0]]}

    monkeypatch.setattr(L, "branch_facts", lambda data, g: side)
    monkeypatch.setattr(L, "proof", proof_fixture)
    with pytest.raises(ValueError, match="Chưa chấm"):
        L.build("B15")
    sheet = sheet_for_test(data, lines)
    (tmp_path / "B15.review.json").write_text(json.dumps(sheet))
    plan = L.build("B15")
    assert plan["commentary_sha256"] == sheet["sha256"] and B.active(plan)
    assert sum(s["kind"] == "variation" for s in plan["scenes"]) == 20
    assert sum(s["kind"] == "return" for s in plan["scenes"]) == 10
    assert sum(s["kind"] == "pause" for s in plan["scenes"]) == 4
    assert sum(s["kind"] == "main" and bool(s["move"]) for s in plan["scenes"]) == 118
    first = facts[1]
    (tmp_path / "B15.txt").write_text((tmp_path / "B15.txt").read_text().replace(first, "Mã đỏ", 1))
    with pytest.raises(ValueError, match="Thiếu nước thực chiến"):
        L.check("B15")
