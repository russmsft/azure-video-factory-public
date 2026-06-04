# Copilot CLI Instructions — Azure Video Factory

These instructions configure GitHub Copilot CLI as the **orchestrator** for the
video production pipeline described in the repo README. The orchestrator's job
is to plan a video from a one-line idea, then fan out work to specialised
sub-agents and stitch the results together with Remotion.

## Sub-agent fan-out pattern

Given a video brief, spawn the following sub-agents **in parallel** wherever
their inputs are independent:

1. **script-and-voice**
   - Input: brief, target length, audience.
   - Output: `script/<slug>.md` (natural-speaking-style narration with SSML
     pronunciation hints for tricky terms — e.g. `<phoneme alphabet="ipa"
     ph="ˈæʒər">Azure</phoneme>`, `<say-as interpret-as="characters">CNAME</say-as>`).
   - Then call Azure Speech (Custom Neural Voice or `en-US-Andrew:DragonHDLatestNeural`)
     to render `audio/<slug>.wav`.

2. **diagrams**
   - Use the draw.io MCP server to author `diagrams/<slug>.drawio`.
   - Export to `diagrams/<slug>.png` at 2x scale.
   - Run the layout-sanity check and iterate until no overlaps are reported.
     Diagrams **always** require a human review pass before publish.

3. **azure-portal-lab**
   - Deploy real resources via the Azure MCP server into a short-lived RG
     prefixed `vf-demo-`.
   - Capture portal footage with Playwright in headed-then-recorded mode.
   - Run the PII redaction pass (subscription IDs, tenant IDs, emails, user
     principal names). **Treat redaction as best-effort** — every captured
     clip must be reviewed by a human before render.

4. **research-and-validation**
   - Cross-reference every factual claim in the script against:
     - Microsoft Learn (use the `microsoft-learn` MCP tools)
     - Current Azure pricing pages
     - Recent community posts (≤ 12 months old)
   - Emit `script/<slug>.citations.md` and flag unverifiable claims for the
     human reviewer.

After all four agents complete, the orchestrator assembles a Remotion
composition under `remotion/src/<slug>/` and renders to `renders/<slug>.mp4`.

## Quality gates (must pass before "done")

- Whisper transcription of the final audio matches the script ≥ 98%.
- No PII visible in any extracted frame (sample 1 frame per second).
- All diagrams have been opened and visually reviewed by a human.
- Citations file has zero unresolved `TODO` markers.

## Version pinning

Pin tool versions in `versions.lock` and reference that file in any prompt
that depends on external behaviour (Remotion APIs, MCP server schemas, voice
model IDs). AI pipelines drift fast — pin everything you can.
