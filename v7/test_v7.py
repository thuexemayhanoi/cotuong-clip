import json

import numpy as np
import pytest

from klib.studio import HIT

from . import plan
from .audio import hoofbeat
from .compose import analysis
from .qa import BLOCK, verify_scene


@pytest.fixture
def reel(tmp_path, monkeypatch):
    monkeypatch.setattr(plan, "OUT", tmp_path)
    plan.prepare("reel")
    return json.loads((tmp_path / "reel/plan.json").read_text())


def test_all_captures(reel):
    events = reel["events"]
    assert {e["type"] for e in events} == set("kabnrcp")
    assert all(e["victim"] and e["hit_frame"] - e["from_frame"] == HIT for e in events)
    assert events[5]["screen"] == "e3"
    assert events[3]["path"] == ["c2", "d2", "e3"]


def test_main(tmp_path, monkeypatch):
    monkeypatch.setattr(plan, "OUT", tmp_path)
    plan.prepare("ld01")
    doc = json.loads((tmp_path / "ld01/plan.json").read_text())
    assert [s["move"] for s in doc["scenes"]] == plan.game("LD01")[0]["moves"]
    assert doc["events"][-1]["mate"]
    assert 180 * 30 <= doc["frames"] <= 300 * 30
    assert sum(bool(e["victim"]) for e in doc["events"]) == 8


def test_archived_score():
    assert analysis("TH06")[57] == ("cp", -678, None)
    assert analysis("TH01")[91] == ("cp", -171, None)


def test_deterministic_audio():
    a, b, c = [hoofbeat(11, name) for name in ("walk", "run", "gallop")]
    assert np.array_equal(a, hoofbeat(11, "walk"))
    assert not np.array_equal(b, c)
    assert not np.array_equal(a, hoofbeat(12, "walk"))


def test_qa_rejects_desync(reel):
    s, e = reel["scenes"][0], reel["events"][0]
    rows = [
        {"age": i - HIT, "i": i, "replay": False, "heads": [[200, 300]]}
        for i in range(e["frames"])
    ]
    cues = {(HIT * BLOCK, "impact")}
    verify_scene(s, e, rows, cues)
    with pytest.raises(ValueError, match="Lệch cue"):
        verify_scene(s, e, rows, {(HIT * BLOCK + 1, "impact")})
    rows[HIT]["age"] = -1
    with pytest.raises(ValueError, match="Sai chạm"):
        verify_scene(s, e, rows, cues)


def test_ldt_preserves_hit_and_screen(tmp_path, monkeypatch):
    from .layer import extract

    monkeypatch.setattr(plan, "OUT", tmp_path)
    plan.prepare("ld01")
    doc = json.loads((tmp_path / "ld01/plan.json").read_text())
    doc["players"] = ["Đỏ", "Đen"]
    s = doc["scenes"][13]
    a = s["from_frame"]
    (shot,) = extract(doc, "LD01", [("main", 14, a, a + 150)])
    assert shot["screen"] == "g3"
    assert shot["hit_frame"] == s["hit_frame"] == a + HIT
    assert shot["frames"] == 150
    s["hit_frame"] += 1
    with pytest.raises(ValueError, match="Sai mốc"):
        extract(doc, "LD01", [("main", 14, a, a + 150)])


def test_missing_registry_is_not_created(tmp_path, monkeypatch):
    from .compose import guard, seal

    missing = tmp_path / "private.sqlite3"
    monkeypatch.setattr(guard, "REGISTRY", missing)
    with pytest.raises(FileNotFoundError):
        seal("reel")
    assert not missing.exists()


def test_channel_check():
    from .foley import earth, field_echo, trumpet
    from .qa import stereo

    x = earth(7, True)
    y = trumpet(9)[: len(x)]
    assert np.isfinite(y).all()
    assert np.array_equal(x, earth(7, True))
    assert not np.array_equal(y, trumpet(11)[: len(x)])
    for bad in (x, -x, 0 * x):
        with pytest.raises(ValueError):
            stereo(np.column_stack([x, bad]))
    original = np.column_stack([x + 0.15 * y, x - 0.15 * y])
    echoed = original.copy()
    field_echo(echoed, 8)
    assert np.max(np.abs(echoed[:1600] - original[:1600])) < 1e-12
    assert not np.allclose(echoed, original)
    assert stereo(echoed)["side_mid_db"] < 0


def test_guard_on_replay(reel):
    s, e = reel["scenes"][0], reel["events"][0]
    rows = [
        {
            "i": i,
            "age": i - HIT,
            "replay": False,
            "detailed": True,
            "heads": [[90, 330], [380, 345]],
            "contactError": 0.001,
        }
        for i in range(e["frames"])
    ]
    cues = {(HIT * BLOCK, "impact")}
    for row in rows[47:131]:
        row.update(replay=True, age=(row["i"] - 87) * 0.4)
    with pytest.raises(ValueError, match="Lệch âm phát lại"):
        verify_scene(s, e, rows, cues)
    cues.add((87 * BLOCK, "replay_du_am"))
    assert verify_scene(s, e, rows, cues)["anchor_error"] == 0.001
    rows[68]["heads"][1] = [118, 329]
    with pytest.raises(ValueError, match="Che đầu"):
        verify_scene(s, e, rows, cues)


def test_crop_keeps_weapon_and_feet():
    from .layer import crop_bounds

    rows = [{"heads": [[150, 350], [420, 400]], "feet": [[150, 690], [420, 700]],
             "ball": None, "silhouette": [[240, 80], [430, 831]]}]
    top, bottom = crop_bounds(rows, 498)
    assert top <= 80 and bottom >= 831
    rows[0]["silhouette"] = [[230, -1]]
    with pytest.raises(ValueError, match="Mất neo"):
        crop_bounds(rows, 498)
