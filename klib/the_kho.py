"""Loạt 30 Shorts "Thế cờ khó" (TK01–TK30): 10 giây intro, câu đố, 10 giây cho người xem nghĩ, rồi giải tới chiếu bí. Cả clip 50–60 giây.

Khung, bàn cờ và tiếng dùng chung klib.nhap_mon; nội dung ở klib/scripts/the_kho (sửa viet_bai.py). Lệnh giống nhap_mon:

    python klib/scripts/the_kho/viet_bai.py && python -m klib.the_kho kiem
    python -m klib.the_kho loi TK01
    cache/v5/tts/bin/python -m klib.speech out/the_kho/TK01.plan.json
    python -m klib.the_kho do TK01 | xem TK01 | dung TK01
    python -m klib.namegate post out/the_kho/TK01/TK01.mp4
    python -m klib.the_kho qa TK01
"""
import sys
from pathlib import Path

from . import nhap_mon as N

N.DATA = Path(__file__).parent / "scripts/the_kho/bai.json"
N.OUT = N.T.ROOT / "out/the_kho"
N.TARGET, N.PACE, N.GAP, N.LO, N.HI = 47.5, .9, 36, 50, 60
N.HEAD, N.TAG = "GIẢI CỜ THẾ", "the_kho"
N.KIND, N.PLAYLIST = "YouTube Shorts · đố và giải cờ thế", "Thế cờ khó: 10 giây để nghĩ"

if __name__ == "__main__":
    N.main(sys.argv[1], sys.argv[2:])
