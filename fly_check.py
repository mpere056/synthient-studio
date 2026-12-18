"""Check a Synthient Studio print against the main stem, without mixing the two together."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.io import wavfile

from finish import SR, decode, db, gain, load_json, meter, stats, write_json


def pitch_peaks(x,lo,hi):
    # Half-beat windows. A peak can also be an overtone, especially on chords.
    starts = np.rint(np.arange(0,len(x)-SR*5/24+1,SR*5/24)).astype(int)
    n = 9187
    result = []
    for pos in range(0,len(starts),32):
        y = np.stack([x[i:i+n] for i in starts[pos:pos+32]])
        p = np.abs(np.fft.rfft(y*np.hanning(n)[None,:,None],n=SR,axis=1))**2
        result.extend(np.argmax(p[:,lo:hi].mean(axis=2),axis=1)+lo)
    return np.array(result)


def verification(reference,folder,out):
    out.mkdir()
    guide = decode(reference)
    music = decode(folder/'master.wav')
    score = load_json(folder/'score.json')
    report = load_json(folder/'report.json')
    assert guide.shape==music.shape==(10510500,2)
    # Verify every dry part and the pre-automation sum.
    mix = np.zeros_like(music)
    for name in report['parts']:
        sr,y = wavfile.read(folder/name, mmap=True)
        assert sr==SR and len(y)==len(mix) and np.isfinite(y).all()
        mix += y
    assert np.array_equal(mix,wavfile.read(folder/'dry.wav',mmap=True)[1])
    bars = {}
    beat = SR*60/score['bpm']
    for i in range(143):
        region = slice(round(i*4*beat),round((i+1)*4*beat))
        bars[i+1] = {key:stats(x[region]) for key,x in [('reference',guide),('rebuild',music)]}
    def pitch_check(a,b,lo,hi):
        region = slice(round(a*beat),round(b*beat))
        g,z = [pitch_peaks(x[region],lo,hi) for x in (guide,music)]
        cents = np.abs(1200*np.log2(z/g))
        return dict(half_beats=len(g),within_semitone=int(np.sum(cents<100)),
                    median_abs_cents=round(float(np.median(cents)),2))
    pitch = dict(opening=pitch_check(16,64,340,1080),
                 first_drop=pitch_check(136,264,30,100),second_drop=pitch_check(400,528,30,100))
    print(pitch)
    write_json(out/'bars.json',bars)
    write_json(out/'check.json',dict(frames=len(music),source=meter(reference),
               rebuilt=meter(folder/'master.wav'),dry_sum_exact=True,peaks=pitch))
    # Short alternating excerpts. Match each individually to avoid loudness bias.
    pieces,chapters = [],[]
    with TemporaryDirectory() as d:
        for label,at,length in [('Figure',28,12),('Chords',64,12),('Drop',136,16),
                                 ('Switch',200,16),('Return',264,16),('Brake',552,12)]:
            for key,x in [('reference',guide),('rebuild',music)]:
                y = x[round(at*beat):round((at+length)*beat)].copy()
                temp = Path(d)/'input.wav'
                wavfile.write(temp,SR,y)
                m = meter(temp)
                # Preserve the transient at the start of the quiet bridge.
                target = -23.5 if label=='Return' else -16
                y *= gain(min(target-m['lufs'],-1.5-m['true_peak_dbtp']))
                y[:220] *= np.linspace(0,1,220)[:,None]
                y[-1100:] *= np.linspace(1,0,1100)[:,None]
                chapters.append([round(sum(map(len,pieces))/SR,3),label,key,round(at*beat/SR,3)])
                pieces.extend([y,np.zeros((SR//2,2),dtype='float32')])
    z = np.concatenate(pieces[:-1])
    assert abs(z).max()<1
    wavfile.write(out/'Compare.wav',SR,np.rint(32767*z).astype('<i2'))
    write_json(out/'chapters.json',chapters)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('reference',type=Path)
    p.add_argument('folder',type=Path)
    p.add_argument('out',type=Path)
    args = p.parse_args()
    verification(args.reference,args.folder,args.out)
