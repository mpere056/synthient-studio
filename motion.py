"""Stereo motion, sends and boundary-safe processing for float stems."""
import numpy as np
from scipy import signal

from blue_instruments import Blue, SR, filt
from players import curve


def split_drive(x, hz, amount):
    """Symmetric crossover. Subtract the low band and saturate the residual."""
    if not 65 <= hz <= 4000:
        raise ValueError('Use a crossover frequency from 65 to 4000 Hz')
    taps = signal.firwin(2*int(1.7*SR/hz)+1, hz, fs=SR)
    def low(y):
        return signal.oaconvolve(y, taps[:,None], mode='same', axes=0)
    bottom = low(x)
    high = signal.resample_poly(x-bottom,4,1,axis=0)
    high = np.tanh(high*10**(np.repeat(np.clip(amount,0,30),4)[:,None]/20))
    new = signal.resample_poly(high,1,4,axis=0)
    # Add only the high-frequency change back to the untouched signal.
    delta = new-(x-bottom)
    x += delta-low(delta)


def modulate(x, motion, sampled=False):
    """Curves in seconds relative to start of stem. A list or scalar per control."""
    unknown = set(motion)-{'cutoff', 'resonance', 'drive', 'width', 'pan', 'split_hz'}
    if unknown:
        raise ValueError(f'Unknown motion fields {unknown}')
    t = np.arange(len(x))/SR
    def lane(key, default=0):
        value = motion.get(key, default)
        return value if sampled and key in motion else curve(t, value)
    if 'split_hz' in motion:
        if 'drive' not in motion:
            raise ValueError('Use split_hz together with drive')
        split_drive(x, motion['split_hz'], lane('drive'))
    elif 'drive' in motion:
        drive = 10**(np.clip(lane('drive'), 0, 30)/20)
        up = signal.resample_poly(x, 4, 1, axis=0)
        up = np.tanh(up*np.repeat(drive, 4)[:, None])
        x[:] = signal.resample_poly(up, 1, 4, axis=0)
    if 'cutoff' in motion or 'resonance' in motion:
        # Blend neighboring fixed filters in log-frequency. No coefficient jumps
        # or state resets at note boundaries, even for rapid sweeps.
        cutoff = np.clip(lane('cutoff', 1400), 40, 17000)
        resonance = np.clip(lane('resonance'), 0, 1)
        coordinate = np.log2(cutoff/40)*6
        wet = np.zeros_like(x)
        for i in range(int(coordinate.min()), int(np.ceil(coordinate.max()))+1):
            weight = 1-np.abs(coordinate-i)
            ix = np.flatnonzero(weight > 0)
            if not len(ix):
                continue
            hz = min(18000, 40*2**(i/6))
            # Prime both filters before the first audible sample.
            span = slice(max(0, ix[0]-int(26*SR/hz)), ix[-1]+1)
            low = filt(x[span], hi=hz)
            band = signal.lfilter(*signal.iirpeak(hz, 4.5, SR), x[span], axis=0)
            wet[span] += (low+band*(3.3*resonance[span, None]))*weight[span, None].clip(0)
        x[:] = wet
    if 'width' in motion:
        mid = x.mean(axis=1, keepdims=True)
        x[:] = mid+(x-mid)*lane('width')[:, None]
    if 'pan' in motion:
        pan = np.clip(lane('pan'), -1, 1)
        x *= np.sqrt(np.column_stack((1-pan, 1+pan)))


def returns(room_in, echo_in, beat, loop, seed, rt=2.5, predelay=.021, damping=7400,
            delay=.75, feedback=.36, diffuse=.24):
    """Post-fader sends. Wrap the full convolution tail for a periodic score."""
    n = len(room_in)
    if not (.08 <= rt <= 15 and 0 <= predelay <= 1 and 260 < damping < SR/2
            and .005 <= delay*beat <= 8 and 0 <= feedback < .95 and 0 <= diffuse <= 1):
        raise ValueError('Invalid space parameters')
    echo = np.zeros_like(echo_in)
    step = round(beat*delay*SR)
    if echo_in.any():
        for j in range(1, 181):
            level = feedback**(j-1)
            at = j*step
            if level < .0001 or (not loop and at >= n):
                break
            src = echo_in[:, ::-1] if j%2 else echo_in
            if loop:
                echo += level*np.roll(src, at, axis=0)
            else:
                echo[at:] += level*src[:-at]
        echo = periodic(echo, lambda y: filt(y, 235, 5100), loop, .2)
    space = room_in+diffuse*echo
    if space.any():
        tail = int((rt+predelay+.2)*SR) if loop else 0
        wet = Blue(seed).room(np.pad(space, ((0, tail), (0, 0))), rt, predelay, damping)
        space = wet[:n].copy()
        if loop:
            for at in range(n, len(wet), n):
                part = wet[at:at+n]
                space[:len(part)] += part
    return echo, space


def periodic(x, processor, loop, pad):
    """Run stateful processors with circular history and post-roll."""
    if not loop:
        return processor(x)
    n = round(pad*SR)
    padded = np.pad(x, ((n, n), (0, 0)), mode='wrap')
    return processor(padded)[n:n+len(x)].copy()
