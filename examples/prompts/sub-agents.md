# Sub-agent prompt templates

Each template assumes the orchestrator has already produced a `plan.md` with
the brief, audience, length, and key points.

---

## script-and-voice

> Write narration for the video described in `plan.md`. Style: conversational,
> opinionated, practical — first person, short sentences, no marketing fluff.
> Insert SSML for any term listed in `examples/ssml/pronunciations.xml`.
> Output to `script/<slug>.md`. Then call Azure Speech to render
> `audio/<slug>.wav` using the voice from `versions.lock`.

## diagrams

> Use the draw.io MCP server to produce a diagram that illustrates the
> architecture described in `plan.md`. Constraints: no overlapping boxes, no
> text clipping, max 9 nodes per diagram (split into multiple if needed).
> Save the source as `diagrams/<slug>.drawio` and export PNG at 2x scale to
> `diagrams/<slug>.png`. Run the overlap checker and iterate until it passes.

## azure-portal-lab

> Deploy the minimum resources needed to demonstrate the scenario in
> `plan.md` into a fresh resource group prefixed `vf-demo-`. Use the Azure
> MCP server. Then drive Playwright to capture the portal walkthrough listed
> in `plan.md` as `captures/<slug>/<step>.webm`. Run the PII redaction pass.
> **Flag every clip for human review** — do not mark this step done
> autonomously.

## research-and-validation

> For every factual claim in `script/<slug>.md`, find a citation from
> Microsoft Learn, the current Azure pricing pages, or a community post
> published within the last 12 months. Emit `script/<slug>.citations.md`.
> Flag any claim you cannot substantiate with `TODO(reviewer):` so the human
> sees it.
