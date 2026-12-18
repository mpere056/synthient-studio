"""Read-only reference measurements for music cues up to five minutes."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy import signal

from finish import SR, db, decode, meter, stats
from diagnostics import musical


def repeats(x, rate, minimum, maximum, count=5):
    # Raw normalized autocorrelation, deliberately penalizing very short overlaps.
    x = x - x.mean()
    r = signal.correlate(x, x, method='fft')[len(x)-1:]
    if r[0] <= 1e-10:
        return []
    r /= r[0]
    peaks = signal.find_peaks(r[:min(len(x)//2+1, round(rate*maximum)+1)],
                              height=.03, distance=max(1, round(rate*.065)))[0]
    peaks = (i for i in peaks if i >= minimum*rate)
    return [[round(float(i/rate), 4), round(float(r[i]), 3)]
            for i in sorted(peaks, key=lambda i: -r[i])[:count]]


def periods(a):
    mono = a.mean(axis=1)
    # ~5 ms steps. Summarize spectral increases in three registers separately.
    y = signal.resample_poly(mono, 1, 5)
    hop, n, rate = 44, 512, SR/5
    bins = np.fft.rfftfreq(n, 1/rate)
    bands = [(0, 150), (150, 1000), (1000, 4410)]
    frames = np.lib.stride_tricks.sliding_window_view(y, n)[::hop]
    changes = np.zeros((len(frames)-1, len(bands)))
    window = np.hanning(n)
    for i in range(0, len(changes), 500):
        spec = np.abs(np.fft.rfft(window*frames[i:i+501]))
        flux = np.maximum(0, np.diff(np.log1p(5*spec), axis=0))
        for k, (low, high) in enumerate(bands):
            changes[i:i+len(flux), k] = flux[:, (bins >= low) & (bins < high)].mean(axis=1)
    return dict(waveform_s=repeats(signal.resample_poly(y, 1, 2), rate/2, .24, 26, 8),
                attack_s={f'{lo}-{hi}': repeats(changes[:, k], rate/hop, .08, 26, 7)
                          for k, (lo, hi) in enumerate(bands)})


def window_stats(a):
    if len(a) < SR//5:
        raise ValueError('Each window must be at least 200 ms')
    # Stereo power, preserving material that would disappear in a mono sum.
    mid_side = np.column_stack(((a[:, 0]+a[:, 1])/2, (a[:, 0]-a[:, 1])/2))
    f, p = signal.welch(mid_side, SR, nperseg=min(len(a), 22050), nfft=44100, axis=0)
    total = p.sum(axis=1)
    def power(lo, hi):
        return p[(f >= lo) & (f < hi)].sum(axis=0, dtype=float)
    def side(lo, hi):
        m, s = power(lo, hi)
        return round(float(db(s)-db(m)), 1) if m+s > 1e-10 else None
    def peak(lo, hi):
        idx = lo+np.argmax(total[lo:hi])
        return int(idx) if total[idx] > 1e-10 else None
    block = SR//5
    chunks = a[:len(a)//block*block].reshape(-1, block*2)
    levels = db(np.mean(chunks**2, axis=1, dtype=float))
    bands = [(20, 120), (120, 500), (500, 2500), (2500, 20000)]
    return dict(**stats(a), band_dbfs=[round(float(db(power(l, h).sum())), 1) for l, h in bands],
                side_mid_db=[side(20, 120), side(120, 20000)],
                dominant_hz=[peak(30, 151), peak(151, 1200)],
                level_spread_db=round(float(np.percentile(levels, 90)-np.percentile(levels, 10)), 1))


def scan(path, cuts=()):
    a = decode(path, duration=301)
    if not SR <= len(a) <= 300*SR:
        raise ValueError('Use a 1 to 300 second reference')
    points = [0, *(round(t*SR) for t in cuts), len(a)]
    if any(j-i < SR//5 for i, j in zip(points, points[1:])):
        raise ValueError('Use increasing internal cuts at least 200 ms apart')
    return dict(file=Path(path).name, seconds=round(len(a)/SR, 6), **meter(path),
                whole=window_stats(a), pulse_candidates=musical(a, SR)['pulse_candidates'],
                **periods(a), sections=[dict(start=round(i/SR, 4), end=round(j/SR, 4),
                                             **window_stats(a[i:j]))
                                        for i, j in zip(points, points[1:])] if cuts else [])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--cuts', type=float, nargs='+', default=[], help='Internal boundaries in seconds')
    args = parser.parse_args()
    print(json.dumps(scan(args.file, args.cuts), indent=2, allow_nan=False))
