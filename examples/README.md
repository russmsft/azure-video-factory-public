# Examples

Minimal scaffolding to make the "Want to Try This?" section in the root README
actually reproducible. Each subfolder is intentionally tiny — enough to show
the shape of the integration, not a full production setup.

| Folder | What it shows |
|--------|---------------|
| `remotion-skeleton/` | A Remotion composition that overlays a title on a diagram PNG and burns in a WAV narration. |
| `prompts/` | The orchestrator prompt and per-sub-agent prompt templates referenced by `.github/copilot-instructions.md`. |
| `ssml/` | SSML snippets for the technical pronunciations that the stock voices get wrong (Azure, CNAME, vNet, ExpressRoute, etc.). |
| `playwright-portal-capture/` | A minimal Playwright script that signs in to the Azure portal, navigates a deep link, and records a `.webm` clip — with a stub for the PII redaction post-process. |

> ⚠️ These are **starting points**, not finished products. Expect to adapt
> them. The interesting bits are the prompt structure and the redaction
> pipeline shape, not the boilerplate.
