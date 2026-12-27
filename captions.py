#!/usr/bin/env python3
"""Burn tight white Coolvetica captions (black outline, 1-2 words at a time) into a video.

  python3 captions.py clip.mp4 --srt clip.srt            # captions from an SRT
  python3 captions.py clip.mp4 --caps "secret,heavy"     # transcribe, shout some words

Without --srt the clip is transcribed (pip install faster-whisper) and the
captions are saved next to it as <clip>.captions.srt, so they can be edited and re-run.
Words in CAPITALS stay capitals. Needs ffmpeg, Pillow (pip install pillow) and the free
Coolvetica font (typodermicfonts.com) as fonts/coolvetica.otf or via --font.
"""
import argparse, re, subprocess, sys, tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# Measured on a 1280x720 frame, as fractions of the short side / frame height.
SIZE, OUTLINE = 89 / 720, 6 / 720
BASELINE_WIDE, BASELINE_TALL = 640 / 720, 0.72  # tall videos clear the Shorts/TikTok buttons
MAX_WORDS, MAX_CHARS = 2, 12


def probe(video):
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(video), "-map", "0:v:0", "-frames:v", "1",
         "-f", "rawvideo", "-pix_fmt", "gray", "-loglevel", "info", "-y", "/dev/null"],
        capture_output=True, text=True).stderr
    # The output stream's size already has phone rotation applied.
    sizes = re.findall(r"Video: rawvideo.*?, (\d+)x(\d+)", out)
    if not sizes:
        sys.exit(f"Could not read a video from {video}:\n{out[-800:]}")
    return tuple(map(int, sizes[-1]))


def seconds(stamp):
    h, m, s = stamp.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def read_srt(path):
    """Words with times; a longer cue's time is shared out by word length."""
    words = []
    for block in re.split(r"\n\s*\n", Path(path).read_text(encoding="utf-8-sig").replace("\r", "").strip()):
        m = re.search(r"([\d:,.]+) --> ([\d:,.]+)[^\n]*\n(.+)", block, re.S)
        if not m:
            continue
        a, b, text = seconds(m[1]), seconds(m[2]), re.sub(r"<[^>]+>", "", m[3]).split()
        total, t = sum(len(w) + 1 for w in text), a
        for i, w in enumerate(text):
            end = t + (b - a) * (len(w) + 1) / total
            words.append((t, end, w, i == len(text) - 1))
            t = end
    return words


def transcribe(video, model):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("Pass --srt, or run: pip install faster-whisper")
    segments, _ = WhisperModel(model, compute_type="int8").transcribe(str(video), word_timestamps=True)
    return [(w.start, w.end, w.word.strip().lower(), w.word.strip()[-1:] in ".!?,")
            for s in segments for w in s.words if w.word.strip()]


def group(words, caps):
    cues, cur = [], []
    for start, end, w, stop in words:
        clean = w.strip(".,!?;:\"“”…")
        if not clean:
            continue
        if clean.lower() in caps:
            clean = clean.upper()
        if cur and (len(cur) == MAX_WORDS or len(" ".join(x[2] for x in cur)) + 1 + len(clean) > MAX_CHARS
                    or start - cur[-1][1] > 0.4):
            cues.append(cur)
            cur = []
        cur.append((start, end, clean))
        if stop:
            cues.append(cur)
            cur = []
    if cur:
        cues.append(cur)
    cues = [[c[0][0], c[-1][1], " ".join(x[2] for x in c)] for c in cues]
    for a, b in zip(cues, cues[1:]):  # no flicker between neighbours, no overlaps
        if b[0] - a[1] < 0.25:
            a[1] = b[0]
    return cues


def draw(text, w, h, font):
    """One caption on a transparent strip as wide as the frame, drawn at 2x and scaled down."""
    size, stroke = min(w, h) * SIZE * 2, round(min(w, h) * OUTLINE * 2)
    f = ImageFont.truetype(str(font), size)
    if f.getlength(text) > w * 2 * 0.9:  # shrink a very long word to stay in frame
        f = ImageFont.truetype(str(font), size * w * 2 * 0.9 / f.getlength(text))
    strip = Image.new("RGBA", (w * 2, strip_height(w, h) * 2), (0, 0, 0, 0))
    ImageDraw.Draw(strip).text((w, round(size * 1.2)), text, font=f, anchor="ms", fill="white",
                               stroke_width=stroke, stroke_fill="black")
    return strip.resize((w, strip_height(w, h)), Image.LANCZOS)


def strip_height(w, h):
    return round(min(w, h) * SIZE * 1.6)


def write_strips(cues, w, h, font, folder):
    """PNG captions plus an ffmpeg concat list that shows each one on time."""
    Image.new("RGBA", (w, strip_height(w, h)), (0, 0, 0, 0)).save(folder / "blank.png")
    lines, t = ["ffconcat version 1.0"], 0
    for i, (start, end, text) in enumerate(cues):
        start = max(start, t)
        if end <= start:
            continue
        if start > t:
            lines += ["file blank.png", f"duration {start - t:.3f}"]
        draw(text, w, h, font).save(folder / f"{i}.png")
        lines += [f"file {i}.png", f"duration {end - start:.3f}"]
        t = end
    lines += ["file blank.png", "duration 86400", "file blank.png"]  # outlasts the video, which ends the output
    (folder / "list.txt").write_text("\n".join(lines) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video", type=Path)
    p.add_argument("--srt", type=Path)
    p.add_argument("--caps", default="", help="comma-separated words to put in CAPITALS")
    p.add_argument("--font", type=Path, default=Path(__file__).parent / "fonts/coolvetica.otf")
    p.add_argument("--model", default="small", help="whisper model used without --srt")
    p.add_argument("-o", "--output", type=Path)
    a = p.parse_args()
    if not a.font.is_file():
        sys.exit(f"Font not found: {a.font}\nDownload Coolvetica from typodermicfonts.com and pass it with --font.")
    out = a.output or a.video.with_name(a.video.stem + "_captioned.mp4")
    if out.resolve() == a.video.resolve():
        sys.exit("The output would overwrite the input; choose another -o.")
    w, h = probe(a.video)
    caps = {c.strip().lower() for c in a.caps.split(",") if c.strip()}
    cues = group(read_srt(a.srt) if a.srt else transcribe(a.video, a.model), caps)
    if not cues:
        sys.exit("No words to caption.")
    if not a.srt:
        srt = a.video.with_name(a.video.stem + ".captions.srt")
        srt.write_text("\n".join(f"{i}\n{stamp(s)} --> {stamp(e)}\n{t}\n" for i, (s, e, t) in enumerate(cues, 1)),
                       encoding="utf-8")
        print(f"Captions saved to {srt}")
    top = round(h * (BASELINE_WIDE if w >= h else BASELINE_TALL) - min(w, h) * SIZE * 1.2)
    with tempfile.TemporaryDirectory() as tmp:
        write_strips(cues, w, h, a.font, Path(tmp))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(a.video), "-f", "concat", "-i", str(Path(tmp, "list.txt")),
                        "-filter_complex", f"[0:v][1:v]overlay=0:{top}:shortest=1,format=yuv420p[v]",
                        "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                        "-c:a", "copy", "-movflags", "+faststart", str(out)], check=True)
    print(f"Wrote {out} ({len(cues)} captions)")


if __name__ == "__main__":
    main()
