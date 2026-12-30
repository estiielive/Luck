#!/usr/bin/env python3
"""Makes the reference picture of one step: the whole scene, and below it a close-up before and after.
Usage: python3 tools/reference_frame.py 1        (needs Pillow; writes frames/step_01.jpg)"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = ["Starting scene, no effects", "Soft shadows", "Ambient occlusion", "Ground noise", "River reflection", "Roughness map", "Normal mapping",
         "Bloom", "Water caustics", "Light through leaves", "Rim light on the hero", "Distance fog", "ACES tone mapping"]

def font(size):
    for f in ("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVuSans-Bold.ttf", "arialbd.ttf"):
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    return ImageFont.load_default()

def tag(img, text, x, y, size):
    d, f = ImageDraw.Draw(img, "RGBA"), font(size); b = d.textbbox((0, 0), text, font=f); p = size * .55
    d.rounded_rectangle((x, y, x + b[2] - b[0] + 2 * p, y + b[3] - b[1] + 2 * p), radius=size * .45, fill=(12, 14, 18, 205)); d.text((x + p - b[0], y + p - b[1]), text, font=f, fill=(255, 255, 255))

def main():
    n = int(sys.argv[1]); samples = sys.argv[2] if len(sys.argv) > 2 else "12"; cam = f"close{n}"
    exe = os.path.join(HERE, "build", "meadow"); run = [exe] if os.environ.get("DISPLAY") or os.name == "nt" or sys.platform == "darwin" else ["xvfb-run", "-a", exe]
    with tempfile.TemporaryDirectory() as t:
        def shots(name, jobs, size): open(f"{t}/{name}", "w").write("\n".join(f"{t}/{f} {s} {c}" for f, s, c in jobs)); return subprocess.Popen(run + ["--list", f"{t}/{name}", "--size", size, "--samples", samples], stdout=subprocess.DEVNULL)
        work = [shots("a", [("wide.png", n, "main")], "1920x1080")] + ([shots("b", [("before.png", n - 1, cam), ("after.png", n, cam)], "954x660")] if n else [])
        if any([w.wait() for w in work]): sys.exit("The renderer stopped with an error")
        wide = Image.open(f"{t}/wide.png").convert("RGB"); tag(wide, f"Step {n} · {NAMES[n]}" if n else NAMES[0], 36, 34, 40); os.makedirs(f"{HERE}/frames", exist_ok=True)
        if n:
            page = Image.new("RGB", (1920, 1080 + 12 + 660), (12, 14, 18)); page.paste(wide, (0, 0))
            for i, k in enumerate(("before", "after")): c = Image.open(f"{t}/{k}.png").convert("RGB"); tag(c, k.capitalize(), 24, 24, 28); page.paste(c, (i * 966, 1092))
        else: page = wide
        page.save(f"{HERE}/frames/step_{n:02d}.jpg", quality=93, subsampling=0)

main()
