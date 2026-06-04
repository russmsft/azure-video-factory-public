"""Create a synthetic test image containing fake PII to validate redact.py.

Generates an image that mimics an Azure-portal-style panel with a fake
subscription ID, email, and guest UPN. Run redact.py against the output
to verify the OCR + blur pipeline actually catches them.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SAMPLES = [
    ("Subscription ID:", "11111111-2222-3333-4444-555555555555"),
    ("Account:",         "demo.user@contoso.com"),
    ("Guest UPN:",       "external_user#EXT#@contoso.onmicrosoft.com"),
    ("Non-PII text:",    "Resource group: vf-demo-rg"),
]


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in (
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def build_image(out: Path) -> None:
    img = Image.new("RGB", (1280, 480), (24, 32, 56))
    draw = ImageDraw.Draw(img)
    label_font = _font(22)
    value_font = _font(26)

    draw.text((40, 24), "Azure Portal — Subscription Details (TEST FIXTURE)",
              fill=(255, 255, 255), font=_font(28))

    y = 90
    for label, value in SAMPLES:
        draw.text((60, y), label, fill=(180, 200, 240), font=label_font)
        draw.text((360, y - 2), value, fill=(255, 255, 255), font=value_font)
        y += 70

    img.save(out)
    print(f"Wrote test fixture: {out}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("test_fixture.png"))
    args = parser.parse_args()
    build_image(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
