"""Check the actual exported demo after running examples/demo.py."""
import csv
import json
from pathlib import Path
import subprocess
import numpy as np

folder = Path(__file__).resolve().parents[1] / 'demo-output'
movie = folder / 'master.mp4'
streams = json.loads(subprocess.check_output([
    'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', movie]))['streams']
assert {s['codec_type'] for s in streams} == {'video', 'audio'}
assert all(abs(float(s['duration']) - 4) < .025 for s in streams)
subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', movie, '-f', 'null', '-'], check=True)
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', movie,
                               '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'])
frames = np.frombuffer(raw, np.uint8).reshape(96, 360, 640, 3)
# The bright ball touches the floor at each half-second, well above it in between.
for i in range(0, 96, 12):
    assert frames[i, 293, :, 1].max() > 120
    assert frames[i+6, 293, :, 1].max() < 100
assert frames[47, 300, 320, 0] > 180 and frames[48, 300, 320, 0] < 130
with (folder / 'analysis/attacks.csv').open() as f:
    peaks = [float(row['seconds']) for row in csv.DictReader(f)]
assert all(min(abs(t-i/2) for t in peaks) < .04 for i in range(1, 8))
assert (folder / 'analysis/spectrum.png').stat().st_size > 1000
print('PASS: decode, duration, 96 frames, 8 landings, shot change, pulse analysis')
