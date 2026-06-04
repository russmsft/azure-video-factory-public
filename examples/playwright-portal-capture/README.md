# Playwright portal capture + PII redaction

End-to-end-ish capture pipeline for Azure portal walkthroughs:

1. **`capture.js`** — drives Playwright (headed, recorded) against a portal
   deep link and writes a raw `.webm`.
2. **`redact.py`** — extracts frames with ffmpeg, runs Tesseract OCR per
   frame, Gaussian-blurs any region matching a PII regex (subscription IDs,
   emails, guest UPNs, JWTs), and re-encodes to MP4.

> ⚠️ Redaction is **best-effort**. OCR misses words during scroll/fade.
> Every clip must be human-reviewed before publication.

## Prereqs

| Tool | Install (Windows) |
|------|-------------------|
| ffmpeg | `winget install Gyan.FFmpeg` |
| Tesseract OCR | `winget install UB-Mannheim.TesseractOCR` |
| Python deps | `pip install -r requirements.txt` |
| Node deps (capture only) | `npm i playwright && npx playwright install chromium` |

`redact.py` auto-detects the Windows Tesseract install at
`C:\Program Files\Tesseract-OCR\tesseract.exe`. On macOS/Linux it relies on
`tesseract` being on `PATH`.

## Try it without recording a real portal session

```powershell
python make_test_image.py --out test_fixture.png
python redact.py --image test_fixture.png --out test_fixture.redacted.png
```

You should see a message like `Redacted 6 region(s).` and the resulting
PNG will have the subscription ID, email, and guest UPN blurred while
benign text is left intact. Reference output is checked into the repo as
`test_fixture.redacted.png`.

## Redact a real capture

```powershell
$env:AZURE_PORTAL_URL = "https://portal.azure.com/#@tenant/resource/..."
node capture.js --out captures\step-01.webm
python redact.py --in captures\step-01.webm --out captures\step-01.redacted.mp4
```

Then watch `step-01.redacted.mp4` end-to-end before adding it to a render.
