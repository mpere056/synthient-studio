"""Compare levels and stereo balance of notes or frequency bands in DAW renders."""
import argparse
import math
from pathlib import Path

import numpy as np
from scipy import fft

from finish import SR, decode


def regions(midi=None, edges=None):
    if midi:
        for key in midi:
            f = 440 * 2**((key-69)/12)
            yield str(key), f/2**(1/24), f*2**(1/24)
    else:
        edges = edges or [20, 70, 120, 185, 340, 570, 830, 1250, 1700, 2200,
                          3100, 4200, 6500, 10000, 16000, 20000]
        for lo, hi in zip(edges, edges[1:]):
            yield str(int(lo)), lo, hi


def measure(x, bands, start=0, window=.4, step=.25, metric='rms'):
    """Hann-weighted dBFS, side/mid dB, or R/L dB. Times are window centers."""
    size = round(window*SR)
    hop = round(step*SR)
    if size < 32 or hop < 1 or x.ndim != 2 or x.shape[1] != 2:
        raise ValueError('Check window, step and stereo format')
    n = fft.next_fast_len(2*size)
    w = np.hanning(size)
    freq = fft.rfftfreq(n, 1/SR)
    limits = np.searchsorted(freq, [(lo, hi) for _, lo, hi in bands])
    if np.any(limits[:, 0] >= limits[:, 1]):
        raise ValueError('Use a longer window for these bands')
    for i in range(0, len(x)-size+1, hop):
        z = fft.rfft(x[i:i+size]*w[:, None], n=n, axis=0)
        if metric == 'width':
            z = np.stack([z[:,0]+z[:,1], z[:,0]-z[:,1]], axis=1)/2
        power = abs(z)**2 * (2 / (n * (w@w)))
        power[0] *= .5
        if n%2 == 0:
            power[-1] *= .5
        p = np.vstack((np.zeros(2), np.cumsum(power, axis=0)))
        energy = p[limits[:,1]] - p[limits[:,0]]
        result = 10*np.log10(np.maximum(1e-12, energy.mean(axis=1)))
        if metric != 'rms':
            a, b = 10*np.log10(np.maximum(1e-12, energy.T))
            result = np.where(result < -90, 0, b-a)
        yield start+(i+size/2)/SR, result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('audio', type=Path)
    cli.add_argument('--compare', type=Path, help='Print second minus first in dB')
    cli.add_argument('--start', type=float, default=0)
    cli.add_argument('--duration', type=float, default=30)
    cli.add_argument('--step', type=float, default=.25)
    cli.add_argument('--window', type=float, default=.4)
    group = cli.add_mutually_exclusive_group()
    group.add_argument('--midi', type=int, nargs='+', help='Semitone bands by MIDI number')
    group.add_argument('--edges', type=float, nargs='+', help='Ascending boundaries in Hz')
    cli.add_argument('--metric', choices=['rms','width','balance'], default='rms')
    a = cli.parse_args()
    if not (0 <= a.start < math.inf and .005 <= a.window <= 3
            and .005 <= a.step <= 300 and a.window <= a.duration <= 300):
        cli.error('Check time range, step and window')
    if a.midi and not all(0 <= k <= 127 for k in a.midi):
        cli.error('MIDI keys must be between 0 and 127')
    bands = list(regions(a.midi, a.edges))
    if not bands or not all(0 <= lo < hi <= SR/2 for _, lo, hi in bands):
        cli.error('Supply at least two ascending band edges within Nyquist')
    def read(path):
        return measure(decode(path, a.start, a.duration), bands, a.start, a.window, a.step, a.metric)
    print('   time', *(f'{name:>4}' for name, _, _ in bands))
    other = read(a.compare) if a.compare else None
    for t, y in read(a.audio):
        if other is not None:
            pair = next(other, None)
            if pair is None:
                break
            y = pair[1]-y
        print(f'{t:7.3f}', *(f'{v:4.0f}' for v in y))


if __name__ == '__main__':
    main()
