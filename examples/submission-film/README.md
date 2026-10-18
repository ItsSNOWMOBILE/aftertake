# Made in Aftertake

This is the editable 116-second competition-demo review project. It contains 25 cuts,
25 timed typography layers and nine narration clips. Pictures are actual app
captures, original procedural material or the credited results in the example
library. The local Film editor performs the final cuts, titles, audio mix and
MP4 export. Generation waits are omitted.

To open it in a fresh checkout:

```sh
pnpm install
python scripts/setup-film.py
pnpm demo
```

Keep the demo running. In another terminal, import its media:

```sh
python scripts/import-film-project.py examples/submission-film/project.json
```

Open the local studio, find **Film assembly**, choose **Import film project**,
and select `project.json` from this directory. Edit cuts, typography or sound,
then press **Export film**. The bundled WAVs need no voice-model download.
To generate a new voiceover, optionally run `python scripts/setup-narration.py`.

`project.json` binds sources by SHA-256. Local IDs can differ; the importer
matches exact media bytes. `sourceFiles` records the files needed in addition
to the bundled finished takes. `narration.txt` holds the timed script;
the voice clips retain their original local generation receipts in the project.
The export's raw editable manifest is retained as `exported-project.json`.

The reveal capture shows this project's real timeline and layer/voice counts.
It records the editing state immediately before the final export; it is an
ordinary finite screen capture, rather than a fabricated editor image.

Generic synthetic narration: local Kokoro-82M v1.0, preset `af_heart`.
See `docs/models-narration.json` for model checksums and Apache-2.0 provenance.
Pexels source footage: Dean Diemert (coast), Florian Delée (mountains),
Curtis Adams (room) and Mikhail Nilov (forest). Their source
URLs and license are in `examples/manifest.json` and `docs/media-attribution.md`.
Aftertake UI, procedural robot and project code: MIT. Generated imagery retains
its model terms. No actor research footage or third-party soundtrack is included.

The exported review copy is `docs/assets/aftertake-demo.mp4`: 2,784 frames at
1280 × 720 / 24 fps, with normalized stereo audio (measured −16.15 LUFS and
−1.49 dBTP). Its embedded project matches `exported-project.json`'s editing
fields. The closing reveal shows this same project's real editor. This is a
review artifact; Jay will submit the competition entry personally.
