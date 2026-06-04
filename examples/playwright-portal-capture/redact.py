"""Frame-by-frame PII redaction for Azure portal captures.

Pipeline:
    video -> ffmpeg -> PNG frames -> Tesseract OCR -> match PII regex ->
    PIL GaussianBlur on each matched bounding box -> ffmpeg -> redacted MP4

This implementation is functional but still NOT production-safe:
    * OCR misses words during scroll and fade animations.
    * Tooltips that flash for a single frame may slip through.
    * Custom fonts and small UI text reduce OCR accuracy.

Every output clip MUST be reviewed by a human before publication.

Usage:
    # Redact a single frame (useful for debugging):
    python redact.py --image input.png --out redacted.png

    # Redact a full video:
    python redact.py --in input.webm --out redacted.mp4
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageFilter

import pytesseract

# Common location of the Tesseract binary on Windows when installed via winget.
_DEFAULT_TESSERACT_WIN = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.name == "nt" and Path(_DEFAULT_TESSERACT_WIN).exists():
    pytesseract.pytesseract.tesseract_cmd = _DEFAULT_TESSERACT_WIN


# Subscription IDs / tenant IDs (GUIDs), emails, guest UPNs, and bearer tokens.
PII_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"),
    re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    re.compile(r"\b[A-Za-z0-9._-]+#EXT#@[A-Za-z0-9.-]+\.onmicrosoft\.com\b"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\b"),  # JWTs
]


@dataclass(frozen=True)
class Box:
    left: int
    top: int
    width: int
    height: int

    def pad(self, px: int, max_w: int, max_h: int) -> "Box":
        l = max(0, self.left - px)
        t = max(0, self.top - px)
        r = min(max_w, self.left + self.width + px)
        b = min(max_h, self.top + self.height + px)
        return Box(l, t, r - l, b - t)


def _matches_pii(text: str) -> bool:
    return any(p.search(text) for p in PII_PATTERNS)


def _find_pii_boxes(image: Image.Image) -> list[Box]:
    """Run OCR on the image and return bounding boxes of words matching PII patterns.

    Tesseract returns word-level boxes. We also join consecutive words on the
    same line and re-test, which catches GUIDs that OCR splits across spaces.
    """
    data = pytesseract.image_to_data(
        image, output_type=pytesseract.Output.DICT
    )
    boxes: list[Box] = []
    n = len(data["text"])

    # Pass 1: per-word match.
    for i in range(n):
        text = (data["text"][i] or "").strip()
        if not text:
            continue
        if _matches_pii(text):
            boxes.append(
                Box(
                    int(data["left"][i]),
                    int(data["top"][i]),
                    int(data["width"][i]),
                    int(data["height"][i]),
                )
            )

    # Pass 2: join words on the same (block, par, line) and re-test.
    from collections import defaultdict

    line_words: dict[tuple[int, int, int], list[int]] = defaultdict(list)
    for i in range(n):
        if not (data["text"][i] or "").strip():
            continue
        key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        line_words[key].append(i)

    for indices in line_words.values():
        joined = "".join((data["text"][i] or "").strip() for i in indices)
        if _matches_pii(joined):
            lefts = [int(data["left"][i]) for i in indices]
            tops = [int(data["top"][i]) for i in indices]
            rights = [int(data["left"][i]) + int(data["width"][i]) for i in indices]
            bottoms = [int(data["top"][i]) + int(data["height"][i]) for i in indices]
            boxes.append(
                Box(min(lefts), min(tops), max(rights) - min(lefts), max(bottoms) - min(tops))
            )

    return boxes


def redact_image(image: Image.Image, blur_radius: int = 18, pad: int = 4) -> tuple[Image.Image, int]:
    """Return a copy of `image` with PII regions blurred. Also returns the redaction count."""
    boxes = _find_pii_boxes(image)
    if not boxes:
        return image.copy(), 0

    out = image.copy()
    for box in boxes:
        padded = box.pad(pad, out.width, out.height)
        region = out.crop(
            (padded.left, padded.top, padded.left + padded.width, padded.top + padded.height)
        )
        blurred = region.filter(ImageFilter.GaussianBlur(radius=blur_radius))
        out.paste(blurred, (padded.left, padded.top))
    return out, len(boxes)


def _require(binary: str) -> None:
    if shutil.which(binary) is None:
        raise SystemExit(
            f"Required executable '{binary}' not found on PATH. "
            "Install it and re-run."
        )


def _redact_video(in_path: Path, out_path: Path, fps: int = 30) -> int:
    _require("ffmpeg")
    total_redactions = 0
    with tempfile.TemporaryDirectory() as tmp:
        frames_dir = Path(tmp) / "frames"
        redacted_dir = Path(tmp) / "redacted"
        frames_dir.mkdir()
        redacted_dir.mkdir()

        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(in_path),
             str(frames_dir / "f_%06d.png")],
            check=True,
        )

        frames = sorted(frames_dir.glob("f_*.png"))
        if not frames:
            raise SystemExit(f"ffmpeg produced no frames from {in_path}.")

        for idx, frame_path in enumerate(frames, start=1):
            with Image.open(frame_path) as img:
                redacted, count = redact_image(img.convert("RGB"))
            redacted.save(redacted_dir / frame_path.name)
            total_redactions += count
            if idx % 30 == 0 or idx == len(frames):
                print(f"  redacted {idx}/{len(frames)} frames "
                      f"({total_redactions} regions blurred so far)", file=sys.stderr)

        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error",
             "-framerate", str(fps),
             "-i", str(redacted_dir / "f_%06d.png"),
             "-c:v", "libx264", "-pix_fmt", "yuv420p",
             str(out_path)],
            check=True,
        )

    return total_redactions


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--image", type=Path, help="Redact a single image (PNG/JPEG).")
    g.add_argument("--in", dest="video_in", type=Path, help="Input video file.")
    parser.add_argument("--out", type=Path, required=True, help="Output file path.")
    parser.add_argument("--fps", type=int, default=30, help="Output FPS (video mode only).")
    parser.add_argument("--blur", type=int, default=18, help="Gaussian blur radius.")
    args = parser.parse_args()

    if args.image is not None:
        with Image.open(args.image) as img:
            redacted, count = redact_image(img.convert("RGB"), blur_radius=args.blur)
        redacted.save(args.out)
        print(f"Redacted {count} region(s). Wrote {args.out}.", file=sys.stderr)
    else:
        count = _redact_video(args.video_in, args.out, fps=args.fps)
        print(f"Done. {count} region(s) blurred across all frames.", file=sys.stderr)
        print(f"Wrote {args.out}.", file=sys.stderr)

    print("HUMAN REVIEW REQUIRED before publishing.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
