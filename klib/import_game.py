"""Phục hồi một kỳ phổ AI nội bộ và chứng cứ tìm kiếm từ gói nghiệm thu."""

import argparse
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from . import OUT
from .audit import audit, require
from .uci import NET_HASH

# Mã nguồn và bản kê đi cùng commit, độc lập với tệp do bên nhập cung cấp.
APPROVED = {"first": "rapid/first", "return": "rapid/return", "masters": "masters"}
EVIDENCE = Path(__file__).parent / "evidence"


def import_game(src, name, root=OUT):
    dest = root / APPROVED[name]
    if dest.exists():
        raise FileExistsError(dest)
    manifest = json.loads((EVIDENCE / (name + ".sha256.json")).read_text())
    require(json.loads((src / "seal.json").read_text()) == manifest, "Kỳ phổ chưa duyệt")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as work:
        folder = Path(work) / "pending"
        folder.mkdir()
        for f in [*manifest, "seal.json"]:
            path = src / f
            require(path.is_file() and not path.is_symlink(), "Nguồn không hợp lệ")
            shutil.copyfile(path, folder / f)
        require(json.loads((folder / "seal.json").read_text()) == manifest, "Sai niêm phong")
        g = audit(folder)
        require(g["rankable"] and all(e["network"] == NET_HASH for e in g["engines"]), "Quyền")
        folder.rename(dest)
    return dest


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("src", type=Path)
    p.add_argument("game", choices=APPROVED)
    args = p.parse_args()
    print(import_game(args.src, args.game))
