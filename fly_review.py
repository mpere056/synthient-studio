"""Level-matched FLY comparison. Keep guide excerpts separate from the playable project."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy import signal
from scipy.io import wavfile
from finish import SR, db, decode, gain, meter, output, write_json, stats

BEAT = 18375
LABELS = ['original','previous','revision']
REGIONS = {'lead':(16,64),'build':(64,96),'layered':(96,128),'drop_A':(136,200),
           'drop_B':(200,264),'return':(264,288),'second_drop':(400,528),'ending':(528,560)}
LISTEN = [('Answer',64,8),('First drop',136,12),('Roll',152,8),('Switch',200,8),
          ('Late chord',226,6),('Return',263,6),('Ending',554,8)]


def region(x,b,d):
    return x[round(b*BEAT):round((b+d)*BEAT)]


def energy(x):
    n = SR//50
    return db(np.mean(x[:len(x)//n*n].reshape(-1,n*2)**2,axis=1,dtype=float))


def metrics(x):
    f,p = signal.welch(x,SR,nperseg=4096,axis=0)
    p = p.mean(axis=1)
    result = {'correlation':stats(x)['stereo_correlation']}
    for lo,hi in [(2000,6000),(6000,12000),(12000,18000)]:
        result[f'{lo}-{hi}_relative_db'] = round(float(db(p[(f>=lo)&(f<hi)].sum()/p.sum())),2)
    return result


def compare(tracks,meters):
    rows = {}
    for label,(start,stop) in dict(full=(0,572),**REGIONS).items():
        rows[label] = {}
        for key,z in zip(LABELS,tracks):
            x = region(z,start,stop-start)
            rms = energy(x)+meters['original']['lufs']-meters[key]['lufs']
            if key=='original':
                ref = rms
            active = ref>-45
            error = rms[active]-ref[active]
            rows[label][key] = dict(**metrics(x),active_s=round(.02*int(active.sum()),2),
                deficit_over_12db_s=round(.02*int(np.sum(error < -12)),2),
                envelope_mae_db=round(float(np.abs(error).mean()),2),
                excess_over_12db_s=round(.02*int(np.sum(error > 12)),2))
    return rows


def spot_checks(tracks,meters):
    rows = {}
    for at,length in [(66.8,.18),(228.67,.82),(202.35,.14),(264.02,.25),(152,2),(205,3)]:
        measurements = {}
        for key,x in zip(LABELS,tracks):
            y = region(x,at,length)
            hi = signal.sosfilt(signal.butter(4,3500,'high',fs=SR,output='sos'),y,axis=0)
            offset = meters['original']['lufs']-meters[key]['lufs']
            def relative(z):
                return round(float(db(np.mean(z*z)))+offset,1)
            measurements[key] = dict(rms_db=relative(y),high_db=relative(hi),
                                     correlation=stats(y)['stereo_correlation'])
        rows[str(at)] = dict(length_beats=length,measurements=measurements)
    return rows


def reel(tracks,out):
    chapters = []
    seq = []
    with TemporaryDirectory() as folder:
        tmp = Path(folder)/'clip.wav'
        for label,start,duration in LISTEN:
            clips = []
            for z in tracks:
                y = region(z,start,duration).copy()
                y[:160] *= np.linspace(0,1,160)[:,None]
                y[-900:] *= np.linspace(1,0,900)[:,None]
                wavfile.write(tmp,SR,y)
                clips.append((y,meter(tmp)))
            # Use the quietest safe common target for all three, never limit a single excerpt.
            target = min([-16]+[m['lufs']-m['true_peak_dbtp']-1.6 for _,m in clips])
            for key,(y,m) in zip(LABELS,clips):
                y *= gain(target-m['lufs'])
                wavfile.write(tmp,SR,y)
                check = meter(tmp)
                assert abs(check['lufs']-target)<.25 and check['true_peak_dbtp']<=-1
                chapters.append(dict(section=label,version=key,source_beat=start,
                                     start_s=round(sum(map(len,seq))/SR,3),**check))
                seq.extend([y,np.zeros((round(.38*SR),2),np.float32)])
    reel = np.concatenate(seq[:-1])
    wavfile.write(out/'Three-way.wav',SR,np.rint(32767*reel).astype('<i2'))
    write_json(out/'chapters.json',chapters)


def review(paths,folder):
    out = output(folder)
    tracks = [decode(p) for p in paths]
    assert all(x.shape==(10510500,2) and np.isfinite(x).all() for x in tracks)
    meters = dict(zip(LABELS,map(meter,paths)))
    data = compare(tracks,meters)
    write_json(out/'delta.json',dict(meters=meters,regions=data))
    write_json(out/'spots.json',spot_checks(tracks,meters))
    print(data['full'],flush=True)
    reel(tracks,out)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('inputs',type=Path,nargs=3,help='Original, previous, revision')
    p.add_argument('out',type=Path)
    args = p.parse_args()
    review(args.inputs,args.out)
