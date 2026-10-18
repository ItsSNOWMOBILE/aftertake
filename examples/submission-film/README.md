# Made in Aftertake — review cut 3

This is the editable 57-second review project: 22 cuts, 24 typography layers,
and 20 local Kokoro voice recordings. The old 116-second cut was rejected for
poor cutting and narration/title mismatch. This replacement is awaiting Jay's
review; it is not an approved contest submission.

The story follows one lighthouse shot through a painted cue, reference edit,
video transformation and camera move, then reveals its actual editing project.
Each narration beat owns its visual and caption. Scene length is derived from
the complete voice recording plus reading time. `storyboard.json` records the
spoken line, caption, shot numbers and exact voice/scene windows.

To open it in a fresh checkout:

```sh
pnpm install
python scripts/setup-film.py
pnpm demo
```

Keep the demo running. In another terminal, import the bundled media:

```sh
python scripts/import-film-project.py examples/submission-film/project.json
```

Open **Film assembly**, choose **Import film project**, and select `project.json`.
Use **Expand film editor** for a dedicated editing view. Cuts, zoom framing,
typography and sound remain editable. Press **Export film** for the final movie.
Bundled WAVs need no voice-model download. New narration optionally needs
`python scripts/setup-narration.py`.

`project.json` binds original media by SHA-256. Local IDs may differ; restoration
matches exact content. `sourceFiles` lists additional media, `narration.txt` is
the timed script, and `exported-project.json` retains the app's export receipt.
`beats.json` is the editable narration/hold plan used by
`scripts/prepare-submission-film.py`; the preparer caches matching local voices
or generates them through the app before measuring scene lengths. Its capture
pass must never be published with placeholders.

The cue and editor clips are actual browser captures, sampled with wall-clock
timestamps and encoded at 24 fps. The final reveal shows playback of this real
57-second project immediately before export. Other brief UI views are actual
stills with framing set inside Film. All final cuts, typography, voice synthesis
and export run in Aftertake. Generation waits are omitted.

Narration: Kokoro-82M v1.0, generic `af_heart`, 0.95 speed. See
`docs/models-narration.json` for Apache-2.0 provenance and pinned checksums.
Original Full HD coast footage: [Dean Diemert / Pexels](https://www.pexels.com/video/a-lighthouse-is-seen-from-above-on-the-coast-20730898/),
[Pexels License](https://www.pexels.com/license/). Qwen Image Edit and LTX-2.5
outputs retain their model terms. Aftertake UI/code: MIT; fonts: OFL. No
third-party soundtrack or actor research footage is included.

Generated image quality still needs work. Repairing the edit does not establish
that the model pipeline is ready for the competition. Jay retains the final
review and submission decision.
