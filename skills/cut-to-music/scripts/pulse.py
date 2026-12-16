"""Export a spectrum and candidate attacks from a drum stem or mix."""
import argparse
import csv
from pathlib import Path
import subprocess

import numpy as np
from scipy import signal


def analyze(path, dest):
    dest.mkdir(parents=True, exist_ok=True)
    if any((dest / name).exists() for name in ("attacks.csv", "spectrum.png")):
        raise FileExistsError("Choose a new analysis folder")
    raw = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-i",
        str(path.resolve()), "-vn", "-ar", "16000", "-ac", "1", "-f", "f32le", "-"])
    x = np.frombuffer(raw, "<f4")
    if len(x) < 1024:
        raise ValueError("Need at least 64 ms")
    freq, time, z = signal.stft(x, 16000, nperseg=1024, noverlap=864)
    power = np.abs(z)
    flux = np.maximum(0, np.diff(np.log1p(500*power), axis=1)).mean(axis=0)
    peaks = signal.find_peaks(flux, distance=12, prominence=max(.002, flux.std()*.65))[0]
    with (dest/"attacks.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["seconds", "flux", "low_rms", "high_rms"])
        for i in peaks:
            values = [np.sqrt(np.mean(power[mask, i+1]**2))
                      for mask in (freq < 160, freq > 1800)]
            writer.writerow([round(time[i+1], 3), flux[i], *values])
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    fig, ax = plt.subplots(figsize=(16, 5))
    ax.imshow(20*np.log10(power + 1e-7), origin="lower", aspect="auto",
              extent=[0, time[-1], 0, 8000], cmap="magma", vmin=-85, vmax=-16)
    ax.scatter(time[peaks+1], np.full(len(peaks), 7850), c="cyan", s=7)
    ax.set(xlabel="Source seconds", ylabel="Hz", title="Cyan dots mark candidate attacks")
    fig.tight_layout()
    fig.savefig(dest/"spectrum.png", dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("folder", type=Path)
    args = p.parse_args()
    analyze(args.source, args.folder)
