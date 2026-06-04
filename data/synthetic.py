import numpy as np
import torch
from torch.utils.data import Dataset

# Acquisition setup, following the paper.
N_CHANNELS = 8
FS = 2000            # Hz
N_GESTURES = 10
N_POSTURES = 3       # the 3 forearm postures double as the 3 domains
RMS_WIN_MS = 100
GESTURE_SECONDS = 1.0


def rms_features(raw, fs=FS, win_ms=RMS_WIN_MS, step_ms=10.0):
    # sliding-window RMS: turns raw sEMG [C, S] into a feature seq [C, L]
    win = max(1, round(fs * win_ms / 1000))
    step = max(1, round(fs * step_ms / 1000))
    C, S = raw.shape
    if S < win:
        raw = np.pad(raw, ((0, 0), (0, win - S)))
        S = win
    frames = 1 + (S - win) // step
    out = np.empty((C, frames), dtype=np.float32)
    for i in range(frames):
        seg = raw[:, i * step: i * step + win]
        out[:, i] = np.sqrt(np.mean(seg * seg, axis=1) + 1e-12)
    return out


def _gesture_sig(rng):
    # per-gesture template: how strongly each channel fires
    return rng.uniform(0.2, 1.0, size=N_CHANNELS).astype(np.float32)


def _posture_shift(posture):
    # each posture warps the amplitudes differently -> covariate shift
    gain = np.linspace(0.7, 1.3, N_CHANNELS).astype(np.float32)
    off = np.zeros(N_CHANNELS, dtype=np.float32)
    if posture == 1:
        gain = gain[::-1].copy()
        off += 0.15
    elif posture == 2:
        gain = np.roll(gain, N_CHANNELS // 2).copy()
        off += 0.30
    return gain, off


class SyntheticEMG(Dataset):
    def __init__(self, postures, n_per_class=40, seed=0, step_ms=10.0,
                 noise=0.15, norm_stats=None):
        self.postures = list(postures)
        self.step_ms = step_ms
        self.noise = noise

        rng = np.random.default_rng(seed)
        # gesture templates are shared across postures
        self._sigs = [_gesture_sig(np.random.default_rng(1000 + g))
                      for g in range(N_GESTURES)]

        self.samples = []
        n_samp = int(FS * GESTURE_SECONDS)
        for d in self.postures:
            gain, off = _posture_shift(d)
            for g in range(N_GESTURES):
                amp = (self._sigs[g] * gain + off)[:, None]
                for _ in range(n_per_class):
                    base = rng.standard_normal((N_CHANNELS, n_samp)).astype(np.float32)
                    raw = base * amp + self.noise * rng.standard_normal(
                        (N_CHANNELS, n_samp)).astype(np.float32)
                    self.samples.append((rms_features(raw, step_ms=step_ms), g, d))
        rng.shuffle(self.samples)

        allx = np.stack([s[0] for s in self.samples], 0)
        self.seq_len = allx.shape[-1]
        if norm_stats is not None:
            # source-free: keep the source's normalisation so the target's
            # shift survives and adaptation has something to fix
            self.mean, self.std = norm_stats
        else:
            self.mean = allx.mean(axis=(0, 2), keepdims=True)
            self.std = allx.std(axis=(0, 2), keepdims=True) + 1e-6

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, i):
        x, y, d = self.samples[i]
        x = (x - self.mean[0]) / self.std[0]
        return torch.from_numpy(x.astype(np.float32)), int(y), int(d)


def make_source_target(seed=0, step_ms=10.0):
    # source = postures {0,1}, target = the shifted posture {2}
    src = SyntheticEMG([0, 1], n_per_class=40, seed=seed, step_ms=step_ms)
    tgt = SyntheticEMG([2], n_per_class=40, seed=seed + 1, step_ms=step_ms,
                       norm_stats=(src.mean, src.std))
    return src, tgt
