"""Physical and additive voices for Synthient Studio. All excitation is generated locally."""
import numpy as np
from scipy import signal
import electronic

from blue_instruments import Blue, SR, a, bell, exp, filt, hz, low, mono, rhodes, sin, tline, voice


def curve(t, points, smooth=True):
    """A constant or increasing [time, value] pairs. Hold both endpoints."""
    p = np.asarray(points, dtype=float)
    if not np.isfinite(p).all():
        raise ValueError('Nonfinite curve')
    if p.ndim == 0:
        return np.full_like(t, p.item(), dtype=float)
    if p.ndim != 2 or p.shape[1] != 2 or not len(p) or (np.diff(p[:, 0]) <= 0).any():
        raise ValueError('Use increasing time/value pairs')
    if not smooth or len(p) == 1:
        return np.interp(t, *p.T)
    i = np.clip(np.searchsorted(p[:, 0], t)-1, 0, len(p)-2)
    u = np.clip((t-p[i, 0])/(p[i+1, 0]-p[i, 0]), 0, 1)
    return p[i, 1] + u*u*(3-2*u)*(p[i+1, 1]-p[i, 1])


def envelope(t, gate, attack, release):
    return a(t, attack)*np.clip(1-np.maximum(t-gate, 0)/release, 0, 1)**2


def chamber(kit, kind, note, gate, velocity, bend=0, vibrato=1, expression=1):
    """Perform one connected phrase with a single excitation per player."""
    string = kind in ('strings', 'spiccato', 'marcato')
    short = kind == 'spiccato'
    if short:
        gate = min(.135, gate)
    attack, release = {
        'strings': (.069, .38), 'marcato': (.012, .18), 'spiccato': (.005, .115),
        'horn': (.038, .22), 'reed': (.016, .1), 'flute': (.034, .16),
        'glide': (.026, .46)
    }[kind]
    t = tline(gate+release)
    pitch = note+curve(t, bend)
    strength = np.clip(velocity*curve(t, expression), 0, 1)
    y = np.zeros((len(t), 2))
    # Each desk has its own timing, bow pressure, pitch drift and vibrato onset.
    desks = [-.84, -.32, .24, .8] if string else [0]
    for pan in desks:
        r = kit.rand
        delay = r.uniform(0, min(gate*.12, .014)) if string else 0
        u = np.maximum(0, t-delay)
        motion = sin(t*r.uniform(.35, .75)+r.random())
        vib = sin(t*r.uniform(4.7, 5.8)+r.random())*a(np.maximum(u-.11, 0), .23)
        cents = (r.normal(0, 4) if string else 0) + 3*motion
        cents += (18 if string else 10)*vib*vibrato
        cents -= (24 if kind == 'horn' else 8)*exp(u, .026)
        f = hz(pitch+cents/100)
        ph = np.cumsum(f)/SR + r.random()
        tone = np.zeros_like(t)
        bite = exp(u, .065) * (1 if short or kind == 'marcato' else .22)
        bright = .35+strength*.78+.26*bite
        for k in range(1, min(30, int(15000/f.min())+1)):
            if kind == 'glide' and k > 5:
                break
            freq = f*k
            if string:
                color = .65+1.22*np.exp(-((freq-510)/205)**2)+.94*np.exp(-((freq-2460)/870)**2)
                amp = color*np.exp(-freq/(4050*bright))/k**.97
            elif kind == 'horn':
                amp = (1+1.3*np.exp(-((freq-860)/435)**2))*np.exp(-freq/(1600*bright**2))/k**.72
            elif kind == 'reed':
                amp = (1 if k%2 else .22)*np.exp(-freq/(2900*bright))/k**.78
            elif kind == 'flute':
                amp = np.exp(-(k-1)*1.23/bright)
            else:
                amp = np.exp(-(k-1)*1.38/bright)
            tone += sin(k*ph)*amp*np.clip((17500-freq)/3000, 0, 1)
        breath = kit.noise(t, 1300, 5700)
        tone += breath*((.049 if kind == 'flute' else .009)+.048*bite)
        loud = envelope(u, gate, attack, release)*strength*(.93+.06*motion+.19*bite)
        if short:
            loud *= exp(u, .085)
        y += mono(tone*loud, pan)
    return y/np.sqrt(len(desks))


def pluck(kit, kind, n, d, v):
    # Fractional-delay feedback string with position-dependent pick cancellation.
    f = hz(n)
    t = tline(d+.18)
    period = SR/f
    length = int(period-.5)
    frac = period-.5-length
    ap = (1-frac)/(1+frac)
    pick = kit.rand.uniform(.16, .29)
    impulse = kit.rand.standard_normal(length)
    impulse -= .93*np.roll(impulse, round(length*pick))
    impulse = filt(impulse, hi=1400+v*8200, order=1)
    x = np.zeros_like(t)
    x[:length] = impulse[:len(x)]
    decay = (.54 if kind == 'pizz' else 2.85)*kit.rand.uniform(.87, 1.12)
    den = np.zeros(length+3)
    den[:2] = [1, ap]
    den[length:] -= np.convolve([ap, 1], [.5, .5])*10**(-3/(f*decay))
    x = signal.lfilter([1, ap], den, x)
    box = x*.7
    for freq, q, level in [(111, 3, .72), (260, 5, .82), (510, 3, .48)]:
        box += level*signal.lfilter(*signal.iirpeak(freq, q, SR), x)
    # Keep the attack loudness consistent without eliminating pick variation.
    rms = np.sqrt(np.mean(box[:round(.075*SR)]**2))
    box *= (.29/max(.025, rms))**.72
    if kind == 'pizz':
        box = filt(box, 55, 740+960*v)
        box += .54*sin(f*t)*exp(t,.086)
    return box*envelope(t, d, .003 if kind=='pizz' else .0013, .17)


def growl(n, d, v, bend=0, vowel=0, drive=12, sub=.6, upper=1, edge=.17):
    """Moving resonances sampled at each harmonic. Keep the low fundamental clean."""
    t = tline(d+.075)
    f = hz(n+curve(t, bend))
    ph = np.cumsum(f)/SR
    shape = np.clip(curve(t, vowel), 0, 3)
    # Parallel formants, interpolated between four vowel colors.
    centers = [np.interp(shape, [0, 1, 2, 3], seq) for seq in
               ([320, 790, 410, 300], [780, 1210, 1910, 2480], [2360, 2650, 2990, 3380])]
    x = np.zeros_like(t)
    for k in range(2, min(144, int(10600/f.min())+1)):
        freq = k*f
        emphasis = edge*(.35+.65*v)
        for center, level, width in zip(centers, [1, .82, .5], [92, 151, 205]):
            emphasis += level/(1+((freq-center)/width)**2)
        x += sin(k*ph)*emphasis/k**.66*np.clip((14400-freq)/2400, 0, 1)
    # Distortion runs before the downsampling filter at four times the mix rate.
    high = signal.resample_poly(x, 4, 1)
    high = np.tanh(high*10**(np.clip(drive, 0, 30)/20))
    high = filt(signal.resample_poly(high, 1, 4), 122, 12000, 3)
    return (upper*high+sub*sin(ph))*envelope(t, d, .003, .074)


VOICES = ('keys','bass','lead','pad','bell','kick','snare','hat','pizz','guitar',
          'strings','marcato','spiccato','horn','flute','reed','glide','growl','pulse') + electronic.NAMES


def play(name, note, seconds, velocity, seed, **controls):
    if name not in VOICES or not 12 <= note <= 108 or not .001 <= seconds <= 300 or not 0 <= velocity <= 1:
        raise ValueError(f'Invalid instrument or event {name, note, seconds, velocity}')
    kit = Blue(seed)
    n, d, v = note, seconds, velocity
    if 'bend' in controls:
        bends = np.asarray(controls['bend'],dtype=float)
        if bends.ndim==2:
            bends = bends[:,1]
        if not np.all((bends+n>=12)&(bends+n<=108)):
            raise ValueError('Bends must stay within MIDI 12–108')
    if name in electronic.NAMES:
        return electronic.electronic(name,kit,n,d,v,curve,**controls)
    if name == 'growl':
        return v*growl(n, d, v, **controls)
    if name in ('strings','marcato','spiccato','horn','flute','reed','glide'):
        return chamber(kit, name, n, d, v, **controls)
    if name in ('lead','bass'):
        glide = controls.pop('glide', 0)
    if controls:
        raise ValueError(f'Unknown {name} controls {list(controls)}')
    if name == 'kick':
        x = kit.kickdrum()
    elif name == 'snare':
        x = kit.snap()
    elif name == 'hat':
        x = kit.hat(np.clip(d/4, .012, .14))
    elif name == 'bass':
        x = low(n, d, glide)
    elif name == 'keys':
        x = rhodes(n, d, v)
    elif name == 'pad':
        x = kit.ensemble(n, d)
    elif name == 'lead':
        x = voice(n, d, v, glide)
    elif name == 'bell':
        x = bell(n)
    elif name == 'pulse':
        t = tline(d+.125)
        ph = hz(n)*t
        x = sin(ph+.27*v*exp(t, .09)*sin(2*ph))+.48*sin(2*ph)+.26*sin(5*ph)
        x *= envelope(t, d, .003, .12)*exp(t, .074)
    else:
        x = pluck(kit, name, n, d, v)
    return v*x
