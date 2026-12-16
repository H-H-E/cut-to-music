"""Run python examples/demo.py in a fresh checkout. Original demo media: CC0."""
import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(os.getenv("CUT_SKILL", ROOT / "skills/cut-to-music")) / "scripts"
OUT = ROOT / "demo-output"
FF = ["ffmpeg", "-nostdin", "-v", "error", "-n"]
SR = 48000


def footage(name, zoom, color):
    """A bouncing ball lands on frame 6 and every 12 frames thereafter."""
    y, x = np.ogrid[:360, :640]
    base = np.full((360, 640, 3), [15, 24, 47], dtype=np.uint8)
    base[299:302] = color
    base[302::12, :] = [27, 44, 68]
    frames = bytearray()
    for frame in range(60):
        u = ((frame - 6) % 12) / 12
        radius = 24 * zoom
        cx = 320 + (frame - 30) * 8 * (3 - 2 * zoom)
        cy = 299 - radius - 172 * 4 * u * (1 - u)
        rgb = base.copy()
        rgb[(x - cx)**2 + (y - cy)**2 <= radius**2] = color
        frames.extend(rgb.tobytes())
    subprocess.run([*FF, "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "640x360",
                    "-r", "24", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    OUT / name], input=frames, check=True)


def soundtrack():
    t = np.arange(4 * SR) / SR
    u = t % .5
    kick = .5 * np.sin(2 * np.pi * (56*u - 2*np.exp(-50*u))) * np.exp(-14*u)
    click = .15 * np.random.default_rng(42).uniform(-1, 1, len(t)) * np.exp(-110*u)
    notes = np.array([220, 330, 440, 495, 660, 495, 330, 220])[np.floor(t*2).astype(int)]
    lead = .22 * np.sin(2*np.pi*notes*u) * np.exp(-7*u) * np.minimum(1, u*300)
    for name, signal in [("bed", kick + click), ("lead", lead)]:
        wavfile.write(OUT / f"{name}.wav", SR, (signal * 32767).astype(np.int16))

    filters = subprocess.check_output(["ffmpeg", "-hide_banner", "-filters"], text=True)
    cue = "flite=text='Catch the beat'" if " flite " in filters else "sine=f=880:d=0.4"
    print("Dialogue cue:", cue, flush=True)
    subprocess.run([*FF, "-f", "lavfi", "-i", cue, "-af", "apad", "-t", "1.5",
                    "-ar", str(SR), OUT / "cue.wav"], check=True)


def main():
    OUT.mkdir()  # Never overwrite previous renders or source media.
    footage("wide.mp4", 1, [255, 177, 72])
    footage("close.mp4", 2, [74, 231, 207])
    soundtrack()
    project = {
        "fps": 24, "size": [640, 360], "bed": "bed.wav", "lead": "lead.wav",
        "shots": [{"file": name, "in": 0, "out": 60, "frames": 48,
                   "contact": 18, "hit": hit}
                  for name, hit in [("wide.mp4", 12), ("close.mp4", 60)]],
        "dialogue": [{"file": "cue.wav", "at": 1.6, "duration": 1.5}],
    }
    manifest = OUT / "edit.json"
    manifest.write_text(json.dumps(project, indent=2) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, SCRIPTS / "pulse.py", OUT / "bed.wav",
                    OUT / "analysis"], check=True)
    subprocess.run([sys.executable, SCRIPTS / "cut.py", manifest,
                    OUT / "master.mp4"], check=True)


if __name__ == "__main__":
    main()
