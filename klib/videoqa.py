"""Đối chiếu biên bản, phụ đề, điểm hạ quân, hình cuối mỗi cảnh và mẫu âm sau giải mã."""

import json, sys, subprocess
from pathlib import Path
import av
import numpy as np
from scipy.signal import correlate, correlation_lags
from scipy.io import wavfile
from .audit import require, audit
from .studio import image_size, BLOCK, RATE, HIT, table, subtitles, caption
from .storm_intro import enabled, overlay_board
from . import brand_intro
from . import save, digest, CACHE, OUT
from engine import step, board, V, ff, up


def sequence(plan, g):
    scenes = plan["scenes"]
    rows = g["rows"]
    require(plan["players"] == g["players"] and plan["result"] == g["result"], "Nhầm ván")
    last = None
    position = None
    root = None
    frame = brand_intro.offset(plan)
    stats = dict(main=0, variation=0, returns=0)
    for c in scenes:
        f, curr, m, n = c["before"], c["after"], c["move"], c["ply"]
        require(c["from_frame"] == frame and frame < c["to_frame"], "Timeline")
        require(
            frame * BLOCK <= c["voice_start"]
            and c["voice_start"] + c["voice_samples"] <= c["to_frame"] * BLOCK,
            "Lời bình",
        )
        require(c["hit_frame"] == (frame + HIT if m else None), "Nhịp hạ quân")
        frame = c["to_frame"]
        require((step(f, m) if m else f) == curr, "Sai diễn biến")
        require(
            c["check"] == bool(m and ff.gives_check(V, f, [up(m)]))
            and c["capture"] == (board(f).get(m[2:]) if m else None),
            "Chiếu / ăn",
        )
        caption(c["text"])
        if c["kind"] == "variation":
            require(f == position and n == last, "Sai nhánh")
            if root is None:
                root = f
            stats["variation"] += bool(m)
        else:
            require(
                0 <= n <= len(rows) and curr == (rows[n - 1]["after"] if n else g["start"]),
                "Sai bàn",
            )
            if c["kind"] == "return":
                require(root == curr == f and n == last and not m, "Sai thế hoàn nguyên")
                root = None
                stats["returns"] += 1
            else:
                # tập hai thế: đúng một lượt "bày bàn mới" được đổi bàn, bàn mới phải là thế xuất phát của ván hai
                new = bool(n and rows[n - 1].get("bridge") and last == n - 1 and not m)
                require(
                    c["kind"] in ("main", "pause") and root is None and (not position or f == position or new),
                    "Nhảy thế",
                )
                require(c["kind"] == "main" or (not m and not c["text"] and c["slot"] == c["pause"] * 30), "Cảnh dừng")
                require(last is None or n == last + bool(m or new), "Thiếu lượt")
                if m:
                    require(
                        n and m == rows[n - 1]["move"] and f == rows[n - 1]["before"],
                        "Sai thực chiến",
                    )
                    stats["main"] += 1
                last = n
        position = curr
    require(root is None and frame == plan["frames"], "Nhánh hở hoặc sai thời lượng")
    if plan.get("format") == "long":
        require(stats["main"] == sum(not r.get("bridge") for r in rows) and last == len(rows), "Thiếu nước trong bản dài")
    if plan.get("format") == "sample":
        from .duel import validate

        validate(plan, g)
        require(stats == dict(main=8, variation=4, returns=2) and frame == 2400, "Đoạn đối chiếu")
    elif plan.get("style") == "M":
        from .mix import validate

        validate(plan, g)
    elif plan.get("style"):
        from .narrator import validate

        validate(plan, g)
    return stats


def verify(src):
    plan = json.loads(src.with_suffix(".timeline.json").read_text())
    from .preview import source

    g = source(plan)
    if plan.get("format") == "long":
        require(
            900 * 30 <= plan["frames"] - brand_intro.overhead(plan) <= (1800 if plan.get("history") else 1200) * 30
            and plan["scenes"][-1]["ply"] == len(g["rows"]),
            "Thời lượng / lượt cuối",
        )
    if plan.get("format") == "short":
        require(40 * 30 <= plan["frames"] - brand_intro.overhead(plan) <= 60 * 30, "Shorts")  # chưa tính 10 giây intro Shorts
    report = sequence(plan, g)
    if "commentary_sha256" in plan:
        report["commentary_sha256"] = plan["commentary_sha256"]
        report["mix"] = plan["mix"]
    if brand_intro.applies(plan):
        report["opening"] = brand_intro.gate(plan)  # cổng bắt buộc, số đo ở brand_intro.table()
    elif brand_intro.offset(plan) and brand_intro.applies_short(plan):
        report["opening"] = brand_intro.gate_short(plan)  # Short dựng mới: intro Shorts, số đo ở brand_intro.short_table()
    _media(src, plan, g, report, CACHE / (src.stem + ".wav"))


def _media(src, plan, g, report, wav):
    scenes = plan["scenes"]
    require(src.with_suffix(".srt").read_text() == subtitles(scenes), "Sai SRT")
    streams = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(src)]
        )
    )["streams"]
    v, a = streams
    require(
        v["codec_name"] == "h264"
        and (v["width"], v["height"]) == image_size(plan)
        and v["avg_frame_rate"] == "30/1"
        and v["pix_fmt"] == "yuv420p",
        "Định dạng hình",
    )
    require(
        all(v[k] == "bt709" for k in ["color_space", "color_transfer", "color_primaries"]), "BT.709"
    )
    require(a["codec_name"] == "aac" and int(a["sample_rate"]) == RATE, "Định dạng tiếng")
    diff = 1000 * max(abs(float(v[k]) - float(a[k])) for k in ["start_time", "duration"])
    require(diff < 80, "Lệch hình tiếng")
    probes = {c["to_frame"] - 2: (c, 50) for c in scenes}
    for c in scenes:
        if c["move"]:
            for h in (8, HIT):
                probes[c["from_frame"] + h] = (c, h)
    if brand_intro.offset(plan) and brand_intro.applies(plan):  # giông phải thấy thật trong MP4: tia sét và trời đen phủ bàn
        for k in (*brand_intro.STRIKES, 30, 62):
            probes[scenes[0]["from_frame"] + k] = (scenes[0], 50)
    vertical = plan.get("format") == "short"
    mae = []
    count = 0
    skip = brand_intro.offset(plan)
    marks = {f: x for f, x in enumerate(brand_intro.pictures(plan)) if f % 45 == 0 or f == skip - 1} if skip else {}
    intro_error = []
    with av.open(str(src)) as reader:
        reader.streams.video[0].codec_context.thread_count = 2
        for img in reader.decode(video=0):
            require(abs(float(img.pts * img.time_base) - count / 30) < 0.0001, "PTS")
            if count in marks:
                intro_error.append(brand_intro.verify_picture(
                    count, img.reformat(format="rgb24", src_colorspace="ITU709").to_ndarray(), marks.pop(count)))
            if count in probes:
                c, h = probes[count]
                board_im = table(c)(h)
                if enabled(plan,c,count):
                    board_im = overlay_board(board_im,count-skip,xy=(0,0),size=board_im.size)
                expected = np.asarray(board_im, dtype=float)
                pixels = img.reformat(format="rgb24", src_colorspace="ITU709").to_ndarray()
                if vertical:
                    from PIL import Image

                    decoded = np.array(
                        Image.fromarray(pixels[342:1458, 36:1044]).resize((840, 930))
                    )
                else:
                    decoded = pixels[2:932, 540:1380]
                err = np.abs(decoded - expected)
                tiles = err[15:915, 15:825].reshape(10, 90, 9, 90, 3).mean(axis=(1, 3, 4))
                require(tiles.max() < (19 if vertical else 14), ("Bàn cờ", count, tiles.max()))
                mae.append(float(tiles.max()))
            count += 1
    require(count == plan["frames"] and len(mae) == len(probes), "Giải mã thiếu")
    hz, ref = wavfile.read(wav, mmap=True)
    require(hz == RATE and len(ref) == count * BLOCK, "Độ dài WAV")
    data = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(src), "-map", "0:a", "-f", "s16le", "-"]
    )
    channels = 1 if ref.ndim == 1 else ref.shape[1]
    require(int(a["channels"]) == channels and channels in (1,2), "Sai số kênh")
    ref = ref.reshape(-1,channels)
    got = np.frombuffer(data, dtype="<i2").reshape(-1,channels)
    require(abs(len(ref) - len(got)) < 1024 and abs(got.astype(np.int32)).max() < 32768, "Mẫu âm")
    lags = []
    peaks = []
    if skip:
        # Nhạc hiệu trong bản phối phải đúng tệp đã duyệt, chỉ khác mức to nhỏ.
        a0, b0 = brand_intro.samples().astype(float).mean(1), ref[:skip * BLOCK].astype(float).mean(1)
        require(np.dot(a0, b0) / np.linalg.norm(a0) / np.linalg.norm(b0) > 0.99, "Sai nhạc hiệu")
        report.setdefault("opening", {}).update(picture_error=round(max(intro_error), 2), pictures_checked=len(intro_error))
        scenes = [dict(voice_start=t * RATE // 100, voice_samples=1, move="") for t in (120, 550, 812, 900, 1050, 1153)] + scenes
    for c in scenes:
        for t in [
            c["voice_start"] if c["voice_samples"] else None,
            c["hit_frame"] * BLOCK if c["move"] else None,
        ]:
            if t is None:
                continue
            start = t - 2800
            stop = min(len(got), t + 26000)
            for ch in range(channels):
                x, y = ref[start:stop,ch].astype(float), got[start:stop,ch].astype(float)
                corr = correlate(y, x, method="fft")
                best = corr.argmax()
                lags.append(1000 * abs(int(correlation_lags(len(y), len(x))[best])) / RATE)
                peaks.append(float(corr[best] / np.linalg.norm(x) / np.linalg.norm(y)))
    require(max(lags) < 80 and min(peaks) > 0.86, "Lệch âm sau mã hóa")
    report.update(
        file=src.name,
        sha256=digest(src),
        game=plan["source"],
        plies_checked=len(g["rows"]),
        frames=count,
        size="x".join(map(str, image_size(plan))),
        fps=30,
        video="H.264 BT.709",
        audio="AAC 48000 Hz",
        seconds=count / 30,
        scenes=len(plan["scenes"]),
        board_samples=len(mae),
        subtitles=sum(bool(c["text"]) for c in plan["scenes"]),
        max_cell_error=round(max(mae), 3),
        duration_or_start_delta_ms=round(diff, 3),
        max_pcm_lag_ms=max(lags),
        min_audio_correlation=round(min(peaks), 4),
        manual=[
            "Nghe từng câu và kiểm phát âm",
            "Xem trên điện thoại",
            "Duyệt quyền hình và nội dung",
            "Trọng tài WXF nếu có lặp",
        ],
    )
    save(src.with_suffix(".qa.json"), report)
    print(report)


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
