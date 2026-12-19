"""Báo cáo đối chiếu trên máy người xem, không tải ảnh hoặc mã từ mạng."""

import base64
import io
import json
import sys
from html import escape
from pathlib import Path

from PIL import Image

from klib import digest

from .plan import OUT


def read(path):
    return json.loads(path.read_text())


def jpeg(path, crop=None, width=452):
    with Image.open(path) as im:
        im = im.crop(crop) if crop else im.copy()
    im.thumbnail((width, 1400), Image.Resampling.LANCZOS)
    stream = io.BytesIO()
    im.save(stream, format="JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(stream.getvalue()).decode()


def report(dest):
    units = ["Tướng", "Sĩ", "Tượng", "Mã", "Xe", "Pháo", "Tốt"]
    shots = []
    metrics = []
    for name, title in [
        ("reel", "Bảy pha bắt quân"),
        ("ld01", "LD01 · 1080p"),
        ("iphone", "LD01 · 720p"),
    ]:
        folder = OUT / ("ld01" if name == "iphone" else name)
        video = folder / f"{name}-review.mp4"
        meta = read(video.with_suffix(".metrics.json"))
        gate = read(video.with_suffix(".namegate.json"))
        if meta["sha256"] != digest(video) or gate["sha256"] != meta["sha256"] or not meta["namegate"]:
            raise ValueError("Đã đổi video hoặc cổng chưa đạt")
        shots_info = meta["scenes"]
        metrics.append(f"""<tr><td>{title}</td><td>{meta["frames"]:,}</td><td>{len(shots_info)}</td>
        <td>{max(abs(s["offset"]) for s in shots_info)}</td>
        <td>{max(abs(s["aac_delay_samples"]) for s in shots_info) / 48:.2f}</td>
        <td>{meta["lufs"]:.1f}</td><td>{meta["true_peak"]:.1f}</td>
        <td>{gate["layers"]["ocr_frames"]}</td></tr>""")
    folder = OUT / "reel"
    plan = read(folder / "plan.json")
    for i, (e, u) in enumerate(zip(plan["events"], units, strict=True)):
        f = e["hit_frame"]
        shots.append(
            {
                "name": u,
                "info": f"{e['code']} · Lượt {e['ply']} · {e['from']} → {e['to']} · Khung {f}",
                "before": jpeg(OUT / f"old-{e['type']}.jpg"),
                "after": jpeg(folder / f"reel-{f}.jpg", (8, 10, 568, 922)),
                "phone": jpeg(folder / f"reel-{f}.jpg", width=844),
                "red": jpeg(folder / "gallery" / f"r{e['type']}.jpg", width=320),
                "black": jpeg(folder / "gallery" / f"b{e['type']}.jpg", width=320),
            }
        )
    matrix = read(Path(__file__).with_name("matrix.json"))
    rows = "".join(
        f"<tr><td>{escape(k)}</td><td>{a}</td><td>{b}</td><td>{escape(note)}</td></tr>"
        for k, a, b, note in matrix
    )
    html = """<!doctype html><html lang="vi"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hán Sở · Duyệt cảnh V7</title>
<style>
*{box-sizing:border-box}body{background:#0a1c1b;color:#f7efd9;margin:auto;padding:24px 14px 56px;max-width:980px;font:16px/1.52 system-ui}
h1,h2{font-family:Georgia,serif;font-weight:500}h1{font-size:clamp(34px,6vw,62px);line-height:1.1;margin:12px 0}h2{font-size:29px;margin:36px 0 8px}
small,figcaption,h2,#info{color:#edc889}small{letter-spacing:.13em}p{max-width:80ch}
button{background:#173330;color:white;border:1px solid #45685d;padding:10px 16px;border-radius:20px;font:inherit;cursor:pointer}
button.on{background:#edc889;color:#101e1d}nav{display:flex;gap:7px;flex-wrap:wrap;margin:20px 0}
section{display:grid;grid-template-columns:1fr 1fr;gap:8px;max-width:700px;margin:auto}
figure{margin:0}img{display:block;width:100%;border-radius:4px}figcaption{text-align:center;margin:5px}
table{border-collapse:collapse;text-align:left;width:100%;font-variant-numeric:tabular-nums}th{color:#f1d29f}td,th{border-bottom:1px solid #2b4c45;padding:10px 8px;vertical-align:top}tr:nth-child(odd){background:#102824}td:first-child{min-width:124px}
.scroll{overflow:auto}summary{cursor:pointer;color:#f6d8aa;margin:18px 0}#info{text-align:center}#phone{max-width:844px;margin:auto}details section{max-width:540px}
@media(max-width:580px){td,th{font-size:14px;padding:8px 5px}td:first-child{min-width:80px}button{font-size:14px;padding:9px 14px}}
</style>
<small>PHIM TRƯỜNG CỜ TƯỚNG · V7</small>
<h1>Hán Sở tranh hùng</h1>
<p>Đối chiếu bảy pha bắt quân. Chọn quân để xem cùng thời điểm trên V6 và V7, sau đó mở hình hai phe hoặc toàn khung. Bản kiểm tra nội bộ, chưa nghiệm thu.</p>
<nav></nav><p id="info"></p>
<section><figure><img id="before" alt="Khung V6"><figcaption>V6 · CP09</figcaption></figure>
<figure><img id="after" alt="Khung V7"><figcaption>V7 · Bản dựng thử</figcaption></figure></section>
<details><summary>Hai nguyên mẫu ở góc cận</summary><section><img id="red" alt="Phe Đỏ"><img id="black" alt="Phe Đen"></section></details>
<details open><summary>Toàn khung thu nhỏ theo chiều ngang 844 px</summary><img id="phone" alt="Khung kiểm tra điện thoại"></details>
<h2>Đo trên bản AAC và H.264</h2>
<div class="scroll"><table><tr><th>Bản thử</th><th>Khung</th><th>Lượt</th><th>Lệch hình¹</th><th>Trễ ms²</th><th>LUFS</th><th>dBTP</th><th>OCR³</th></tr>METRICS</table></div>
<p>¹ Sai số lớn nhất tính theo khung so với Master Timeline của từng bản thử. ² Độ trễ lớn nhất qua tương quan âm thanh quanh từng mốc chạm. ³ Số khung qua OCR. Cổng tên còn kiểm cả giọng, phụ đề và timeline.</p>
<h2>Đánh giá theo hạng mục</h2>
<p>Điểm V6 do chủ dự án cung cấp. Điểm V7 là nhận định trên mẫu, thang 10. Chưa kiểm tra trên iPhone vật lý. Chưa có cấu hình và sổ cấp mã XQW1 để xác nhận bản giao.</p>
<table><tr><th>Tiêu chí</th><th>V6</th><th>V7</th><th>Ghi nhận</th></tr>MATRIX</table>
<p>Khung V6 được dựng lại với cùng nước, không bật bóng đổ. Khung V7 lấy từ MP4. Hai phiên bản dùng cùng bàn ngọc và cùng luật. Cảnh quân đội là minh họa nghệ thuật.</p>
<script>
const data=SHOTS, nav=document.querySelector('nav')
function choose(i){for(const id of ['before','after','red','black','phone'])document.getElementById(id).src=data[i][id]
document.getElementById('info').textContent=data[i].info
Array.from(nav.children).forEach((b,j)=>{b.classList.toggle('on',i===j);b.setAttribute('aria-pressed',i===j)})}
data.forEach((v,i)=>{const b=document.createElement('button');b.textContent=v.name;b.onclick=()=>choose(i);nav.appendChild(b)})
choose(0)
</script></html>"""
    Path(dest).write_text(
        html.replace("METRICS", "".join(metrics))
        .replace("MATRIX", rows)
        .replace("SHOTS", json.dumps(shots, ensure_ascii=False))
    )


if __name__ == "__main__":
    report(sys.argv[1])
