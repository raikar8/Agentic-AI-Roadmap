"""Official code of the TOY paper (fixtures/toy_paper.md) — fictional, for offline practice.

Single-channel noise reduction on a synthetic voiced signal in white noise:
  * spectral subtraction (power subtraction with a spectral floor)
  * Wiener gain with maximum-likelihood a-priori SNR
  * Wiener gain with decision-directed a-priori SNR (Ephraim & Malah style smoothing)
Metric: SNR improvement (dB) = output SNR − input SNR, averaged over seeds.

Usage (Windows or Linux):  python enhance.py --method wiener_dd --snr 5 --seeds 0 1 2 [--alpha 0.98] [--json]
Pure NumPy, runs in a few seconds on a laptop CPU.
"""
import argparse
import json

import numpy as np

FS = 16000
N_FFT, HOP = 512, 256


def synth_voice(seconds=3.0, f0=140.0, seed=0):
    rng = np.random.default_rng(seed)
    t = np.arange(int(seconds * FS)) / FS
    env = np.zeros_like(t)
    starts = np.arange(0.3, seconds - 0.3, 0.45)
    for s in starts:                                   # syllable-like bursts after 0.3 s of silence
        dur = rng.uniform(0.18, 0.32)
        m = (t >= s) & (t < s + dur)
        env[m] = np.sin(np.pi * (t[m] - s) / dur) ** 2
    f = f0 * (1 + 0.05 * np.sin(2 * np.pi * 0.7 * t))
    phase = 2 * np.pi * np.cumsum(f) / FS
    x = sum((0.9 ** k) * np.sin(k * phase + rng.uniform(0, 2 * np.pi)) for k in range(1, 16))
    return 0.3 * env * x / np.max(np.abs(x))


def stft(x):
    w = np.hanning(N_FFT + 1)[:-1]
    n = 1 + (len(x) - N_FFT) // HOP
    frames = np.stack([x[i * HOP:i * HOP + N_FFT] * w for i in range(n)])
    return np.fft.rfft(frames, axis=1)


def istft(X, length):
    w = np.hanning(N_FFT + 1)[:-1]
    frames = np.fft.irfft(X, n=N_FFT, axis=1) * w
    y, norm = np.zeros(length), np.zeros(length)
    for i, fr in enumerate(frames):
        y[i * HOP:i * HOP + N_FFT] += fr
        norm[i * HOP:i * HOP + N_FFT] += w ** 2
    return y / np.maximum(norm, 1e-8)


def enhance(y, method, alpha=0.98, floor=0.05, noise_frames=12):
    Y = stft(y)
    P = np.abs(Y) ** 2
    lam = P[:noise_frames].mean(axis=0) + 1e-12          # noise PSD from the leading silence
    post = P / lam
    if method == "spectral_subtraction":
        G = np.sqrt(np.maximum(1 - 1 / np.maximum(post, 1e-12), floor ** 2))
    elif method == "wiener_ml":
        xi = np.maximum(post - 1, 0)
        G = xi / (1 + xi)
    elif method == "wiener_dd":
        G = np.zeros_like(P)
        prev = np.zeros(P.shape[1])
        for i in range(P.shape[0]):
            xi = alpha * prev / lam + (1 - alpha) * np.maximum(post[i] - 1, 0)
            G[i] = xi / (1 + xi)
            prev = (G[i] ** 2) * P[i]
    else:
        raise ValueError(f"unknown method {method}")
    return istft(G * Y, len(y))


def snr_db(clean, est):
    n = min(len(clean), len(est))
    c, e = clean[N_FFT:n - N_FFT], est[N_FFT:n - N_FFT]
    return 10 * np.log10(np.sum(c ** 2) / np.sum((c - e) ** 2))


def run(method, snr, seed, alpha=0.98):
    s = synth_voice(seed=seed)
    rng = np.random.default_rng(1000 + seed)
    noise = rng.normal(size=len(s))
    noise *= np.sqrt(np.sum(s ** 2) / np.sum(noise ** 2) / 10 ** (snr / 10))
    y = s + noise
    out = s.copy() if method == "clean" else enhance(y, method, alpha)
    return snr_db(s, out) - snr_db(s, y)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--method", required=True)
    ap.add_argument("--snr", type=float, required=True)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--alpha", type=float, default=0.98)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    vals = [run(a.method, a.snr, s, a.alpha) for s in a.seeds]
    res = {"method": a.method, "snr_in_db": a.snr, "seeds": a.seeds, "snr_improvement_db": float(np.mean(vals)),
           "per_seed": [float(v) for v in vals], "std": float(np.std(vals))}
    print(json.dumps(res) if a.json else res)
