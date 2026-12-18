"""Đo CPU của bộ ghép V6 trên mẫu 75 giây, tách sổ thử nghiệm khỏi mọi bản sản xuất.

Chạy từ gốc repo với PYTHONPATH trỏ vào bản mã cần đo, như benchmark_cpu.py.
Bộ ghép CP13 cần bộ cấp dữ liệu ván AI đã kiểm vì CP13 chỉ có bảng danh trận.
"""
import argparse
import importlib.util
from pathlib import Path
import shutil
import time

from klib import copyright_guard as cg, digest, save
from klib.namegate import pre
import v6

ROOT = Path.cwd()
STORE = ROOT / "cache/perf"
REF = STORE / "reference"


def run(before):
    # Cùng bảng AI cho hai lượt. Riêng bộ ghép cũ được nạp từ bản giải nén CP13.
    v6.__path__.insert(0, str(ROOT / "v6"))
    label, source = ("assembleBefore", "base") if before else ("assembleAfter", "accel")
    folder = STORE / label
    folder.mkdir(exist_ok=True)
    cg.CONFIG = folder / "copyright-owner.local.json"
    cg.REGISTRY = folder / "fixture.sqlite3"
    if cg.REGISTRY.exists() or (folder / "part.mp4").exists():
        raise FileExistsError("Đã có kết quả, giữ nguyên hồ sơ")
    save(cg.CONFIG, dict(owner="Chủ Phim Thử Nghiệm", phone="0" * 10))
    pre("out/v5/PV01.json")
    pre("out/v5/PV01.timeline.json")
    ep = folder / "part.ep.json"
    battle = folder / "part.battle.mp4"
    for path in [ep, battle]:
        shutil.copyfile(STORE / source / path.name.replace("part.", "75."), path)
    if Path(cg.__file__).resolve().is_relative_to(REF) != before:
        raise ValueError("Sai PYTHONPATH")
    if before:
        spec = importlib.util.spec_from_file_location("v6.refcompose", REF / "v6/compose.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    else:
        import v6.compose as module

    start = time.monotonic()
    result = module.compose(ep, preview720=False)
    total = time.monotonic() - start
    summary = dict(wall_s=total, video_s=result["video_s"], sha256=digest(folder / "part.mp4"),
                   battle=digest(battle), lufs=result["loudness"]["lufs"], peak=result["loudness"]["true_peak"],
                   frames=result["frames"], sealed=result["sealed"], stats=result.get("segments"))
    save(folder / "measure.json", summary)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("before", "after"))
    print(run(parser.parse_args().mode == "before"))
