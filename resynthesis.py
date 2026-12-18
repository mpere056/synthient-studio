"""Trace stereo spectral ridges and resynthesize from a local control file."""
import argparse
from pathlib import Path

import numpy as np
from scipy import signal as sig, fft
from scipy.io import wavfile
from finish import SR as S, decode


def ms(x):return np.stack([(x[:,0]+x[:,1])*.5,(x[:,0]-x[:,1])*.5],axis=1)
def lr(x):return 2*ms(x)
def frames(x,n,h):
 return np.lib.stride_tricks.sliding_window_view(np.pad(x,(n//2,n//2)),n)[::h]
def spec(x,n,h):
 return fft.rfft(frames(x,n,h)*np.hanning(n))
def ola(z,n,h,N):
 w=np.hanning(n);a=fft.irfft(z)*w
 out=np.zeros(N+n); wt=out.copy()
 for j,b in enumerate(a):
  out[j*h:j*h+n]+=b;wt[j*h:j*h+n]+=w*w
 return (out/np.maximum(wt,1e-7))[n//2:n//2+N]
def group(n,edges):
 ind=np.unique(np.searchsorted(fft.rfftfreq(n,1/S),edges))
 ind=ind[ind<=n//2]
 return ind,np.repeat(np.arange(len(ind)),np.diff(np.r_[ind,n//2+1]))
def levels(z,ind):return np.sqrt(np.add.reduceat(abs(z)**2,ind,axis=1)+1e-19)
# Track frequency ridges in mid and side. No input phases stored.
def analyze(x,k):
 drum=k=='Drums'
 n,h,m=(1024,96,9) if drum else (4096,384,44)
 z=spec(x,n,h); amp=abs(z); f=np.arange(n//2+1)*S/n
 data=np.zeros((len(z),m,3),np.float32); nextid=0; old={}
 for j,a in enumerate(amp):
  p=sig.find_peaks(a,height=max(.001,a.max()*.012))[0]
  if drum and a[0]>a[1]:p=np.r_[1,p]
  p=p[f[p]<(700 if drum else 9000)];p=p[np.argsort(-a[p])[:m]]
  v=np.log(a+1e-10)
  freq=(p+.5*np.clip((v[p-1]-v[p+1])/(v[p-1]-2*v[p]+v[p+1]+1e-12),-1,1))*S/n
  if j:
   diff=np.angle(z[j,p]*z[j-1,p].conj()*np.exp(-2j*np.pi*f[p]*h/S))*S/(2*np.pi*h)
   freq=np.where(abs(f[p]+diff-freq)<.7*S/n,.7*(f[p]+diff)+.3*freq,freq)
  freqs={};used=set()
  for i,(b,q) in enumerate(zip(p,freq)):
   q=max(q,34)
   if any(abs(q-u)<S/n*.92 for u in freqs.values()):continue
   idx=min(old,key=lambda r:abs(old[r]-q),default=0)
   if not idx or abs(old[idx]-q)>max(1.85*S/n,q*.034):
    nextid+=1;idx=nextid
   else:del old[idx]
   freqs[idx]=q
   data[j,i]=idx,q,2*a[b]/np.hanning(n).sum()*2
  old=freqs
 # short-time energy trajectories including transient and noise colours
 n2,h2=(512,64) if drum or k=='FX' else (2048,256)
 ind,_=group(n2,np.r_[0,np.geomspace(80,21000,75)])
 return data,levels(spec(x,n2,h2),ind).astype('f')
def perform(data,energy,k,rng,N):
 drum=k=='Drums'; h=96 if drum else 384
 # Sine oscillators in uninterrupted trajectories, crossfade births/deaths.
 y=np.zeros(N+h); t=np.arange(h)/h; prev={}
 phases=rng.uniform(-np.pi,np.pi,int(data[:,:,0].max())+1)
 for j,row in enumerate(data):
  now={int(i):(float(f),float(a)) for i,f,a in row if i}
  if j:
   ids=list(prev.keys()|now.keys())
   if ids:
    a=np.array([prev.get(i,(now[i][0],0)) if i in now else prev[i] for i in ids])
    b=np.array([now.get(i,(a[l,0],0)) for l,i in enumerate(ids)])
    p=phases[ids,None]+(2*np.pi*h/S)*(a[:,0,None]*t+.5*(b[:,0]-a[:,0])[:,None]*t*t)
    y[(j-1)*h:j*h]=np.sum(np.sin(p)*(a[:,1,None]*(1-t)+b[:,1,None]*t),axis=0)
    phases[ids]+=np.pi*h/S*(a[:,0]+b[:,0])
  prev=now
 y=y[:N]
 n,h=(512,64) if drum or k=='FX' else (2048,256)
 ind,idx=group(n,np.r_[0,np.geomspace(80,21000,75)])
 z=spec(y,n,h);r=spec(rng.normal(size=N),n,h)
 # Add fresh air, consonants, snare and cymbal energy in unvoiced bands.
 level=levels(z,ind)
 ratio=np.clip(level/(energy+1e-7),0,1)
 if drum:ratio[:,ind*S/n>630]=0
 mix=np.sqrt(1-ratio**2)
 z=z+((energy*mix)/(levels(r,ind)+1e-8))[:,idx]*r
 for repeat in range(2):
  y=ola(z*(energy/levels(z,ind))[:,idx],n,h,N)
  if not repeat:z=spec(y,n,h)
 return y

def trace(audio, mode, path):
    if mode not in ("Music", "Drums", "FX"):
        raise ValueError("Unknown analysis mode")
    channels = ms(audio).T
    controls = {"mode": mode, "length": len(audio)}
    for i, x in enumerate(channels):
        controls[f"peaks{i}"], controls[f"bands{i}"] = analyze(x, mode)
    with Path(path).open("xb") as target:
        np.savez_compressed(target, **controls)


def synthesize(path, seed=42):
    rng = np.random.default_rng(seed)
    with np.load(path, allow_pickle=False) as controls:
        size = int(controls["length"])
        mode = str(controls["mode"])
        channels = [perform(controls[f"peaks{i}"], controls[f"bands{i}"],
                            mode, rng, size) for i in range(2)]
    return lr(np.column_stack(channels)).astype("float32")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    capture = commands.add_parser("trace")
    capture.add_argument("audio", type=Path)
    capture.add_argument("controls", type=Path)
    capture.add_argument("--mode", choices=["Music", "Drums", "FX"], default="Music")
    render = commands.add_parser("render")
    render.add_argument("controls", type=Path)
    render.add_argument("output", type=Path)
    render.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.command == "trace":
        audio = decode(args.audio, duration=31)
        if len(audio) > S * 30:
            parser.error("Split the input into excerpts of up to 30 seconds.")
        trace(audio, args.mode, args.controls)
    else:
        result = synthesize(args.controls, args.seed)
        with args.output.open("xb") as target:
            wavfile.write(target, S, result)
