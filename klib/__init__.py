"""Kỳ đài Vân Các • KLIB V5, tách kho và đầu ra của phim trường cũ."""
from pathlib import Path
import hashlib, json

OUT = Path('out/v5')
CACHE = Path('cache/v5')

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def save(path, data):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    tmp.replace(path)
