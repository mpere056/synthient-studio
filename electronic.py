"""Continuous electronic voices for the Synthient Studio score engine."""
import numpy as np
from blue_instruments import SR, tline, sin, hz, mono, filt, exp

NAMES = ('ribbon','stack','sinebass','formant','roll')


def ramp(phase, step):
    # PolyBLEP softens the sharp edge of the saw at each phase wrap.
    u = phase % 1.
    return 2*u-1+np.maximum(1-u/step,0)**2-np.maximum(1-(1-u)/step,0)**2


def electronic(name, kit, note, duration, velocity, curve, bend=0, spread=19,
               shape=.5, color=0, attack=.003, release=.022, cycles=0,
               depth=.65, flutter=0, drive=2, grit=0, bite=0, expression=1, shell=None,
               diffuse=0):
    """Phase-continuous pitch and timbre. Times in seconds at the voice boundary."""
    if not (.0001 <= attack <= 4 and .001 <= release <= 5 and 0 <= spread <= 65
            and 0 <= cycles <= 128 and 0 <= depth <= 1 and 0 <= drive <= 24 and 0<=grit<=1):
        raise ValueError('Invalid electronic voice settings')
    t = tline(duration+release)
    env = np.clip(t/attack,0,1)*np.clip((duration+release-t)/release,0,1)**1.6
    env *= np.clip(curve(t,expression),0,2)
    if not 0 <= bite <= 1 or not 0 <= diffuse <= 1 or (shell is not None and (name!='roll' or not 0 <= shell <= 1)):
        raise ValueError('Use bite 0–1 or roll shell 0–1')
    pitch = note+curve(t,bend)+flutter*sin(5.05*t)
    step = hz(pitch)/SR
    ph = np.cumsum(step)
    hue = np.clip(curve(t,shape),0,1)
    if cycles:
        trem = .5-.5*np.cos(2*np.pi*cycles*t/duration)
        env *= 1-depth*trem
        hue = hue*(1-.7*trem)
    if name == 'sinebass':
        y = sin(ph)+hue*(.26*sin(ph*2)+.12*sin(ph*3))
    elif name == 'ribbon':
        # Phase stays continuous between consecutive pitches of a single line.
        pure = sin(ph+.005*kit.rand.uniform())
        m = sin(2*ph+.16*sin(ph))
        bright = np.tanh((pure+.23*m)*drive)+.22*ramp(ph,step)
        y = pure*(1-hue)+bright*hue
    elif name == 'stack':
        y = np.zeros((len(t),2))
        for j,det in enumerate([-1,.43,-.21,0,.24,-.56,.92]):
            r = 2**((det*spread+kit.rand.normal(0,.6))/1200)
            p = ph*r+kit.rand.uniform()+.018*sin(t*kit.rand.uniform(.3,1.2))
            saw = ramp(p,step*r)
            wave = saw-.52*hue*ramp(p+.38+.07*sin(t*.48),step*r)
            y += mono(wave,[-.95,.76,.56,0,-.55,-.8,.97][j])
        y = np.tanh(y*drive*.32)
        y = filt(y, max(34, hz(note)*.6), 14800)
        if bite:
            # Add air at the voice, so its level follows the articulation and the stereo field.
            edge = filt(y,5100,19400)
            air = np.column_stack([kit.noise(t,8200,19800) for _ in range(2)])
            y += bite*(edge*.65+air*(.079+.07*exp(t,.022))[:,None])
    elif name == 'formant':
        # Three pitch-independent vocal resonances. A moving resonant peak selects
        # different harmonics as the played note bends. Independent phase sub on its own track.
        vowel = np.clip(curve(t,color),0,3)
        peaks = [np.interp(vowel, [0,1,2,3], p) for p in
                 ([310,760,480,285],[815,1240,1820,2420],[2370,2700,2920,3500])]
        y = np.zeros_like(t)
        for k in range(2,min(120,1+int(6000/(step.min()*SR)))):
            freq = step*(SR*k)
            weight = 0
            for f, bw, level in zip(peaks,[75,130,185],[1,1,.58]):
                weight += level/(1+((freq-f)/bw)**2)
            y += sin(k*ph+(.14+.28*grit)*hue*sin(2*ph))*weight*np.clip((8000-freq)/1600,0,1)/k**.52
        # Bright high register and animated noise ride the vowel.
        y += (.23+.6*hue)*ramp(ph*2,step*2)+.11*kit.noise(t,2400,13000)*hue
        from scipy.signal import resample_poly
        y = resample_poly(np.tanh(resample_poly(y,3,1)*drive),1,3)
        y = filt(y,114,14200,3)
        if grit:
            # A moving comb above the bass. Keep the sub on a separate mono path.
            idx = np.arange(len(t))
            jitter = sin(ph*1.503+.115*sin(ph*2.2))
            rasp = filt(ramp(ph*2+.12*jitter,2*step)+.37*ramp(ph*4,4*step), 670, 9800)
            scatter = .02*kit.noise(t,1200,7200)
            def edge(sign):
                lag = 15+vowel*7+sign*(1.3+sin(1.63*t))+scatter*6
                comb = rasp-.88*np.interp(idx-lag,idx,rasp)
                return filt(comb+.27*kit.noise(t,2200,14700),690,15200)
            y = (1-.58*grit)*y[:,None]+grit*np.column_stack((edge(-1),edge(1)))
        if bite:
            if y.ndim==1:
                y = mono(y)
            # Spread a noisy consonant around a moving, pitched resonance.
            center = np.interp(vowel,[0,1,2,3],[760,1580,1810,3330])
            throat = np.zeros_like(t)
            for k in range(3,min(112,1+int(4700/(SR*step.min())))):
                f = k*SR*step
                w = 1/(1+((f-center)/(130+diffuse*260))**2)
                throat += w*sin(k*ph+.08*sin(1.51*ph)+.16*k)
            tone = filt(np.tanh(1.7*throat),390,14400)
            breath = np.column_stack([kit.noise(t,1700,18800) for _ in range(2)])
            y = (1-.48*bite)*y+bite*(.57*tone[:,None]+breath*(.09+.14*exp(t,.041))[:,None])
        if diffuse:
            # A less periodic bank for open vowels, with independent detuning per side.
            bed = np.zeros((len(t),2))
            for sign in (-1,1):
                p = ph*(1+sign*.009)+.042*sin(2.13*t+sign*.17)
                bed[:,int(sign>0)] = ramp(3*p,3*step)+ramp(5*p,5*step)+.8*ramp(7*p,7*step)
            grain = np.column_stack([kit.noise(t,440,14600) for _ in range(2)])
            bed = filt(np.tanh(1.6*bed+.52*grain),340,16500)
            if y.ndim==1:
                y = mono(y)
            y = (1-.85*diffuse)*y+diffuse*.61*bed
    elif shell is not None:
        # Short skin resonance with a separate snare wire decay.
        body = sin(ph)+.47*sin(1.51*ph)+.29*sin(2.14*ph)+.16*sin(3.26*ph)
        wire = kit.noise(t,1100,17000)*(.12*exp(t,.009)+shell*exp(t,.094))
        y = np.tanh(drive*(body*exp(t,.078)*(1-.64*shell)+wire))
    else:
        y = np.tanh((sin(ph+.56*(1-exp(t,.014)))+.25*sin(1.51*ph))*1.45)
        y += kit.noise(t,900,7500)*(.28+.64*hue)*exp(t,.036)
        y *= exp(t,duration*.48)
    return y*velocity*(env if y.ndim==1 else env[:,None])
