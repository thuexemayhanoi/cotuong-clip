"""Xuất số liệu thô đã lọc, không đưa sổ, số điện thoại hay đường dẫn riêng vào Git."""
import json
from pathlib import Path

from klib import digest
from klib.audit import require
from klib.namegate import passed
from .benchmark_cpu import CASES
from .compare_cpu import aac_digest

ROOT = Path("cache/perf")
EVIDENCE = Path("v6/evidence/performance")


def read(path):
    return json.loads(path.read_text())


def sample(label, case):
    folder = ROOT / label / case
    video = folder / f"{CASES[case][0]}.mp4"
    timing = read(folder / "timing.json")
    qa = read(video.with_suffix(".qa.json"))
    gate = read(video.with_suffix(".namegate.json"))
    seal = read(video.with_suffix(".copyright.json"))
    require(passed(video), f"Chưa qua cổng {video}")
    require(digest(video) == timing["sha256"] == qa["sha256"] == seal["sha256"], "SHA")
    require(timing["fixture"] and timing["frames"] == qa["frames"], "Số khung")
    require(seal["watermark"] == "XQW1" and len(seal["frame_dhash"]) == 12, "XQW1")
    timing["qa"] = {k: qa[k] for k in ("board_samples", "max_cell_error", "subtitles",
                                      "duration_or_start_delta_ms", "max_pcm_lag_ms",
                                      "min_audio_correlation", "plies_checked")}
    timing["namegate"] = dict(status=gate["status"], layers=gate["layers"], seconds=gate["seconds"])
    return timing


def report(label="after", cases=CASES):
    out = dict(base="8511c8c", cpu_quota=4, memory_gib=16, measurements=[], cases={})
    suffix = "" if label == "after" else label + "-"
    for case in cases:
        a, b = [sample(run, case) for run in ("before", label)]
        root = ROOT / label / case
        resume = read(root / "resume.json")
        require(resume["rendered"] == 0 and digest(root / "picture.mp4") == resume["sha256"], "Resume")
        require(all(a[k] == b[k] for k in ("timeline", "wav", "frames", "size", "logic", "lines")), "Khác nguồn")
        require(b["segments"]["reused"] == 0, "Yêu cầu dựng mới")
        scores = read(ROOT / f"quality-{suffix}{case}.json")
        require(scores["frames"] == a["frames"], "SSIM thiếu khung")
        for run in ("before", label):
            video = ROOT / run / case / f"{CASES[case][0]}.mp4"
            require(scores["aac_sha256"] == aac_digest(video), "Âm thanh AAC khác")
        out["cases"][case] = dict(before=a, after=b, resume=resume, quality=scores)
        for stage, column in [("Dựng hình và mã hóa", "encode_s"), ("Kiểm đầu vào tới niêm phong", "total_s")]:
            row = dict(case=case, frames=a["frames"], stage=stage, before_s=a[column], after_s=b[column],
                       comparable=True, ratio=round(a[column] / b[column], 4),
                       qa=f'XQW1 thử nghiệm, cờ, PTS, MC, AAC trùng, SSIM {scores["ssim"]}')
            if column == "encode_s":
                row.update(resume_s=resume["wall_s"], sha256=resume["sha256"])
            else:
                row["sha256"] = b["sha256"]
            out["measurements"].append(row)
    if label != "after":
        return out
    cold = [json.loads((ROOT / "tts-probe" / f"{label}.log").read_text().splitlines()[-1])
            for label in ("before", "after")]
    require(cold[0]["sha256"] == cold[1]["sha256"], "WAV khác")
    out["cold_speech"] = dict(zip(("before", "after"), cold))
    out["measurements"].append(dict(case="1 câu", stage="VieNeu mới", before_s=cold[0]["wall_s"],
                                    after_s=cold[1]["wall_s"], comparable=True, sha256=cold[1]["sha256"],
                                    ratio=round(cold[0]["wall_s"] / cold[1]["wall_s"], 4),
                                    qa="WAV trùng SHA, một lần đo"))
    return out


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("P03", "P04", "P06", "P07"), nargs="?", default="P03")
    args = parser.parse_args()
    if args.stage == "P03":
        result = report()
    elif args.stage == "P07":
        result = report("avmux")
        for case, pair in result["cases"].items():
            old, current = sample("final", case), pair["after"]
            require(not current["aac_cached"], "Đo nhầm AAC từ cache")
            require(current["sha256"] == old["sha256"], "Khác MP4 sau tách AAC")
            require(current["namegate"]["layers"] == old["namegate"]["layers"], "Thiếu lớp hậu kiểm")
            gates = [read(ROOT / label / case / f"{CASES[case][0]}.namegate.json")
                     for label in ("final", "avmux")]
            require(gates[0]["asr_text_sha256"] == gates[1]["asr_text_sha256"], "Chênh bản nhận dạng")
            pair["aac_check"] = dict(same_file=True, same_asr_text=True, same_layers=True,
                                     previous_s=old["total_s"], previous_mux_s=old["mux_s"])
    elif args.stage == "P06":
        result = report("final")
        for case, sample_pair in result["cases"].items():
            previous = "after" if case == "full" else "next"
            old, new = [sample(tag, case) for tag in (previous, "final")]
            same_picture = old["sha256"] == new["sha256"]
            guards = [read(ROOT / tag / case / f"{CASES[case][0]}.namegate.json") for tag in (previous, "final")]
            sample_pair["gate_check"] = dict(same_file=same_picture, previous_s=guards[0]["seconds"],
                same_asr_text=guards[0]["asr_text_sha256"] == guards[1]["asr_text_sha256"],
                same_layers=guards[0]["layers"] == guards[1]["layers"])
            result["measurements"].append(dict(case=case, frames=new["frames"], stage="Cổng MC sau dựng",
                before_s=guards[0]["seconds"], after_s=guards[1]["seconds"], comparable=same_picture,
                ratio=round(guards[0]["seconds"]/guards[1]["seconds"], 4) if same_picture else None,
                sha256=new["sha256"], qa="OCR và ASR trên cùng MP4" if same_picture else "Khác MP4, chỉ tham khảo"))
    else:
        short = ("15", "75", "short")
        result = report("next", short)
        result["intermediate"] = report("fast", short)["cases"]
    (EVIDENCE / f"{args.stage}.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    for row in result["measurements"]:
        print(row["case"], row["stage"], row["before_s"], row["after_s"], row["ratio"])
