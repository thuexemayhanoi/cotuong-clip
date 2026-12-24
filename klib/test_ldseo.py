"""Gói SEO và bảng chấm QA cho TH21–TH38; loạt LD và TH01–TH20 không đổi. Không cần mạng hay video thật."""

import json
import re

import pytest
from PIL import Image

from klib import history, ldqa, ldseo, ldseries as S, seopack
from klib.namegate import hits, strings

ROOT = ldseo.ROOT
HV = json.loads((ROOT / "klib/scripts/ldt/seo_hv.json").read_text())


def record(code):
    return json.loads((ROOT / f"klib/records/{code}.json").read_text())


def sample(code):
    r = record(code)
    n = len(r["moves"])
    scenes = [dict(kind="main", ply=k, label=x, from_frame=k * 900, to_frame=k * 900 + 900, text="", move="", capture=None, check=False)
              for k, x in enumerate(("Mở ván", "Đổi xe", "Pháo chuyển cánh", "Tàn cuộc", "Hết kỳ phổ"))]
    plan = dict(players=[r["red"]["name"], r["black"]["name"]], result=r["result"], brand=S.TH.brand, history=r)
    return r, plan, dict(scenes=scenes, style="M"), dict(seconds=1200.0, plies_checked=n, min_audio_correlation=.999), \
        dict(status="PASS", sha256="x")


def editorial(code):
    return HV.get(code) or dict(HV["TH21"], angle="Góc nhìn riêng của ván.", ask="Quý vị chọn nước nào?")


@pytest.mark.parametrize("code", S.TH.codes)
def test_th_metadata_tells_one_source_and_nothing_foreign(code):
    r, plan, tl, qa, gate = sample(code)
    n = S.series(code).number(code)
    m = ldseo.metadata_hv(n, code, plan, tl, qa, gate, editorial(code), r)
    sn = m["youtube"]["snippet"]
    text = sn["description"]
    assert "Kỳ phổ theo một nguồn (wxf.ca)" in text and not re.search(r"ít nhất 2 nguồn|2 trang|đối chiếu từng nước", text)
    assert not ldseo.FOREIGN.search(json.dumps([m["youtube"], m["seo"], m["post_publish"]], ensure_ascii=False))
    assert m["series"] == "Tam Hùng Kỳ Đài" and "#TamHùngKỳĐài" in text and "đăng ký kênh" in text
    assert m["stt"] == n == int(code[2:]) - 20 and len(m["seo"]["chapters"]) >= 3 and "Mục lục:" in text
    assert all(c["text"] in text for c in r["context"]) and "http" not in text
    assert len(sn["title"]) <= 100 and len(text) <= 5000 and seopack.tag_chars(sn["tags"]) <= 500
    assert sn["tags"][0] == m["seo"]["primary_keyword"] and "Shorts" not in json.dumps(m, ensure_ascii=False)
    assert not [t for _, t in strings(m) if hits(t)] and "<" not in text


def test_old_series_metadata_is_untouched():
    """TH01–TH20 không ván nào một nguồn và không truyền tham số mới, nên mô tả giữ nguyên cách ghi cũ."""
    for code in (c for c in seopack.ORDER if c.startswith("TH")):
        r = record(code)
        assert not history.single(r)
        m = seopack.metadata(1, code, *sample(code)[1:], editorial("TH21"), r)
        text = m["youtube"]["snippet"]["description"]
        assert "ít nhất 2 nguồn khác nhau" in text and "Bối cảnh" not in text and "3D" not in text
        assert m["seo"]["keyword_research"]["source"] == "YouTube Autocomplete (vi, VN)"
    assert ldseo.ORDER == [f"LD{i:02}" for i in range(1, 11)] and "short" in ldseo.editorial()["LD01"]


@pytest.mark.parametrize("title", ["21. Hồ Vinh Hoa", "TH21 Hồ Vinh Hoa", "Tập 3: Hồ Vinh Hoa", "1980: Hồ Vinh Hoa", "#5 Hồ Vinh Hoa"])
def test_title_must_not_start_with_number_or_code(title):
    with pytest.raises(ValueError, match="Tiêu đề"):
        ldseo.check_title(title)


def test_hv_editorial_file():
    """Chạy lại mỗi khi biên kịch điền thêm tập."""
    openpyxl = pytest.importorskip("openpyxl")
    sheet = openpyxl.load_workbook(ROOT / "MATRIX_100.xlsx", read_only=True)["Tu_khoa"]
    main = {r[0] for r in sheet.iter_rows(values_only=True) if r[9] == "Chính"}
    assert "TH21" in HV and set(HV) <= set(S.TH.codes)
    for code, e in HV.items():
        assert {"title", "hook", "keyword", "extra_tags", "angle", "ask"} <= set(e), code
        ldseo.check_title(e["title"])
        assert len(e["title"]) <= 100 and e["keyword"] in main, code
        assert not ldseo.FOREIGN.search(json.dumps(e, ensure_ascii=False)) and not [t for _, t in strings(e) if hits(t)], code
    assert len({e["title"] for e in HV.values()}) == len({e["hook"] for e in HV.values()}) == len(HV)


def test_pack_writes_exactly_three_files(monkeypatch, tmp_path):
    r, plan, tl, qa, gate = sample("TH21")
    monkeypatch.setattr(ldseo, "OUT", tmp_path)
    monkeypatch.setattr(ldseo, "digest", lambda p: "x")
    monkeypatch.setattr(ldseo, "cues", lambda t, s: [[13.0, 16.0, "Mời quý vị vào ván."]])
    monkeypatch.setattr(ldseo, "thumbnail", lambda p, t, hook, path, ply=None: Image.new("RGB", (64, 36)).save(path) or 9)
    monkeypatch.setattr(ldseo, "ocr", lambda p: "")
    for ext, x in ((".json", plan), (".timeline.json", tl), (".qa.json", qa), (".namegate.json", gate)):
        (tmp_path / f"TH21{ext}").write_text(json.dumps(x))
    ldseo.pack("TH21")
    folder = tmp_path / "goi_hv/01_TH21"
    assert sorted(p.name for p in folder.iterdir()) == ["01_TH21.jpg", "01_TH21.json", "01_TH21.srt"]
    m = json.loads((folder / "01_TH21.json").read_text())
    assert m["youtube"]["snippet"]["title"] == HV["TH21"]["title"] and m["qa"]["package_name_gate"] == "PASS"
    (folder / "ghi_chu.txt").write_text("x")
    with pytest.raises(ValueError, match="đúng 3 tệp"):
        ldseo.pack("TH21")
    with pytest.raises(ValueError, match="không làm Shorts"):
        ldseo.short("TH21")


# ---------- ldqa ----------

def test_vision_criteria_drop_shorts_only_for_th():
    assert ldqa.criteria("LD01") == ldqa.VISION
    th = [k for k, _ in ldqa.criteria("TH21")]
    assert "shorts" not in th and len(th) == len(ldqa.VISION) - 1
    assert ldqa.schema() == ldqa.schema(ldqa.VISION) and ldqa.schema(ldqa.criteria("TH21"))["required"] == th


def test_pace_evidence_names_the_range_used():
    assert ldqa.pace_text({}) == "khai cuộc 5–8 s, trung cuộc 10–20 s, then chốt 20–40 s"
    compact = dict(mode="compact", limits=dict(opening=[5, 8], middle=[5, 12], key=[10, 24]))
    assert ldqa.pace_text(compact) == "nhịp gọn: khai cuộc 5–8 s, trung cuộc 5–12 s, then chốt 10–24 s"


@pytest.mark.parametrize("mode,within", [("compact", 2), ("standard", 0)])
def test_pace_report_scores_with_the_mode_of_the_episode(monkeypatch, tmp_path, mode, within):
    from klib import ldt, longform as L
    monkeypatch.setattr(ldt, "OUT", tmp_path)
    monkeypatch.setattr(L, "spec", lambda code: dict(pace=dict(mode=mode, classes={"1": "middle", "2": "key"})))
    scenes = [dict(ply=1, kind="main", from_frame=0, to_frame=210), dict(ply=2, kind="main", from_frame=210, to_frame=690)]
    (tmp_path / "TH23.timeline.json").write_text(json.dumps(dict(frames=690, scenes=scenes)))
    rep = ldt.pace_report("TH23")
    assert rep["within"] == within and rep["mode"] == mode and rep["limits"]["key"] == list(L.pace_range({"pace": {"mode": mode}})["key"])


@pytest.mark.parametrize("code,shots", [("TH21", 4), ("LD01", 5)])
def test_vision_sends_shorts_only_for_ld(monkeypatch, tmp_path, code, shots):
    from types import SimpleNamespace
    from v6 import claude_api as C
    asked = {}

    def ask_json(task, system, content, schema, **kw):
        asked.update(content=content, schema=schema)
        return {k: dict(diem=8, loi="", sua="") for k in schema["required"]}, SimpleNamespace(cost_usd=0)

    monkeypatch.setattr(C, "ask_json", ask_json)
    monkeypatch.setattr(C, "image_block", lambda p: {"type": "image"})
    monkeypatch.setattr(ldqa, "OUT", tmp_path)
    monkeypatch.setattr(ldqa, "CACHE", tmp_path)
    monkeypatch.setattr(ldqa, "ROOT", tmp_path)
    monkeypatch.setattr(ldqa, "frame", lambda video, t, size, dest: dest)
    (tmp_path / "shorts").mkdir()
    (tmp_path / "shorts" / f"{code}S_master.mp4").write_text("x")
    sc = [dict(kind=k, ply=p, move="a", capture="p", from_frame=0, to_frame=60) for k, p in
          (("main", 9), ("pause", 10), ("variation", 11), ("main", 12))]
    data, *_ = ldqa.vision(code, dict(scenes=sc), [{"kind": "main"}])
    assert sum(x["type"] == "image" for x in asked["content"]) == shots
    assert ("shorts" in data) == (code == "LD01") == ("Shorts" in asked["content"][-1]["text"])


def test_cover_hv_writes_the_whole_title_and_keeps_names_on_one_line():
    for code, ed in HV.items():
        big, small = ldseo.split_title(ed["title"], ed.get("cover_head"))
        flat = lambda s: "".join(c for c in s if c.isalnum())
        assert flat(big + small) == flat(ed["title"]), code
        for text, size, width in ((big.upper(), 104, 1200), (small, 46, 950)):
            _, lines = ldseo.rows_of(text, size, width, 2)
            assert " ".join(lines).replace("\u00a0", " ") == text
            for who in ("hồ vinh hoa", "vương gia lương"):
                assert text.lower().count(who) == sum(l.replace("\u00a0", " ").lower().count(who) for l in lines), code


def test_cover_hv_uses_the_intro_battle_frame(tmp_path):
    ldseo.thumbnail_hv(HV["TH21"]["title"], tmp_path / "a.jpg")
    im = Image.open(tmp_path / "a.jpg").convert("RGB")
    assert im.size == (1280, 720) and (tmp_path / "a.jpg").stat().st_size < 2_000_000
    red, _, blue = im.getpixel((1050, 200)); assert red > blue + 40      # tướng Đỏ bên phải
