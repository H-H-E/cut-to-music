"""Frame-locked 1x conform and stereo dialogue mixer. Python 3.10+."""
import argparse
import json
import math
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from cadence_guard import place_contact

SR = 48000


def run(*args, capture=False):
    return subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror",
                           *map(str, args)], check=True,
                          stdout=subprocess.PIPE if capture else None).stdout


def samples(t):
    if not math.isfinite(t) or t < 0:
        raise ValueError("Invalid time")
    return round(SR * t)


def audio(path, start, length):
    raw = run("-ss", start, "-i", path, "-t", length / SR, "-vn",
              "-ac", 2, "-ar", SR, "-f", "f32le", "-", capture=True)
    data = np.frombuffer(raw, "<f4").reshape(-1, 2)
    if len(data) < length - 2:
        raise ValueError(f"Short audio in {path} at {start}s")
    return np.pad(data[:length], ((0, max(0, length-len(data))), (0, 0)))


def gain(db):
    return 10 ** (db / 20)


def resolve(root, name):
    path = (root / name).resolve()
    if not path.is_file():
        raise ValueError(f"Expected a local file at {path}")
    return path


def plan(project):
    fps = project.get("fps", 24)
    if type(fps) is not int or not 1 <= fps <= 120:
        raise ValueError("Use integer fps from 1 to 120")
    cursor = 0
    rows = []
    for shot in project["shots"]:
        a, b, length = shot["in"], shot["out"], shot["frames"]
        if any(type(i) is not int for i in (a, b, length)) or a < 0 or length <= 0:
            raise ValueError("Invalid frame range")
        if set(shot) - {"file", "in", "out", "frames", "contact", "hit", "why"}:
            raise ValueError("Unsupported shot field. Retiming is disabled.")
        contact = shot.get("contact", a)
        hit = shot.get("hit", cursor)
        if (("contact" in shot) != ("hit" in shot) or
                any(type(i) is not int for i in (contact, hit))):
            raise ValueError("Provide contact and hit as a pair of frame numbers")
        fit = place_contact(contact, hit, cursor, cursor + length, a, b)
        if not fit["ok"]:
            raise ValueError(f"Shot {len(rows)+1} needs a cutaway: {fit}")
        rows.append((cursor, fit["source_in"], length, shot["file"]))
        cursor += length
    if not rows:
        raise ValueError("Empty timeline")
    return fps, cursor, rows


def mix(project, root, size):
    bed = audio(resolve(root, project["bed"]), 0, size)
    lead = (audio(resolve(root, project["lead"]), 0, size)
            if project.get("lead") else np.zeros_like(bed))
    voice = np.zeros_like(bed)
    for cue in project.get("dialogue", []):
        start, count = samples(cue["at"]), samples(cue["duration"])
        if start + count > size or count < 2:
            raise ValueError("Dialogue outside timeline")
        source = cue.get("start", 0)
        samples(source)
        data = audio(resolve(root, cue["file"]), source, count)
        fade = min(count // 2, samples(.018))
        edge = np.sin(np.linspace(0, np.pi / 2, fade))[:, None] ** 2
        data[:fade] *= edge
        data[-fade:] *= edge[::-1]
        voice[start:start+count] += data * gain(cue.get("db", 0))
    # Detect speech in 10 ms bins. Look ahead, hold through syllables, ease out.
    hop = SR // 100
    blocks = np.pad(voice, ((0, -size % hop), (0, 0))).reshape(-1, hop * 2)
    rms = np.sqrt(np.mean(blocks**2, axis=1))
    active = np.clip((20*np.log10(rms + 1e-8) + 48) / 22, 0, 1)
    weight = gaussian_filter1d(maximum_filter1d(active, 36, origin=6), 6)
    duck = np.interp(np.arange(size)/hop, np.arange(len(weight)), weight)[:, None]
    music = bed * gain(project.get("bed_db", 0) - 4 * duck)
    music += lead * gain(project.get("lead_db", 0) - 16 * duck)
    result = music + voice
    if not np.isfinite(result).all():
        raise ValueError("Invalid audio")
    # Single stereo gain preserves the dynamics. Check true peak after encoding.
    return result * min(1, .84 / max(1e-8, float(np.max(abs(result)))))


def render(manifest, output):
    project = json.loads(manifest.read_text(encoding="utf-8"))
    root = manifest.parent
    fps, total, rows = plan(project)
    if output.exists():
        raise FileExistsError(output)
    width, height = project.get("size", [1280, 720])
    if any(type(x) is not int or x <= 0 or x % 2 for x in (width, height)):
        raise ValueError("Use even positive dimensions")
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        pcm = work / "mix.raw"
        mix(project, root, samples(total/fps)).astype("<f4").tofile(pcm)
        parts = []
        for i, (at, first, count, file) in enumerate(rows):
            print(f"Shot {i+1} at frame {at}, source [{first}, {first+count})")
            part = work / f"{i}.mp4"
            filters = (f"fps={fps},trim=start_frame={first}:end_frame={first+count},"
                       f"setpts=N/({fps}*TB),scale={width}:{height}:"
                       f"force_original_aspect_ratio=decrease:force_divisible_by=2,"
                       f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1")
            run("-i", resolve(root, file), "-map", "0:v:0", "-an", "-vf", filters,
                "-c:v", "libx264", "-bf", 0, "-crf", 16, "-pix_fmt", "yuv420p", part)
            actual = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams",
                "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", part])
            if int(actual) != count:
                raise ValueError(f"Short video at shot {i+1}")
            parts.append(f"file '{part.name}'\nduration {count/fps:.9f}")
        listing = work / "list.txt"
        listing.write_text("\n".join(parts)+"\n")
        run("-n", "-f", "concat", "-i", listing, "-f", "f32le", "-ar", SR,
            "-ac", 2, "-i", pcm, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render(args.manifest, args.output)
