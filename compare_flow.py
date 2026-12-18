"""Compare active passages. All measurements include the effects on the rendered mix."""
from pathlib import Path
import argparse
import numpy as np
from scipy import signal
from finish import SR, db, decode, stats, write_json

HERE = Path(__file__).resolve().parent
# Study, reference filename, reference start, reference length, study length in seconds.
PAIRS = [
    ('window','Dyalla - Bodega Cat (Loop).mp3', 2.581, 7.742, 7.5),
    ('downshift','Dub Zap - Gunnar Olsen.wav', 5.22, 6.857, 16*60/144),
    ('undertow','Godmode - Traversing.mp3', 30.65, 8.17, 8),
    ('tiptoe','Aaron Kenny - Gaiety in the Golden Age.mp3', 24, 8, 8),
    ('seven','Biz Baz Studio - Apprehensive at Best.mp3', .47, 8.75, 8.75),
    ('glass','Reed Mathis - Somnia Variation 9 Relax Sleep (Loop).mp3', 0, 12.152, 12)
]


def inspect(path, start, length):
    audio = decode(path,start,length)
    assert abs(len(audio)/SR-length)<.002
    f,p = signal.welch(audio,SR,nperseg=4096,axis=0)
    p = p.mean(axis=1)
    def share(lo, hi):
        return round(float(100*p[(f>=lo)&(f<hi)].sum()/p.sum()),1)
    def spread(lo, hi, ms):
        sos = signal.butter(3,[lo,hi],fs=SR,btype='bandpass',output='sos')
        z = signal.sosfilt(sos,audio,axis=0)
        n = round(SR*ms*.001)
        rms_db = db(np.mean(z[:len(z)//n*n].reshape(-1,n*2)**2,axis=1))
        return round(float(np.percentile(rms_db,90)-np.percentile(rms_db,10)),1)
    return dict(source=path.name,start=start,seconds=length,
                spread_db_50ms=spread(20,17000,50),spread_db_100ms=spread(20,17000,100),
                mid_spread_db_50ms=spread(120,2500,50),low_mid_pct=share(120,500),
                presence_pct=share(500,2500),lr=stats(audio)['stereo_correlation'])


def run(refs, folder):
    result = {}
    for name, ref, start, length, duration in PAIRS:
        group = dict(reference=inspect(refs/ref,start,length),
                     study=inspect(HERE/'Studies-print'/name/'master.wav',0,duration))
        if (folder/name/'master.wav').exists():
            group['revision'] = inspect(folder/name/'master.wav',0,duration)
        result[name] = group
        print(name, {label:r['spread_db_50ms'] for label,r in group.items()})
    write_json(folder/'comparison.json',result)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('references',type=Path)
    p.add_argument('folder',type=Path)
    args = p.parse_args()
    run(args.references,args.folder)
