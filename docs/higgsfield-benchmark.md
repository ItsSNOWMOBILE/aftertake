# Higgsfield replacement benchmark

Reviewed October 17, 2026. The product goal is an open replacement for useful
Higgsfield workflows. Competition readiness and full feature parity are
different milestones. A control is counted as implemented only when it changes
the executed workflow; generative quality still needs visual review.

**Current answer: full Higgsfield feature parity has not been achieved.**
Aftertake currently implements a subset of the editing, motion and cinema
workflows. Its open-weight implementation and its demonstrated output quality
must be assessed separately. The public hosted trial also has fewer capabilities
than the local studio: it reviews recorded outputs and exports settings, while
new generation, media import, narration and film export require the local app.

## Whole-suite inventory

Checked against the [official product catalog](https://higgsfield.ai/Apps),
[current homepage](https://higgsfield.ai/),
[Cinema Studio guide](https://higgsfield.ai/blog/cinema-studio-4-0),
[AI Influencer guide](https://higgsfield.ai/blog/new-ai-influencer) and
[official API catalog](https://open.higgsfield.ai/models/higgsfield/cinema-studio/4.0/playground).
This is a coverage inventory, not a claim that every option or private backend
behavior has been inspected.

| Feature family | Aftertake status |
| --- | --- |
| Local image editing with a subject reference | Implemented with Qwen; broader identity consistency needs evaluation |
| Standalone text-to-image studio and broad model selector | Missing |
| Painted video edits / object replacement | Implemented; broad identity replacement remains partial |
| Motion transfer | Implemented with Wan; live-action/facial quality remains partial |
| Reference-to-video and first/last-frame generation | Implemented; soft endpoint constraints |
| Standalone text-to-video | Missing |
| Camera, lens, lighting and grade direction | Partial: five moves, four lens characters, five lighting choices, four grades; experimental track guidance |
| Full film-stock/camera/lens catalogs and multi-shot cinematic direction | Missing / partial compared with the existing small look library |
| Soul ID / persistent character identity across projects and scenes | Missing |
| AI Influencer structured character builder | Missing |
| Broad effects/preset marketplace | Partial: nine bundled reviewed recipes, plus new local cinematic studies |
| Ads Studio and Marketing Studio | Missing |
| Canvas, workflow chaining and team collaboration | Missing |
| Dedicated 3D Jutsu workflows | Missing |
| Dedicated upscaling/restoration delivery workflow | Missing |
| Bulk variations, batch grids and collections | Missing |
| Long continuous generation and native 1080p/4K delivery | Missing; current finished generation is short and film export is 720p |
| Film cuts, imported footage/stills, typography and voiceover | Implemented locally; 48 cuts, timed type, generic local Kokoro voices and editable projects |
| Full character/avatar audio performance workflows | Missing; local narration and audio mixing alone do not establish this capability |
| Managed cloud rendering, accounts, billing, shared projects and public generation API | Missing; current hosted site reviews recorded examples |

The latest narrated review draft was cut, titled, voiced and exported through
Aftertake itself. It is 116 seconds with 22 cuts, 24 title layers and nine voice
clips. This demonstrates the local film workflow, not full suite parity.

## What was observed

Higgsfield's public [Genjutsu page](https://higgsfield.ai/genjutsu) distinguishes
whole-scene motion transfer from selected-element replacement with references.
The public page and its guide give different reference-image limits, so this
benchmark does not assume either number is a stable backend contract.

The live [Cinema Studio](https://higgsfield.ai/generate) was inspected while
signed out. Its own read-only WebMCP options exposed camera look, lens
character, lighting, palette, genre, era and pacing, plus start/end references,
aspect ratio and duration. Options differed from older screenshots. The
[October camera guide](https://higgsfield.ai/blog/ai-video-camera-control)
provides additional context about prompt-driven movement. These are product
observations, not evidence of access to the server implementation.

The [apps catalog](https://higgsfield.ai/apps) and
[effects collection](https://higgsfield.ai/collection/effects) make discovery
and repeatable starting points a major part of the experience.

## Coverage and gaps

| User job | Aftertake implementation | Remaining gap |
| --- | --- | --- |
| Change a selected part of footage | Native inpainting, paint/erase, temporal fades, source-preserving composite, optional edited-first-frame conditioning in both stages | Prompt following and edge quality vary; arbitrary identity replacement is not established |
| Prepare a new appearance inside the studio | Local Qwen-Image-Edit-2511 frame editor, optional subject image, seed, fast/detail modes, explicit review and selection, PNG and actual graph export | Single-image and two-image native tests passed on the forest; broader scene quality and arbitrary identity consistency remain under evaluation |
| Reuse motion with a new character and scene | Wan Animate 2 distilled with separate driving-video and appearance conditions; adjustable motion strength; whole-frame or painted/timed output; source sound and content-bound recipes | Controlled original-character pilots passed, including a mirrored-driver control. Stronger guidance increases the head turn in one live-action crop but exaggerates an edge gesture. Facial action and general identity fidelity need broader evaluation |
| Animate a reference or connect two images | LTX-2.5 first-frame conditioning; optional ending image, upload/select/inspect or create with local Qwen; hash-bound recipe sharing; first/last guides with optional motion tracks | Real draft and finish transitions checked on the forest scene. Endpoints are soft constraints; broader scene and transition quality remain under evaluation |
| Direct camera and look | Five movement suggestions, four lens characters, five lighting options; inspectable prompt; four output grades; optional motion-track conditioning | Prompt-only direction is unreliable. Guided pullback and static framing passed visual checks on one room; broader scene coverage and 3D camera reconstruction remain open |
| Keep a film look across sources | Named local look library, built-in looks, settings preserved in recipes and MP4 metadata | No multi-user collaboration or identity lock |
| Start from an effect | Searchable library of nine reviewed effects, camera and motion recipes with actual source/result previews; inspect/import recorded takes or apply direction to your source and cue | More varied scenes and effects needed |
| Iterate and remix | Durable takes, source/result/compare, seeds, editable recipes, exact executed graph export | Batch variation grid and collections needed |
| Finish a longer film | Trim and join up to 48 takes, imported videos or stills; timed typography, local narration, audio mixing and optional normalization; three 720p canvas shapes; hash-bound version-2 editable project | Longer continuous generation, advanced transitions and native 1080p delivery remain open |

The frame-animation path loads the same public LTX-2.5 backbone, text encoder
and VAE as masked editing, with **no inpainting adapter**. Camera and look
settings are compiled into the actual text encoder input; color grading is
also applied after generation. There are no partner
inference nodes or closed model calls in this path.

## Open-source references

- [Open Generative AI](https://github.com/Anil-matcha/Open-Generative-AI)
  (MIT): useful reference for separate creation surfaces and exposed camera
  modifiers. Its advertised model count includes API integrations; that is not
  a substitute for a locally executed open-weight workflow.
- [Sonder Editor](https://github.com/SonderSaid/ComfyUI-Sonder-Editor)
  (GPL-3.0): reference for scenes, staged rendering and take management.
- [Montagen](https://github.com/MontagenAI/ComfyUI-Montagen)
  (AGPL-3.0): reference for node-controlled timeline composition.

These projects were reviewed for interaction and architecture ideas. No code
or assets from them are incorporated in Aftertake at this milestone.

## REA investigation

[REA](https://github.com/morluto/rea) 6.5.0 (MIT) was run as a local CLI on two
public Higgsfield JavaScript files observed in the browser. Static parsing
completed: 203,090 text bytes, 48,363 AST nodes visited, no parse failures.
The local Evidence ID is
`ev_b0bb5b3bbe6eb33c85ab4e91e88badc4127fc3ca6fdf248f210f8eb021cc459c`.

The evidence is partial: dynamic imports and server behavior are outside that
two-file scope. No downloaded JavaScript was executed. REA was not registered
as an MCP server, and no user credentials or private account data were read.
Downloaded proprietary bundles stay in ignored local research storage.

## Next replacement milestones

1. Expand motion-transfer testing across natural footage, body proportions,
   camera movement and facial action. The new Wan Animate 2 mode has passed
   controlled original-animation pilots; arbitrary human identity and general
   motion fidelity remain unestablished.

The separate **Transfer motion** mode now combines a driving video with an
appearance image through the native Wan Animate 2 distilled workflow. It can
generate the whole frame or use Aftertake's painted/timed composite. A matched
pair of controlled pilots used the same appearance, seed and neutral prompts;
mirroring only the driver changed which arm waved. This supplies an actual
video-driven capability alongside the earlier LTX edited-first-frame path.

The [current official inpainting guide](https://docs.ltx.io/open-source-model/feature-guides/editing-effects/in-outpainting)
supports an edited first frame as an object-replacement aid. Draft and finish
pilots passed, followed by a real finished app render. The product now supports
uploading/selecting this reference, exporting the starting frame, and preserving
its hash through recipe sharing. The sixth bundled case contains both images
and its actual workflow. This does not establish arbitrary identity replacement.
The separate
[Ingredients adapter](https://huggingface.co/Lightricks/LTX-2.3-22b-IC-LoRA-Ingredients)
targets LTX-2.3 reference sheets and has a separate publisher access gate; it
has not been downloaded or represented as an installed capability.

First-frame animation, saved film looks and guided framing have completed real
SDK renders. The film desk now trims and orders up to 48 takes or imported media,
adds timed type and voiceover, exports 720p MP4s and saves a hash-bound editable
project. Upright phone-video handling and trimmed source sound also passed a
native masked-edit render on the local RTX 5080.
