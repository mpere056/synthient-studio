"""Read-only spectral peak meter for ear training and score transcription."""
import argparse
import math
from pathlib import Path

import numpy as np
from scipy import fft, signal

from finish import SR, decode

NAMES = "C C# D D# E F F# G G# A A# B".split()


def peaks(audio, low=24, high=16000, count=6, floor=-65):
    """Rank local maxima by combined stereo power. A partial may be an overtone."""
    if len(audio) < 16:
        return []
    win = np.hanning(len(audio))
    n = fft.next_fast_len(4 * len(audio))
    mag = abs(fft.rfft(audio * win[:, None], n, axis=0)) * (2 / win.sum())
    power = np.mean(mag**2, axis=1)
    pk = signal.find_peaks(power, distance=5, height=10**(floor / 10))[0]
    findings = []
    for i in pk[np.argsort(-power[pk])]:
        left, mid, right = np.log(power[i-1:i+2] + 1e-25)
        offset = np.clip(.5 * (left-right) / (left-2*mid+right-1e-15), -.5, .5)
        hz = (i+offset)*SR/n
        if not low <= hz <= high:
            continue
        m = 69+12*math.log2(hz/440)
        key = round(m)
        findings.append((hz, NAMES[key%12]+str(key//12-1), round(100*(m-key)),
                         10*math.log10(power[i])))
        if len(findings) >= count:
            break
    return findings


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('audio', type=Path)
    cli.add_argument('--start', type=float, default=0)
    cli.add_argument('--duration', type=float, default=10)
    cli.add_argument('--step', type=float, default=.5)
    cli.add_argument('--window', type=float, default=.28)
    cli.add_argument('--band', type=float, nargs=2, default=(24,16000))
    cli.add_argument('--count', type=int, default=6)
    cli.add_argument('--floor', type=float, default=-65)
    cli.add_argument('--compact', action='store_true', help='Show only Hz and dBFS')
    args = cli.parse_args()
    if not (0 <= args.start < math.inf and 0 < args.duration <= 300
            and .01 <= args.step <= 300 and .01 <= args.window <= 2
            and 0 < args.band[0] < args.band[1] <= SR/2 and 1 <= args.count <= 40):
        cli.error('Check time range, window, step, frequency limits and peak count')
    audio = decode(args.audio, args.start, args.duration)
    size = round(SR*args.window)
    for i in range(0,len(audio),round(SR*args.step)):
        part = audio[i:i+size]
        if len(part) < size//2:
            break
        cols = []
        for hz, note, cents, level in peaks(part, *args.band, args.count, args.floor):
            label = '' if args.compact else f'{note}({cents:+}c) '
            cols.append(f'{label}{hz:.1f}/{level:.0f}')
        print(f'{args.start + (i+len(part)/2)/SR:6.3f}', *cols)


if __name__ == '__main__':
    main()
