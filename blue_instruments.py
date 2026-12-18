"""Original 44.1 kHz voices. Note gates in seconds. Use one Blue instance per seed."""
import numpy as np
from scipy import signal

SR=44100
tau=2*np.pi

def tline(seconds):return np.arange(round(seconds*SR))/SR
def hz(n):return 440*2**((n-69)/12)
def filt(x,low=None,hi=None,order=2):
    kind='bandpass' if low and hi else ('highpass' if low else 'lowpass')
    return signal.sosfilt(signal.butter(order,[low,hi] if low and hi else low or hi,btype=kind,fs=SR,output='sos'),x,axis=0)
def exp(t,dt):return np.exp(-t/dt)
def a(t,dt):return 1-exp(t,dt)
def sin(x):return np.sin(tau*x)
def mono(x,pan=0):
    return np.column_stack((x*np.sqrt(1-pan),x*np.sqrt(1+pan)))
def safeend(x):
    n=min(500,len(x))
    x[-n:]*=np.linspace(1,0,n)
    return x
def low(n,length,glide):
    t=tline(length+.19)
    freq=hz(n)*2**((glide*exp(t,.046)+.24*exp(t,.01))/12)
    ph=np.cumsum(freq)/SR
    x=sin(ph)+.36*sin(2*ph)+.215*sin(3*ph)+.077*sin(4*ph-.1)*exp(t,.25)
    x+=.105*sin(5*ph+.12)*exp(t,.21)+.091*sin(6*ph)*exp(t,.16)
    x=np.tanh(1.1*x)*(.58+.42*exp(t,.18))*a(t,.009)*exp(np.maximum(t-length,0),.036)
    return safeend(x)
# electric piano with velocity-dependent tine bite and slow beating between modes
def rhodes(n,d,v):
    t=tline(d+.72);f=hz(n)
    z=f*t
    idx=v*(1.45*exp(t,.08)+.45*exp(t,.53))
    y=sin(z+.15*idx*sin(2*z+.07))+.13*sin(2.001*z+.03)+.055*sin(3.005*z+.03)
    y+=.27*sin(z*1.0018+.16)+.055*sin(7.005*z)*exp(t,.10)*v
    x=y*(.65*exp(t,.55)+.35*exp(t,2))*a(t,.004)*exp(np.maximum(t-d,0),.12)
    return safeend(x)
# Plucked saw stack. The upper partials decay independently of the body.
def voice(n,d,v,glide):
    t=tline(d+.74);y=np.zeros((len(t),2));f=hz(n)/2
    for j,(pan,det) in enumerate([(-.92,-14),(.92,14),(-.52,7),(.56,-7),(0,0)]):
        freq=f*2**((glide*exp(t,.031)+.115*a(t,.22)*sin(5.4*t+.034*j)+det*.01)/12)
        ph=np.cumsum(freq)/SR+(.018,.08,-.05,.02,.0)[j]
        tone=0
        for k in range(1, min(20,int(16500/f))):
            bright=exp(t,(.24+d*.42)/k**.87)
            tone+=sin(ph*k)*bright*(.83 if k%2 else 1.04)/k**.97
        y+=mono(tone,pan)
    ph=f*t*2+.018*sin(t*5)
    y+=mono(1.18*sin(ph+.16*v*exp(t,.095)*sin(ph*2)),0)
    amp=(.21*exp(t,.12)+.79*exp(t,1.23))*a(t,.006)*exp(np.maximum(t-d,0),.075)
    return np.tanh(y*.36)*amp[:,None]
def bell(n):
    t=tline(1.6);z=hz(n)*t
    return safeend((sin(z)*exp(t,.38)+.23*sin(z*2.005)*exp(t,.17)+.12*sin(z*3.99)*exp(t,.08)+.17*sin(z*2.76)*exp(t,.068))*a(t,.003))

class Blue:
    def __init__(self,seed=3368):
        self.rand=np.random.default_rng(seed)

    def noise(self,t,lo,hi):
        y=filt(self.rand.standard_normal(len(t)),lo,hi)
        return y/(np.std(y)+1e-9)
    def room(self,x,rt,delay=.018,hi=8000):
        # Decorrelated stereo late field with a few discrete early reflections.
        if rt < .08 or delay < 0:raise ValueError("Use rt >= .08 and delay >= 0")
        t=tline(rt);out=np.zeros_like(x)
        for i in range(2):
            ir=self.rand.normal(size=len(t))*a(t,.028)*exp(t,rt/6.9)
            ir/=np.linalg.norm(ir)
            for d,v in ((.003,.23),(.014,.18),(.022,.14),(.038,.12)):
                ir[round((d+.002*i)*SR)]+=v
            y=signal.oaconvolve(.67*x[:,i]+.33*x[:,1-i],ir)
            start=int(delay*SR)
            if start < len(x):out[start:,i]=y[:len(x)-start]
        return filt(out,240,hi)
    def kickdrum(self):
        t=tline(.48)
        phase=48*t+2.8*a(t,.023)+.62*a(t,.003)
        x=sin(phase)*exp(t,.108)+.13*sin(phase*2-.15)*exp(t,.068)
        x+=.16*self.noise(t,1250,4600)*exp(t,.006)+.14*sin(phase*5)*exp(t,.014)
        return safeend(np.tanh(x*1.62)*a(t,.00042)*exp(np.maximum(t-.16,0),.074))
    def snap(self):
        t=tline(.3)
        p=183*t+.32*a(t,.012)
        x=(sin(p)+.5*sin(p*1.52))*exp(t,.041)
        for gap,loudness in [(0,.78),(.009,.65),(.018,1)]:
            u=np.maximum(0,t-gap)
            x+=loudness*self.noise(t,1000,11400)*a(u,.00045)*(.41*exp(u,.042)+.49*exp(u,.007))
        return safeend(filt(np.tanh(x*.95)*a(t,.0006),135,13800))
    def hat(self,dt):
        t=tline(dt*6)
        x=.87*self.noise(t,7300,16300)+.13*self.noise(t,3900,8000)
        x+=.17*(sin(t*8131)+sin(t*11483)+sin(t*6854))
        return safeend(a(t,.00075)*x*(.66*exp(t,dt)+.34*exp(t,.004)))
    # warm, slowly breathing unison layer with independent voice leading
    def ensemble(self,n,d):
        t=tline(d+.82)
        y=np.zeros((len(t),2))
        for pan,cents in [(-.83,-8),(.9,7),(.1,-1)]:
            p=hz(n)*2**(cents/1200)*t+.041*sin(t*self.rand.uniform(.35,.7)+self.rand.uniform())+self.rand.uniform()
            y+=mono(signal.sawtooth(tau*p,.04),pan)
        y=filt(y,149,3400)
        return y*(a(t,.145)*exp(np.maximum(t-d,0),.208))[:,None]
