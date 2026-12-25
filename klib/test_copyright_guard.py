"""Regression: real H.264 encodes, downscale, false-positive rejection, local ledger."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageDraw

from . import copyright_guard as cg


def scene(w, h, i):
    im = Image.new("RGB", (w, h), "#081522")
    d = ImageDraw.Draw(im)
    d.rectangle((w*.12, h*.12, w*.88, h*.79), fill="#aa8755", outline="#efd5a0", width=3)
    for k in range(10):
        x, y = int(w*(.12+.76*k/9)), int(h*(.12+.67*k/9))
        d.line((x, h*.12, x, h*.79), fill="#754d2a", width=3)
        d.line((w*.12, y, w*.88, y), fill="#754d2a", width=3)
        d.ellipse((x-20, y-20, x+20, y+20), fill="#e8ba73", outline="#9e2a0b", width=4)
    d.ellipse((w*.3+i*2, h*.43, w*.3+i*2+55, h*.43+55), fill="#db7142")
    d.text((w*.12, h*.84), "KY DAI PHONG VAN / AI DAU AI", fill="white")
    return im


def encode(path, w, h, raw=None):
    wm = cg.Watermark(raw, w, h) if raw else None
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pixel_format", "rgb24",
        "-video_size", f"{w}x{h}", "-framerate", "10", "-i", "-", "-c:v", "libx264", "-crf", "19",
        "-pix_fmt", "yuv420p", "-threads", "2", str(path)], stdin=subprocess.PIPE)
    try:
        for i in range(24):
            f = scene(w, h, i)
            p.stdin.write((wm.apply(f) if wm else f).tobytes())
        p.stdin.close()
        if p.wait():
            raise RuntimeError("FFmpeg")
    finally:
        if p.poll() is None:
            p.kill()
            p.wait()


class CopyrightGuardTest(unittest.TestCase):
    def test_mark_and_transcode(self):
        # Fictional test identity only, not the private production configuration.
        raw = cg.packet("Chủ Phim Thử Nghiệm", "0000000000", 47)
        expected = cg.parse(raw)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for w,h in [(1280,720),(720,1280)]:
                with self.subTest(size=(w,h)):
                    f = scene(w,h,0)
                    marked = cg.Watermark(raw,w,h).apply(f)
                    err = np.asarray(f,dtype=float) - np.asarray(marked,dtype=float)
                    self.assertGreater(20*np.log10(255/np.sqrt(np.mean(err**2))), 40)
                    self.assertEqual(cg.decode_scores(cg.scores(marked)), expected)
                    a, b = tmp/f"{w}.mp4", tmp/f"{w}-small.mp4"
                    encode(a,w,h,raw)
                    self.assertEqual(cg.decode_video(a,9), expected)
                    subprocess.run(["ffmpeg","-y","-v","error","-i",str(a),"-vf",f"scale={w//2}:{h//2}",
                        "-c:v","libx264","-crf","28","-threads","2",str(b)],check=True)
                    self.assertEqual(cg.decode_video(b,9), expected)
            a=tmp/"clean.mp4"
            encode(a,1280,720)
            with self.assertRaises(ValueError):
                cg.decode_video(a,5)

    def test_registry_and_legacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            config = tmp / "private.json"
            config.write_text(json.dumps({"owner": "Test Owner", "phone": "0000000000"}))
            with patch.object(cg, "CONFIG", config), patch.object(cg, "REGISTRY", tmp / "registry.sqlite3"):
                self.assertEqual(cg.parse(cg.register("first"))["video_id"], "XQ-00000001")
                a, b = tmp/"clean.mp4", tmp/"marked.mp4"
                encode(a,1280,720)
                original = cg.digest(a)
                evidence = cg.mark_file(a,b)
                self.assertEqual(evidence["video_id"], "XQ-00000002")
                self.assertEqual(original, cg.digest(a))
                self.assertTrue(cg.compare(b)["byte_identical"])
                with self.assertRaises(ValueError):
                    cg.mark_file(a,b)


class FastBlend(unittest.TestCase):
    def test_fast_same_as_pillow(self):
        """Bản OpenCV phải trùng từng điểm ảnh với công thức Pillow gốc."""
        from PIL import ImageChops

        w = cg.Watermark(cg.packet("Thử", "0900000000", 7), 1920, 1080)
        rng = np.random.default_rng(3)
        for pixels in (rng.integers(0, 256, (1080, 1920, 3), dtype=np.uint8), np.full((1080, 1920, 3), 254, np.uint8)):
            im = Image.fromarray(pixels)
            coefficient = cg.project(im.convert("L"), w.nx, w.ny)
            delta = cg.STEP * (2 * np.rint((coefficient / cg.STEP - w.target) / 2) + w.target) - coefficient
            mask = (delta[:, :, None, None] * w.pattern[None, None]).transpose(0, 2, 1, 3).reshape(w.ny * 20, w.nx * 20)
            grown = np.asarray(Image.fromarray(mask).resize(im.size, Image.Resampling.BILINEAR))
            bias = int(np.ceil(cg.STEP))
            offset = Image.fromarray((np.rint(grown) + bias).astype(np.uint8)).convert("RGB")
            self.assertTrue(np.array_equal(np.asarray(ImageChops.add(im, offset, offset=-bias)), np.asarray(w.apply(im))))


if __name__ == "__main__":
    unittest.main()
