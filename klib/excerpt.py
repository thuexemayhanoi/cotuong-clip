"""Lời bình riêng cho ván thử. Không gắn cứng vào bộ dựng."""

from . import OUT, save
from .audit import audit, require, search_proof
import json
from engine import board, step, legal, ff, up, V

PREFIX = "b2e2 b9c7 b0c2 a9b9 a0b0 c6c5 h0g2 b7b3 c2a1 b3b2 g3g4 b9b7 h2h9 b2g2 b0b7 h7b7 i0h0 i9i7 h9h6 i7f7 h0h5 c9e7 e2e6 c7e6 h6e6 f9e8 e6i6"
# Sau lượt, nhãn, quân cần khoanh, lời bình. Nhánh độc lập neo sau 22.
CUES = [
    (12, "Mượn ngòi", "g6", "Một con tốt đứng yên, làm sao giúp đối thủ ăn liền hai quân?"),
    (
        12,
        "Đổi mã",
        "h2 b2",
        "Trên kỳ đài Vân Các, Xích Long cầm đỏ, Huyền Cơ cầm đen. Ta vào ván từ hiệp thứ bảy.",
    ),
    (13, "Pháo đoạt mã", "h7", "Xích Long mượn ngay pháo đen làm ngòi, nhảy lên tận đáy, bắt mã."),
    (
        14,
        "Ăn miếng trả miếng",
        "e2",
        "Huyền Cơ cũng mượn pháo của đối thủ, đánh ngang lấy lại một mã.",
    ),
    (
        14,
        "Thông đường xe",
        "b0 b7",
        "Nhưng pháo đen vừa rời đi, hai chiếc xe đã nhìn thẳng vào nhau.",
    ),
    (
        15,
        "Đổi xe",
        "c7 h7",
        "Xích Long ra tay trước. Chư vị có thấy quân nào của Đen sẽ bắt lại xe không?",
    ),
    (
        16,
        "Ngòi ở đâu?",
        "c7",
        "Chính là khẩu pháo bên kia bàn cờ. Nó nhảy qua đầu mã nhà để thu hồi vốn.",
    ),
    (
        17,
        "Xe sau pháo",
        "h9",
        "Xích Long đưa xe sang, giữ cho khẩu pháo đang ở sâu trong đất địch.",
    ),
    (18, "Xe rời đáy", "i7", "Huyền Cơ đưa chiếc xe còn lại lên ngang hàng với mã."),
    (19, "Lùi để đánh", "g6", "Pháo đỏ lùi ba bước. Xin nhớ con tốt đen ngay sát bên nó."),
    (
        20,
        "Khép cánh",
        "f7",
        "Xe đen bình vào trong, đứng bên phải mã theo hướng chúng ta đang nhìn.",
    ),
    (21, "Xe qua sông", "h6", "Xe đỏ vượt sông, áp sát phía sau pháo."),
    (
        22,
        "Tượng vào giữa",
        "e7 e6",
        "Huyền Cơ lên tượng. Bây giờ, nếu pháo đỏ ăn tốt giữa, chính con tượng này sẽ làm ngòi chiếu tướng.",
    ),
    (
        22,
        "Chọn pháo nào?",
        "e2 h6 e6",
        "Cả hai khẩu pháo đều ăn được. Chư vị chọn pháo bên cánh, hay pháo giữa?",
    ),
    (
        "A1",
        "Thử pháo cánh",
        "g6 e7",
        "Thử một biến khác. Pháo bên cánh mượn tốt đen, ăn vào giữa và chiếu.",
    ),
    (
        "A2",
        "Mã bắt lại",
        "e3",
        "Mã đen có thể ăn lại. Khi ấy, khẩu pháo còn lại của Đỏ vẫn ở dưới sông.",
    ),
    (
        22,
        "Trở về thế gốc",
        "e2 h6",
        "Trở lại ván đấu. Khi so ba phương án, máy đánh giá cao hơn cách dùng pháo giữa trước.",
    ),
    (
        23,
        "Lần chiếu thứ nhất",
        "e3 e7",
        "Xích Long chọn đúng đường này. Nhảy qua tốt nhà để ăn, rồi mượn tượng địch để chiếu.",
    ),
    (24, "Mã giải vây", "e6 g6", "Mã đen lao vào bắt pháo. Con tốt bên cánh vẫn chưa nhúc nhích."),
    (
        25,
        "Lần chiếu thứ hai",
        "g6 e7",
        "Đến lượt pháo thứ hai nhảy qua chính con tốt ấy, bắt mã, lại chiếu tướng!",
    ),
    (
        25,
        "Vì sao phải ăn?",
        "e6",
        "Bắt lại mã quan trọng đến mức nào? Hãy thử so với hai nước khác.",
    ),
    (
        25,
        "Bắt lại ngay",
        "e6",
        "Trong lần phân tích này, hai cách khác đều khiến Đỏ kém hẳn. Bắt lại ngay giúp Đỏ giữ thế nhỉnh hơn.",
    ),
    (
        26,
        "Hai quân chắn",
        "e7 e8",
        "Huyền Cơ lên sĩ. Giữa pháo và tướng có cả sĩ lẫn tượng, nên hết chiếu.",
    ),
    (
        27,
        "Đảo hướng",
        "g6 i6",
        "Bất ngờ thay, pháo đỏ quay ngược lại, vẫn mượn con tốt cũ làm ngòi, ăn luôn tốt biên!",
    ),
    (
        27,
        "Một ngòi, hai lần",
        "g6 e6 i6",
        "Thế là một con tốt đứng yên đã giúp đối thủ lấy mã bên trái, rồi lấy tốt bên phải.",
    ),
    (
        27,
        "Mượn ngòi",
        "g6",
        "Gặp pháo bên sông, hãy nhìn cả hai phía của ngòi pháo. Đòn thứ hai có khi nằm ngay sau lưng mình.",
    ),
]


def cue(before, m, ply, label, marks, text, kind):
    after = step(before, m) if m else before
    return dict(
        before=before,
        after=after,
        move=m,
        ply=ply,
        label=label,
        marks=marks.split(),
        text=text,
        kind=kind,
        check=bool(m and ff.gives_check(V, before, [up(m)])),
        capture=board(before).get(m[2:]) if m else None,
    )


def excerpt(g, folder):
    rows = g["rows"]
    moves = [r["move"] for r in rows]
    require(moves[:27] == PREFIX.split(), "Lời bình không khớp ván")
    proof = {}
    for i in [13, 15, 23, 24, 25, 26]:
        for suffix in ("", "_other"):
            s = json.loads((folder / f"{i:03}{suffix}.json").read_text())
            search_proof(s, g["start"], moves[: i - 1], rows[i - 1]["before"], folder)
            require(s["nodes"] > rows[i - 1]["search"]["nodes"], "Chưa tăng ngân sách")
            if suffix:
                require(
                    set(s["spec"]["restrict"])
                    == set(legal(rows[i - 1]["before"])) - {moves[i - 1]},
                    "Loại nước thực chiến",
                )
            else:
                proof[i] = s["pv"]
    require(
        proof[23][1]["line"][:2] == ["h6e6", "c7e6"] and proof[23][0]["line"][0] == "e2e6",
        "Nhánh minh họa",
    )
    require(
        all(
            len(proof[i]) == 3 and all(p["kind"] == "cp" and p["bound"] is None for p in proof[i])
            for i in (23, 25)
        ),
        "Thiếu PV",
    )
    require(
        proof[23][0]["value"] > proof[23][1]["value"]
        and proof[25][0]["line"][0] == "h6e6"
        and proof[25][0]["value"] > 0 > max(v["value"] for v in proof[25][1:]),
        "Điểm phân tích thay đổi",
    )
    scenes = []
    for i, label, marks, text in CUES:
        if isinstance(i, str):
            scenes.append(
                cue(
                    scenes[-1]["after"],
                    proof[23][1]["line"][int(i[1]) - 1],
                    22,
                    label,
                    marks,
                    text,
                    "variation",
                )
            )
        else:
            kind = "return" if scenes and scenes[-1]["kind"] == "variation" else "main"
            motion = scenes and scenes[-1]["ply"] != i
            r = rows[i - 1]
            scenes.append(
                cue(
                    r["before"] if motion else r["after"],
                    r["move"] if motion else "",
                    i,
                    label,
                    marks,
                    text,
                    kind,
                )
            )
    for j, ply in [(16, 23), (20, 25), (21, 25)]:
        scenes[j]["comparison"] = [(p["line"][0], p["value"]) for p in proof[ply]]
        scenes[j]["root"] = rows[ply - 1]["before"]
    return dict(
        players=g["players"], title="Mượn ngòi", scenes=scenes, source="control", result=g["result"]
    )


if __name__ == "__main__":
    save(OUT / "clip.json", excerpt(audit(OUT / "control"), OUT / "focus"))
