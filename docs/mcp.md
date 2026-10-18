# Local agent editing

Aftertake exposes its real local film workflow through a stdio MCP server.
An MCP client chooses the edit using the user's brief and selected assets.
The server supplies media inspection, measured local narration, a persistent
beat plan, native export and decoded review frames. It contains no LLM and
requires no hosted inference service. This is an editing interface for existing
footage and finished takes; video-generation tools are not exposed yet.

## Start the studio

Install the repository's Node dependencies, then the small CPU film runtime and
optional local voice runtime:

```sh
pnpm install
python scripts/setup-film.py
python scripts/setup-narration.py
pnpm demo
```

The film runtime includes pinned PyAV, Pillow, NumPy and bundled FFmpeg. It
does not download video models. Narration uses the separately pinned Kokoro
weights and CPU runtime. ComfyUI is needed to generate new images or video,
while editing existing media and voicing this workflow run on the CPU.

Start the MCP process separately. It communicates over stdin/stdout and does
not open a public server:

```sh
pnpm mcp --url http://127.0.0.1:4310 --media-root /absolute/path/to/your/footage
```

For a client configuration, invoke Node directly so package-manager banners
cannot enter the protocol stream. Replace the paths and keep forward slashes
on Windows too:

```json
{
  "mcpServers": {
    "aftertake": {
      "command": "node",
      "args": [
        "/absolute/path/to/aftertake/node_modules/tsx/dist/cli.mjs",
        "/absolute/path/to/aftertake/server/mcp.ts",
        "--url", "http://127.0.0.1:4310",
        "--media-root", "/absolute/path/to/your/footage"
      ]
    }
  }
}
```

An existing engine Python is preferred; the CPU film environment is the
fallback. Override it with `--python /absolute/path/to/python` when needed.
`--state-dir` changes where persistent plans and derived review frames live.
Plans are separated by studio URL. Imports stay inside the configured media
root, including resolved symbolic links; remote media URLs are not accepted.

## Tools

| Tool | Actual behavior |
| --- | --- |
| `aftertake_editing_guide` | Describes the workflow, constraints and current plan schema. |
| `aftertake_workspace` | Lists imported film pictures/voices, completed takes and exports with IDs and hashes. |
| `aftertake_import_media` | Imports a selected local video, still or audio file; identical verified bytes are reused. |
| `aftertake_inspect_picture` | Returns decoded source or take frames at requested times before choosing trims. |
| `aftertake_voice` | Generates local Kokoro narration or rejoins an exact cached script, voice and speed. |
| `aftertake_save_plan` | Checks source hashes, measured speech and picture coverage; saves a portable editable project and timing ledger. |
| `aftertake_export_plan` | Exports through the native Film renderer using a persistent idempotency key. |
| `aftertake_plan_status` | Rejoins the recorded plan and reads actual native export states after client reconnection. |
| `aftertake_review_film` | Returns decoded export frames, timestamps, sample audio diagnostics and embedded-project verification. |

Saved projects carry the voice script, model receipts and any word timings
alongside the audio hash. On import, verified audio regains its supplied receipt;
an imported receipt is identified in the UI. Exact requests reuse those WAVs
without a narration runtime. Timed voices can also supply plain typography.
Saving an older MCP plan enriches its portable voice receipts while preserving
the existing edit, layer IDs and export key. It does not start a new render.

Suggested brief: “Use these coffee clips to make a short vertical concept ad.
Inspect the useful action first. Voice three short lines locally, match each
caption to its line, and leave every cut editable. Show me the export for review.”

The agent should inspect media first, generate speech before finalizing trims,
save the paired beats, then export. Each picture and voice is bound by its
actual SHA-256. A beat cannot silently stretch or loop its picture, truncate
speech, or overlap narration across a dissolve. Captions default to the actual
synthetic voice script. Long lines need additional footage or shorter wording.

The consumer **Make a narrated cut** panel uses this same beat compiler. It
measures one voice per selected picture, prepares matched trims and titles,
and stages the result in the main viewer before applying it. Agent plans can
also set optional title `style`, `position` and `captionTail`; the latter bounds
the caption after the full voice ends. Existing plans retain their defaults.
The actual 20-second marketing walkthrough is in
`examples/narrated-cut/workflow-project.json`, with its UI recordings and voices.

For speech-following typography, request `aftertake_voice` with
`timedWords: true`, then use `animation: "spoken"` in that voice's plan beat.
The compiler derives short phrases from its validated model word timings and
requires the caption to match the voice text. These are duration estimates from
Kokoro, with manual word adjustment available in the native Film editor. No
extra alignment model is needed. Missing or mismatched timings reject the plan
with a clean-caption alternative.

The returned `.project.json` imports into **Film assembly → Import film
project** in the matching workspace. It retains editable cuts, dissolves,
typography and whole voice clips. Repeating the same reviewed plan finds the
same plan identity. A changed beat creates a different plan; existing picture
and voice assets remain reusable.

## Recovery and review

An export's `planId` and `attempt` determine its native idempotency key. Repeat
that request to rejoin the job. A different edit cannot reuse the same key.
Increment `attempt` only after the previous native export is observed as
failed. A client timeout does not prove failure. Client reconnection was
tested during actual export; this is not a claim that an interrupted server
resumes an external FFmpeg process.

Review source/result timing, framing, subject boundaries and all captions;
listen to the full film. Decoded timestamps, sample peaks and selected frames
do not certify creative quality. The MCP exposes no social-publishing or
competition-submission action.

## Recorded proof

`examples/agent-edit/` contains a real 6.5-second, 720 × 1280 / 24 fps native
export, three original local voice clips, source-bound plan, editable project,
timing ledger and decoded review frames. Licensed Michael Burrows / Pexels
footage is reused from `examples/social-ad/media/`; this is a fictional coffee
concept, not generated footage or an actual commercial offer.

Actual official MCP SDK 2.3.1 clients discovered the tools, rejected an
insufficient picture interval, reused exact imported media and narration,
saved a stable plan, rejoined one export rather than duplicating it, and
reconnected to the persisted plan. The project also imported into the actual
Film editor with all three picture, title and sound tracks. Per-line ASR and
whole-recording correlations were checked separately. A second complete run
used a freshly installed CPU film runtime with unavailable Comfy endpoints.
See `docs/agent-edit-evidence.json` for the measured scope.

The server uses the official [MCP TypeScript SDK](https://github.com/modelcontextprotocol/typescript-sdk)
v2 packages, pinned in `pnpm-lock.yaml`; their Apache-2.0 and retained MIT
license terms remain applicable. No Higgsfield code or skill was installed
or executed. Its public editing-contract patterns were reference material.
