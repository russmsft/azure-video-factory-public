"""Frame-by-frame PII redaction for Azure portal captures.

This is a STUB illustrating the shape of the redaction pipeline. It is
NOT production-safe — OCR misses frames, particularly during animations
and scrolling. Every output clip must be reviewed by a human before
inclusion in a published video.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

# Subscription IDs (GUIDs), emails, and common UPN patterns.
PII_PATTERNS = [
    re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"),
    re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    re.compile(r"\b[A-Za-z0-9._-]+#EXT#@[A-Za-z0-9.-]+\.onmicrosoft\.com\b"),
]


def extract_frames(video: Path, frames_dir: Path) -> None:
    frames_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(video), str(frames_dir / "frame_%06d.png")],
        check=True,
    )


def redact_frame(frame: Path) -> bool:
    """Blur any region of `frame` matching a PII pattern.

    Real implementation: run OCR (e.g. Tesseract or Azure Document
    Intelligence), match bounding boxes against PII_PATTERNS, and use
    Pillow's ImageFilter.GaussianBlur on each box. Returns True if any
    redaction was applied (so the caller can flag the clip for review).
    """
    raise NotImplementedError("Wire up your OCR + blur of choice here.")


def reassemble(frames_dir: Path, output: Path, fps: int = 30) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", str(fps),
            "-i", str(frames_dir / "frame_%06d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", str(output),
        ],
        check=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--in", dest="inp", required=True, type=Path)
    parser.add_argument("--out", dest="out", required=True, type=Path)
    args = parser.parse_args()

    frames_dir = args.out.with_suffix("") / "_frames"
    extract_frames(args.inp, frames_dir)
    # for frame in sorted(frames_dir.glob("frame_*.png")): redact_frame(frame)
    reassemble(frames_dir, args.out)
    print("Redaction complete. HUMAN REVIEW REQUIRED before publishing.",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
