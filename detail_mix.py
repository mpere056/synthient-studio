"""Optional two-speed automation for aligned stereo long-form performances.

Slow log-spaced EQ and stereo balance, then short envelope trims across
three complementary bands. Only finite dB values are saved. No guide
samples, phases or Fourier coefficients are used during recall.
"""
import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d
from blue_instruments import Blue
from finish import SR, db, gain
from longform import frames, H, N, FREQ, WINDOW, place

MODE = 'detail-v1'
CENTERS = np.array([40,64,96,137,181,236,310,400,511,654,795,975,1210,
                    1500,1850,2300,2850,3550,4450,5500,6900,8660,10900,13900,18100])
EDGES = np.r_[0,np.searchsorted(FREQ,np.sqrt(CENTERS[1:]*CENTERS[:-1]))]
FAST = 256


def power(x):
    rows = []
    for _,z in frames(x):
        ms = np.stack([z[:,0]+z[:,1],z[:,0]-z[:,1]],axis=1)
        rows.append(np.add.reduceat(abs(ms)**2,EDGES,axis=2)/N**2)
    return np.concatenate(rows)


def eq_moves(x, guide):
    def smooth(z):
        e = gaussian_filter1d(power(z),.65,axis=0)
        return e+1e-11
    a,b = smooth(x),smooth(guide)
    summed = lambda e:e.sum(axis=1,keepdims=True)
    linked = db(summed(b))-db(summed(a))
    # Tether the side gain to total energy when either side is poorly defined.
    stereo = db(b+.014*summed(b))-db(a+.014*summed(a))
    moves = linked+np.clip(.88*(stereo-linked),-11,10)
    moves = gaussian_filter1d(moves,.55,axis=0)
    return np.round(np.clip(moves,-66,22),1)


def equalize(x, moves):
    out = np.zeros_like(x)
    # Interpolation matrix is fixed for all frames.
    basis = np.array([np.interp(np.log(np.maximum(FREQ,1)),np.log(CENTERS),v)
                      for v in np.eye(len(CENTERS))])
    for start,z in frames(x):
        first = (start+N-H)//H
        g = gain(np.einsum('ijk,kl->ijl',moves[first:first+len(z)],basis))
        mid = (z[:,0]+z[:,1])*.5*g[:,0]
        side = (z[:,0]-z[:,1])*.5*g[:,1]
        wet = np.fft.irfft(np.stack([mid+side,mid-side],axis=1),axis=2)*WINDOW*.5
        for j,block in enumerate(wet):
            place(out,block.T,start+j*H,False)
    return out


def split(x):
    def lowpass(n,cut):
        fir = signal.firwin(n,cut,fs=SR).astype(x.dtype)
        return signal.oaconvolve(x,fir[:,None],mode='same',axes=0)
    low = lowpass(257,370)
    body = lowpass(97,2100)
    return low,body-low,x-body


def envelopes(bands):
    levels = []
    for z,sigma in zip(bands,(1.48,.70,.52)):
        p = np.add.reduceat((z*z).mean(axis=1),np.arange(0,len(z),FAST))/FAST
        levels.append(db(gaussian_filter1d(p,sigma)+1e-10))
    return np.stack(levels,axis=1)


def process(x, guide=None, settings=None):
    """Return the processed bus and self-contained automation for the same performance."""
    if (guide is None)==(settings is None) or x.ndim!=2 or x.shape[1]!=2 or not len(x):
        raise ValueError('Use a stereo bus and exactly one guide or automation file')
    meta = dict(mode=MODE,sr=SR,frames=len(x),centers=CENTERS.tolist(),hop=H,fast=FAST)
    if guide is not None:
        if guide.shape!=x.shape or not np.isfinite(guide).all():
            raise ValueError('Guide must match the timeline')
        settings = dict(**meta,space_db=-21)
    if any(settings.get(k)!=v for k,v in meta.items()) or not -90<=settings['space_db']<=0:
        raise ValueError('Wrong automation layout, timeline or space level')
    def read(key,shape):
        a = np.asarray(settings[key],float)
        if a.shape!=shape or not np.isfinite(a).all() or np.max(abs(a))>90:
            raise ValueError('Invalid '+key)
        return a
    # A small, seeded room gives tails something to act on. Keep the direct sub dry.
    x = x+Blue(512).room(x,.33,.011,6450)*float(gain(settings['space_db']))
    if guide is not None:
        settings['eq_db'] = eq_moves(x,guide).tolist()
    moves = read('eq_db',((len(x)+H-1)//H+N//H-1,2,len(CENTERS)))
    bands = split(equalize(x,moves))
    if guide is not None:
        delta = envelopes(split(guide))-envelopes(bands)
        settings['trim_db'] = np.round(np.clip(.94*delta,-46,12),1).tolist()
    trim = read('trim_db',((len(x)+FAST-1)//FAST,3))
    knots = np.arange(len(trim))*FAST+(FAST-1)/2
    out = np.zeros_like(x)
    for i in range(0,len(x),SR*4):
        chunk = out[i:i+SR*4]
        for j,z in enumerate(bands):
            vol = gain(np.interp(i+np.arange(len(chunk)),knots,trim[:,j]))
            chunk += z[i:i+len(chunk)]*vol[:,None]
    return out,settings
