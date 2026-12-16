---
name: cut-to-music
description: Create and revise cinematic music videos, fan edits and beat-synced montages from supplied footage and music. Use for lyric-driven storytelling, cutting action to transients, film dialogue over instrumentals, fixing unnatural speed ramps or abrupt audio returns, and picture-locked remixes.
---

# Cut to Music

Deliver a playable edit when media is available. Preserve originals and version outputs. Keep footage, music, stems, transcripts and project-specific data private unless the user requests sharing. Work in a project folder outside this skill.

1. Identify the intended duration, format and previous cut. For audio-only revisions lock picture immediately. Ask for missing essential media only after checking the accessible files. Probe each upload with ffprobe, including older compilations. Judge individual shots at delivery size and flag upscales.
2. Read [the playbook](references/playbook.md) for the editorial passes, musical mapping, motion checks, effects and listening tests. Use video understanding to review each candidate with sound. Index action frames, reactions, source handles, gaze and dialogue. Mark source cuts inside compilations. Inspect actual motion for repeated frames.
3. Analyze music in parallel with indexing when practical. Use existing stems or separate with Demucs or Spleeter when available. Run scripts/pulse.py on the drums or song. Confirm a grid by ear. Align supplied lyrics against isolated vocals with a forced aligner if available. Label estimated timings. Never report a transcript or listening check you did not perform.
4. Write one sentence about how the film answers the song. Give a recurring object or gesture a different consequence on its second appearance. Choose the ending first. For multiple versions vary the premise or point of view. Give each salient beat a cut, movement, sound or deliberate hold.
5. Build one output clock. See [the tool guide](references/tools.md) for a JSON example, timing rules and setup. Use scripts/cut.py for a straight-cut conform and dialogue mix or a custom timeline for complex work. Use scripts/cadence_guard.py to check each moving layer. Slip or shorten the shot when handles run out. Never compress a stride to make a beat.
6. Keep a continuous musical bed beneath most dialogue. Lower the singer first, use a J-cut or L-cut, and shape the return over the preceding beat. Reserve true silence for a specific dramatic purpose. With only a master, try separation and disclose bleed. For a locked picture, remux the revised mix with video stream copy and verify the video stream hashes.
7. Review the dry cut before applying effects. If footage-effects is available, use selected presets keyed to the local action frame. Watch the densest passage muted and listen through each dialogue return. Fix stray frames, rapid brightness reversals, awkward gestures and competing voices. Check duration, full decode, loudness and sync on the export. State limitations and deliver the media with useful timecodes.
