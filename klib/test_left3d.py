"""Góc quay cột trái: mặc định thấy trọn bàn, đổi lại được, và đúng với mọi nước thật của LD01–LD03."""
import json
import shutil
import subprocess

import pyffish as ff
import pytest

from engine import START, board, step
from klib import ldt

ROOT = ldt.ROOT


def scene(ply, before, after, move, a, b, **k):
    return dict(kind="main", ply=ply, move=move, before=before, after=after, from_frame=a, to_frame=b,
                hit_frame=a + 16 if move else None, **k)


def timeline(code):
    """Ván thật với đúng độ dài từng đoạn 3D đã giao (evidence), không cần tiếng hay MP4."""
    record = json.loads((ROOT / f"klib/records/{code}.json").read_text())
    clips = json.loads((ROOT / f"klib/evidence/LDT/{code}.left3d.json").read_text())
    length = {x["ply"]: x["to"] - x["from"] for x in clips}
    fen, at = START, length.get(0, 170)
    scenes = [scene(0, fen, fen, None, 0, at, capture=None, check=False)]
    for ply, move in enumerate(record["moves"], 1):
        after, end = step(fen, move), at + length.get(ply, ldt.SEG3D)
        scenes.append(scene(ply, fen, after, move, at, end, capture=board(fen).get(move[2:]),
                            check=ff.gives_check("xiangqi", after, [])))
        fen, at = after, end
    return dict(scenes=scenes, players=[record["red"]["name"], record["black"]["name"]])


def test_default_shows_whole_board(monkeypatch):
    monkeypatch.delenv("XQ_LEFT3D", raising=False)
    tl = timeline("LD01")
    for kind, s in (("intro", tl["scenes"][0]), ("main", tl["scenes"][1])):
        ep, suffix = ldt.left_episode("LD01", kind, s["from_frame"], s["to_frame"], timeline=tl)
        assert ep["boardView"] is True and ep["theme"] == "hanso_san" and suffix == "_ban3"
        assert "focusMove" not in ep and (ep["width"], ep["height"]) == (504, 526)


def test_jade_board_selectable(monkeypatch):
    tl = timeline("LD01")
    monkeypatch.setenv("XQ_LEFT3D", "ngoc")
    s = tl["scenes"][1]
    ep, suffix = ldt.left_episode("LD01", "main", s["from_frame"], s["to_frame"], timeline=tl)
    assert ep["boardView"] is True and ep["theme"] == "hanso_ngoc" and suffix == "_ngoc1"


def test_board_themes_are_not_checkered():
    """Bàn cờ tướng không tô ô xen kẽ (chủ kênh yêu cầu 23/12/2026, LDT-CP20)."""
    js = (ROOT / "v6/web/battle/js/battlefield.js").read_text()
    for theme, _ in ldt.BOARD3D.values():
        assert f"BATTLEFIELDS.{theme} = {{" in js
    assert "checker: null" in js.split("BATTLEFIELDS.hanso_san = {")[1].split("};")[0]
    assert "checker" not in js.split("BATTLEFIELDS.hanso_ngoc = {")[1].split("};")[0]


def test_only_the_moving_piece_has_a_name_tag():
    """Chữ Hán trên quân 3D là vòng tròn nhỏ; trên đầu chỉ quân đang đi có nhãn tiếng Việt (LDT-CP20)."""
    js = (ROOT / "v6/web/battle/js/boardView.js").read_text()
    assert "bangChu" not in js and "chuQuan(u.side, u.type)" in js
    label = js.split("  label(source, camera, t) {")[1]
    assert "this.units[e.id]" in label and "e.victim" not in label


def test_both_boards_use_the_same_glyphs():
    """Chữ trên quân 3D trùng chữ trên quân bàn 2D ở giữa."""
    import re
    js = (ROOT / "v6/web/battle/js/boardUnits.js").read_text()
    row = next(x for x in js.splitlines() if x.startswith("const CHU = "))
    red, black = (dict(re.findall(r"(\w): '(.)'", part)) for part in row.split("}, b: {"))
    flat = re.search(r"s='(.{14})'\['RNCABPKrncabpk'", (ROOT / "jade.py").read_text())[1]
    assert [red[k] for k in "rncabpk"] == list(flat[:7]) and [black[k] for k in "rncabpk"] == list(flat[7:])


def test_close_view_still_available(monkeypatch):
    tl = timeline("LD01")
    monkeypatch.setenv("XQ_LEFT3D", "can")
    s = tl["scenes"][1]
    ep, suffix = ldt.left_episode("LD01", "main", s["from_frame"], s["to_frame"], timeline=tl)
    assert ep["focusMove"] is True and ep["exposure"] == 1.1 and ep["theme"] == "hanso" and suffix == "_focus2"
    s = tl["scenes"][0]
    ep, suffix = ldt.left_episode("LD01", "intro", s["from_frame"], s["to_frame"], timeline=tl)
    assert suffix == "" and "boardView" not in ep and "focusMove" not in ep
    monkeypatch.setenv("XQ_LEFT3D", "sai")
    with pytest.raises(ValueError):
        ldt.left_episode("LD01", "main", s["from_frame"], s["to_frame"], timeline=tl)


@pytest.mark.parametrize("code", ["LD01", "LD02", "LD03"])
def test_every_real_move_stays_in_frame(code, tmp_path, monkeypatch):
    monkeypatch.delenv("XQ_LEFT3D", raising=False)
    if not shutil.which("node") or not (ROOT / "v6/web/node_modules/three").exists():
        pytest.skip("Cần npm ci --prefix v6/web")
    tl, files = timeline(code), []
    for s in tl["scenes"]:
        ep, _ = ldt.left_episode(code, "main" if s["move"] else "intro", s["from_frame"], s["to_frame"], timeline=tl)
        files.append(tmp_path / f"{s['ply']:03}.ep.json")
        files[-1].write_text(json.dumps(ep))
    out = subprocess.run(["node", "v6/web/check-board.mjs", *map(str, files)], cwd=ROOT, text=True, capture_output=True)
    assert out.returncode == 0, out.stderr[-1500:]
    got = json.loads(out.stdout)
    assert got["moves"] == len(tl["scenes"]) - 1 and got["captures"] == sum(bool(s["capture"]) for s in tl["scenes"])
