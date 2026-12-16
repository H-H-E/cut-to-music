# Cut to Music

An agent skill and a small Python toolkit for editing footage to music. Put a footfall on the kick without speeding up the walk. Let the next scene speak over the previous shot while the instrumental keeps time.

**[Editing playbook](skills/cut-to-music/references/playbook.md) · [Timeline format](skills/cut-to-music/references/tools.md) · [Agent instructions](skills/cut-to-music/SKILL.md)**

The playbook follows a worked fan edit, *Bloodline / Aftermath*, from a story question through dialogue returns and final playback. The runnable example uses generated footage and sound. No film, song, separated stems or model weights are included.

## Try it in four seconds of footage

Install Python 3.10 or newer and put FFmpeg with libx264, AAC and ffprobe on your PATH. From the repository root run

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python examples/demo.py
python tests/verify_demo.py
```

On Windows PowerShell activate with `.\.venv\Scripts\Activate.ps1`. Move an existing `demo-output/` aside before running the demo again.

Open **demo-output/master.mp4**. A ball lands every half second. A voice enters at 1.6 seconds, before the camera cuts closer at 2.0. Listen for the melodic part receding while the pulse continues. FFmpeg builds without flite use a tone as the cue.

Inspect `demo-output/edit.json` alongside `analysis/attacks.csv` and `analysis/spectrum.png` inside that folder. Change the cue's `at` from 1.6 to 2.0 and render a second mix to hear what the prelap buys you.

```sh
python skills/cut-to-music/scripts/cut.py demo-output/edit.json demo-output/second.mp4
```

## Install the agent skill

From this checkout, with Node and the skills CLI available, run

```sh
npx skills add . --skill cut-to-music
```

Alternatively copy the entire `skills/cut-to-music/` directory into your agent's skills directory. Keep the references and scripts together. Make the Python environment and FFmpeg available to the agent. The CLI tools also run independently of any agent.

Try asking your editor

> Use Cut to Music on my footage and two stems. Build a 45-second cut where the celebration gradually starts to look like a warning. Bring the last line of dialogue in over the crowd. Keep the walk at real speed. Export the cut and identify any sync points you estimated.

For a revision try

> Lock the picture. Keep the drums under the second dialogue break, ease the vocal back in on the pickup, and verify the video stream is unchanged.

## Build your own cut

1. Work outside the repo with media you have permission to use. Pick the last image and identify the gesture that should land on each important beat. Watch the action on both sides of the gesture.
2. Run `python skills/cut-to-music/scripts/pulse.py drums.wav analysis`. Review the spectrogram and candidate onsets by ear. A peak might be a consonant. A sustained note might need a hold.
3. Copy the [example manifest](skills/cut-to-music/references/tools.md) into your project. Count picture in frames at project fps and audio in seconds. Place stems on the same clock. List film audio explicitly.
4. Render with `python skills/cut-to-music/scripts/cut.py project/edit.json project/v1.mp4`. Use a fresh output name each time. Watch the fastest passage muted, then listen across each dialogue boundary without looking.
5. Check the export with `ffmpeg -v error -xerror -i project/v1.mp4 -f null -` and `ffmpeg -i project/v1.mp4 -af ebur128=peak=true -vn -f null -`. Review peak levels, speech clarity and sync before sharing.

### How the timing works

A shot starts on timeline frame 48. Its gesture occurs at source frame 18 and should land at timeline frame 60. Start reading at source frame **18 − (60 − 48) = 6**. If the shot would cross a source boundary, change the cut or use a reaction. The renderer keeps playback at 1×. For custom retiming, the cadence guard checks every step of a supplied time map. Unknown motion gets the same protection as human motion. It cannot recognize a walk that was already sped up in the source.

### What needs editorial judgment

The renderer handles straight cuts and stereo audio. The mixer follows cue energy, so background score or noisy handles can hold the music down. With a single mixed song the voice and instrumental move together. Separate them first for independent control. Use short selects for long sources because each shot decodes from the start and audio lives in memory.

The skill coordinates video review, stem separation (Demucs or Spleeter), word alignment and optional footage-effects when available. These are separate tools. The Python scripts do not download models, transcribe lyrics, infer metaphors or choose scenes. Review rapid brightness changes manually. Only use trusted manifests and media.

## Development

```sh
python -m unittest discover -s tests -v
python skills/cut-to-music/scripts/cadence_guard.py
python examples/demo.py
python tests/verify_demo.py
```

The last check decodes the MP4, measures both stream lengths, checks all eight floor contacts and the shot boundary in decoded pixels, and checks the detected attacks. Audition the mix separately.

Contributions should include a reproducible synthetic case and the expected frame or audio time. For timing bugs include your FFmpeg version, frame rate and trim limits. Keep personal paths, transcripts, music and footage out of commits.

[MIT license](LICENSE) for the code and documentation. Rights to third-party media and tools remain with their respective owners.
