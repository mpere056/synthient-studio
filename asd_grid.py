"""Inspect the supplied legacy Ableton analysis data and verify the musical grid."""
import argparse
from pathlib import Path
import re
import struct
import wave

import numpy as np

from finish import write_json


def inspect(wav, sidecar):
    with wave.open(str(wav),'rb') as w:
        rate, frames = w.getframerate(),w.getnframes()
        fmt = [w.getsampwidth()*8, w.getnchannels()]
    raw = sidecar.read_bytes()
    def u32(i):
        return struct.unpack_from('<I',raw,i)[0]
    # This is specifically the observed 06 49 layout. Avoid interpreting newer layouts.
    if raw[:2]!=b'\x06I' or len(raw)<24 or u32(len(raw)-8)!=wav.stat().st_size:
        raise ValueError('Unknown sidecar or mismatching original size')
    n = u32(2)
    if n<2 or 6+4*n >= len(raw):
        raise ValueError('Invalid analysis header')
    marks = np.frombuffer(raw,'<u4',n,6).astype('int64')
    if marks[0]!=0 or marks[-1]!=frames or np.any(np.diff(marks)<=0):
        raise ValueError('Mismatching sample positions')
    tags = {s.decode('utf-16le') for s in re.findall(rb'(?:[A-Za-z]\x00){5,}',raw)}
    if not {'Positions','TransitionEnergies','OnSets','InitialBPM'} <= tags:
        raise ValueError('Missing onset fields')
    # Locate a run of four equal-sized vectors immediately before the onset state.
    end = raw.rfind(b'OnsetEvent')
    if end<0:
        raise ValueError('No onset state')
    for offset in range(raw.find(b'SampleData'), end-36):
        count = u32(offset)
        step = 4+4*count
        if count<8 or not 5 <= end-offset-4*step < 64:
            continue
        if all(u32(offset+i*step)==count for i in range(1,4)):
            break
    else:
        raise ValueError('Unrecognized vector layout')
    pos = np.frombuffer(raw,'<u4',count,offset+4).astype('int64')
    if np.any(np.diff(pos)<=0) or pos[-1]>=frames:
        raise ValueError('Invalid onset positions')
    bpm_hint = struct.unpack_from('<f',raw,offset+4*step+1)[0]
    # Search nearby constant tempi by distance to the nearest eighth. No forced warp.
    tempos = np.arange(round(bpm_hint)-3,round(bpm_hint)+3,.001)
    beats = np.outer(tempos/60,pos/rate)
    errors = np.median(np.abs(beats*2-np.round(beats*2)),axis=1)
    bpm = round(float(tempos[np.argmin(errors)]),3)
    b = pos/rate*bpm/60
    ms = (b-np.round(2*b)*.5)*60000/bpm
    return dict(filename=wav.name, sample_rate=rate, sample_frames=frames, bits=fmt[0],
                channels=fmt[1], seconds=frames/rate, header_positions=n,
                size_check=wav.stat().st_size, tags=sorted(tags), estimated_bpm_field=bpm_hint,
                best_grid_bpm=bpm, median_eighth_distance_ms=round(float(np.median(abs(ms))),3),
                onset_candidates=len(pos), onsets=[
                    dict(sample=int(j),second=round(j/rate,6),beat=round(beat,6),
                         eighth_offset_ms=round(delta,3)) for j,beat,delta in zip(pos,b,ms)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wav',type=Path)
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    report = inspect(args.wav,Path(str(args.wav)+'.asd'))
    if args.out.exists():
        raise FileExistsError(args.out)
    write_json(args.out,report)
    print({k:v for k,v in report.items() if k not in ('tags','onsets')})
