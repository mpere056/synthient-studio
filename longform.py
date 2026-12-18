"""Render sparse, long Cue scores a lane at a time. No embedded samples."""
import argparse
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d

from cue import Cue, place
from finish import SR, db, gain, master, output, phone_check, stats, write_json, load_json
from players import play, curve

# These are broad mix controls, not an audio representation. No pitch bins or phases are stored.
N = 4096
H = 1024
WINDOW = np.sqrt(np.hanning(N+1)[:-1])
FREQ = np.fft.rfftfreq(N,1/SR)
EDGES = [0, 80, 175, 365, 760, 1500, 3400, 7500, 22051]
CENTERS = np.array([45,114,260,522,1060,2240,5100,11200])


def frames(x):
    for i in range(-N+H,len(x),H*96):
        n = min(96, (len(x)-i+H-1)//H)
        end = i+(n-1)*H+N
        y = np.zeros((end-i,2))
        j,k = max(0,i),min(len(x),end)
        y[j-i:k-i] = x[j:k]
        windows = np.lib.stride_tricks.sliding_window_view(y,N,axis=0)[::H]
        yield i,np.fft.rfft(windows*WINDOW,axis=2)


def levels(x):
    bands = []
    edges = np.searchsorted(FREQ,EDGES[:-1])
    for _,z in frames(x):
        power = np.add.reduceat((np.abs(z)**2).mean(axis=1),edges,axis=1)
        bands.append(power/(N*N/4))
    return np.concatenate(bands)


def learn(x, target):
    """Print smooth EQ automation as dB moves, never audio. Preserve separate note controls."""
    if len(x)!=len(target) or target.shape!=x.shape:
        raise ValueError('Guide must be stereo with matching length')
    source = levels(x)
    goal = levels(target)
    raw = db(gaussian_filter1d(goal,1.15,axis=0)+1e-11)
    dry = db(gaussian_filter1d(source,1.15,axis=0)+1e-11)
    level = db(np.sum(10**(raw/10),axis=1))-db(np.sum(10**(dry/10),axis=1))
    diff = raw-dry
    moves = np.clip(.94*diff+.06*level[:,None],-58,19)
    moves = np.minimum(moves,level[:,None]+17)
    moves = gaussian_filter1d(np.clip(moves,-58,19),.75,axis=0)
    return dict(sr=SR, frames=len(x), hop=H, centers= CENTERS.tolist(),
                gain_db=np.round(moves,1).tolist())


def apply(x, automation):
    knots = np.asarray(automation['gain_db'])
    if (automation['frames']!=len(x) or automation['sr']!=SR or automation['hop']!=H or
        knots.shape!=((len(x)+H-1)//H+N//H-1,len(CENTERS)) or not np.isfinite(knots).all()):
        raise ValueError('Automation and timeline mismatch')
    logf = np.log(np.maximum(FREQ,1))
    y = np.zeros_like(x)
    for start,z in frames(x):
        first = (start+N-H)//H
        band = np.array([np.interp(logf,np.log(CENTERS),v) for v in knots[first:first+len(z)]])
        wet = np.fft.irfft(z*gain(band)[:,None,:],axis=2)*WINDOW*.5
        for j,block in enumerate(wet):
            place(y,block.T,start+j*H,False)
    return y


def print_parts(s,out):
    """Sparse bounce. Supported subset deliberately rejects effects it cannot print."""
    if s.loop or s.bus:
        raise ValueError('Use cue.py for looping or Cue bus inserts')
    mix = np.zeros((s.frames,2),dtype=np.float32)
    manifest = {}
    for i,(name,spec) in enumerate(s.tracks.items()):
        if any(spec[k] for k in ('room','echo','mix','motion','duck')):
            raise ValueError('Long scores use dry stems, pan, level and separate bus automation')
        stem = np.zeros_like(mix)
        for at,v,seed,e,controls in s._performance(name,spec):
            y = play(spec['instrument'],e['n'],e['length']*s.beat,v,seed,**controls)
            if y.ndim==1:
                y = y[:,None]
            place(stem,y,at,False)
        for offset in range(0,len(stem),SR*5):
            section = stem[offset:offset+SR*5]
            if not section.any():
                continue
            t = (np.arange(len(section))+offset)/(SR*s.beat)
            pan = np.clip(curve(t,spec['pan']),-1,1)
            vol = spec['db']+curve(t,spec['level'] or 0)
            section *= gain(vol[:,None])*np.sqrt(np.column_stack((1-pan,1+pan)))
        key = f'part-{i+1:02d}.wav'
        wavfile.write(out/key,SR,stem)
        mix += stem
        manifest[key] = dict(name=name, events=len(spec['events']), **stats(stem))
        print(key,name,len(spec['events']),flush=True)
    return mix,manifest


def render(score,folder,reference=None,automation=None,target=-12,detail=False):
    if reference and automation:
        raise ValueError('Choose a calibration reference or existing gain automation')
    out = output(folder)
    s = Cue(**load_json(score))
    write_json(out/'score.json',vars(s))
    mix,parts = print_parts(s,out)
    wavfile.write(out/'dry.wav',SR,mix)
    mixdown(s,out,mix,parts,reference,automation,target,detail)


def mixdown(s,out,mix,parts,reference=None,automation=None,target=-12,detail=False):
    from detail_mix import MODE, process
    if detail and not reference:
        raise ValueError('Use --detail with --reference. Saved automation selects its own mode.')
    if reference:
        rate,z = wavfile.read(reference)
        if rate!=SR or z.dtype!=np.int32:
            raise ValueError('Calibration expects a 44.1 kHz 24/32-bit PCM stereo WAV')
        guide = z.astype('float32')/2147483648.
        del z
        if detail:
            mix,gains = process(mix,guide=guide)
        else:
            gains = learn(mix,guide)
    elif automation:
        gains = load_json(automation)
        if gains.get('mode')==MODE:
            detail = True
            mix,_ = process(mix,settings=gains)
        elif 'mode' in gains:
            raise ValueError('Unknown mix version')
    else:
        gains = None
    if gains:
        write_json(out/'automation.json',gains)
        if not detail:
            mix = apply(mix,gains)
    # Avoid driving all the upper layers through the sub's saturation on detailed mixes.
    mix = mix*.57 if detail else np.tanh(mix*.76)
    wavfile.write(out/'premaster.wav',SR,mix)
    m = master(out/'premaster.wav',out/'master.wav',target,-1.2)
    rate,x = wavfile.read(out/'master.wav')
    if len(x)!=s.frames or rate!=SR:
        raise ValueError('Master length mismatch')
    phone_check(x.astype('float32')/2147483648.,out)
    write_json(out/'report.json',dict(parts=parts,markers_beats=s.markers,frames=s.frames,master=m))
    print(m['after'],m['target_met'],flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('score',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--reference',type=Path)
    p.add_argument('--automation',type=Path)
    p.add_argument('--lufs',type=float,default=-12)
    p.add_argument('--detail',action='store_true',help='Learn mid/side EQ and fast three-band trim')
    args = p.parse_args()
    render(args.score,args.output,args.reference,args.automation,args.lufs,args.detail)
