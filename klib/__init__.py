"""Kỳ Đài Phong Vân • KLIB V5, tách kho và đầu ra của phim trường cũ."""

from pathlib import Path
import hashlib, json

OUT = Path("out/v5")
CACHE = Path("cache/v5")


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(path)
