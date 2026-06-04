# Examples

Minimal scaffolding to make the "Want to Try This?" section in the root README
actually reproducible. Each subfolder is intentionally tiny — enough to show
the shape of the integration, not a full production setup.

| Folder | What it shows |
|--------|---------------|
| `remotion-skeleton/` | A **working** Remotion composition that overlays a title on a diagram PNG and burns in a WAV narration. Runs end-to-end with one `npm install` + `npm run build`. Output is also checked in as `/renders/examples-demo.mp4`. |
| `prompts/` | The orchestrator prompt and per-sub-agent prompt templates referenced by `.github/copilot-instructions.md`. |
| `ssml/` | SSML snippets for the technical pronunciations that the stock voices get wrong (Azure, CNAME, vNet, ExpressRoute, etc.). |
| `playwright-portal-capture/` | A Playwright capture script **plus a working `redact.py`** (Tesseract OCR + Pillow Gaussian blur). Includes `make_test_image.py` and a checked-in reference `test_fixture.redacted.png` so you can validate the redaction pipeline without recording a real portal session. |

## Quick verification

```powershell
# Render demo MP4 (~30s end-to-end after first install):
cd remotion-skeleton; npm install; npm run build

# Validate the PII redaction pipeline against a synthetic fixture:
cd ..\playwright-portal-capture
pip install -r requirements.txt
python make_test_image.py --out test_fixture.png
python redact.py --image test_fixture.png --out test_fixture.redacted.png
```

> ⚠️ These are **starting points**, not finished products. Expect to adapt
> them. The interesting bits are the prompt structure and the redaction
> pipeline shape, not the boilerplate.
