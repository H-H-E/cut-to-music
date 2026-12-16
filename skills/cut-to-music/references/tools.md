# Local tools

Use Python 3.10+, NumPy, SciPy and FFmpeg with ffprobe, libx264 and AAC. Only spectrum plotting needs Matplotlib. Run commands from the skill folder, using absolute project paths as needed.

| Command | Result |
|---|---|
| `python scripts/pulse.py drums.wav analysis` | A PNG spectrogram and CSV of candidate attacks on the source clock. |
| `python scripts/cut.py edit.json master.mp4` | Hard cuts with natural motion and dialogue-aware stereo mixing. |
| `python scripts/cadence_guard.py` | Run timing checks. Import review and place_contact for custom edits. |

Use trusted local manifests. Paths resolve relative to the manifest. Keep outputs separate. Example for a four-second sequence at 24 fps with a dialogue prelap before shot two.

```json
{
  "fps": 24,
  "size": [1280, 720],
  "bed": "instrumental.wav",
  "lead": "vocals.wav",
  "bed_db": -3,
  "lead_db": -2,
  "shots": [
    {"file":"a.mp4","in":0,"out":120,"frames":48,"contact":60,"hit":24},
    {"file":"b.mp4","in":12,"out":92,"frames":48}
  ],
  "dialogue":[{"file":"scene.wav","start":0.1,"duration":1.5,"at":1.6,"db":-1}]
}
```

- fps defaults to 24. Use square-pixel sources starting at zero. Source frame numbers refer to the result of FFmpeg fps conversion at project fps. All out points are exclusive. Each shot needs a file, legal in and out, and positive frame count. Supply both contact (source frame) and hit (absolute timeline frame) or omit both to start at in. The example takes source frames 36–83. An optional why string records intent.
- Prepare the bed and optional isolated lead on the final edit clock. Both must cover the cut. For an intact song use the mix as bed and omit lead. For a lyric pause, edit the lead separately and fill the bed with an instrumental bar in phase. Start the next phrase on the target transient. Check the join for phase cancellation and repeated kicks.
- All audio times are seconds. Dialogue clips require file, duration and at. Source start and gain db default to zero. Use clean voices with short handles. Source video sound enters only via explicit cues. Dialogue detection uses a 10 ms energy window, so room noise or embedded music can cause unwanted ducking. The default reduction reaches 4 dB on the bed and 16 dB on the lead. Trim noise first. Inspect the AAC loudness and true peak after export.
- pulse.py uses a 16 kHz mono signal and a 64 ms Fourier window at 10 ms hops. Flux peaks are candidates, not BPM, word boundaries or guaranteed drum hits. Check by ear and slide cues.
- The renderer decodes from the beginning per shot and holds the audio in memory. Use short selects for long films. Preprocess complex transitions or use a custom compositor. For a custom speed curve, pass continuous source seconds at every output frame to review. Inspect human activity yourself. The explicit nonhuman exception needs a reason.
- For picture lock use `ffmpeg -n -i prior.mp4 -i mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k revised.mp4`. Check lengths before muxing. Compare `ffmpeg -v error -i FILE -map 0:v:0 -c copy -f hash -hash sha256 -` on both. Check sound separately.
