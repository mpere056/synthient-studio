"""Build the offline browser bank entirely from local synthesis."""
import base64
import json
from pathlib import Path

import numpy as np
from blue_instruments import SR, tline, hz, filt, exp, a, sin
from players import play

MODES = {
    "piano": ([1, 2.001, 3.007, 4.015, 5.03, 6.05, 7.08, 8.12], 1.06),
    "glock": ([1, 2.76, 5.41, 8.93], 1.45),
    "celesta": ([1, 2, 4.08, 5.96, 9.23], 1.2),
    "marimba": ([1, 4, 9.91, 15.7], .34),
}


def key(name, note, duration):
    if name not in MODES:
        return play("reed" if name == "bassoon" else name, note, duration, .83, 85+note)
    ratios, decay = MODES[name]
    t = tline(duration)
    f = hz(note)
    x = sum(sin(f*r*t)*exp(t, decay/(1+.38*i))/(i+1)
            for i, r in enumerate(ratios) if f*r < .46*SR)
    if name == "piano":
        x += .22*sin(f*1.002*t)*exp(t, .83)
    return a(t, .0018)*x


def effects():
    rng = np.random.default_rng(711)
    # Material, pitch, decay time, noise band and number of impacts.
    impacts = {
        "tap": (550,.035,6200,1), "step": (99,.078,2900,2),
        "pat": (155,.045,1700,1), "powder": (360,.14,7600,7),
        "flump": (69,.19,980,1), "kaboom": (43,.62,560,3),
        "needles": (3200,.04,11000,12), "pop": (430,.043,1300,1),
        "boing": (218,.26,2200,1), "clatter": (749,.11,9100,6),
        "wood": (284,.072,3200,1), "brick": (167,.055,6300,2),
        "china": (1660,.21,8200,2), "metal": (712,.36,8100,1),
        "wall": (92,.116,850,1), "chair": (123,.071,3300,3),
        "teapot": (1239,.23,5700,3), "tick": (1630,.018,8800,1),
        "watch_tick": (2450,.012,11000,2), "click": (915,.013,6500,1),
        "knock": (326,.055,2300,2), "ice": (1820,.099,12000,4),
        "sleigh": (2830,.126,12500,5)
    }
    for name, (f, decay, cutoff, count) in impacts.items():
        t = tline(6*decay+.12*count)
        x = np.zeros_like(t)
        for j in range(count):
            u = np.maximum(0, t-j*rng.uniform(.07,.11))
            phase = f*rng.uniform(.94,1.06)*(u+.004*a(u,.018))
            if name == "boing":
                phase += 3*sin(12*u)*exp(u,.19)
            ring = sin(phase)+.49*sin(2.37*phase)+.26*sin(3.81*phase)
            noise = filt(rng.standard_normal(len(t)), 55, cutoff)
            wet = name in ("step","pat","powder","flump","kaboom","needles")
            x += a(u,.0006)*exp(u,decay)*(.12*ring+noise if wet else ring+noise*exp(u,.027))
        yield name, x
    for name, dur, low, high in [
        ("wind",12,65,840), ("indoors",12,90,460), ("roll",4,42,920),
        ("slide_off",1.2,460,5900), ("whoosh",.84,84,3700),
        ("cloth",.57,800,8000), ("pour",1.85,480,11300), ("sip",.4,940,5900)
    ]:
        t = tline(dur)
        x = filt(rng.standard_normal(len(t)), low, high)
        if name in ("pour","sip"):
            x += .32*sin(1780*t+3*sin(77*t)+sin(190*t))
        rate = {"roll":9,"cloth":4,"wind":.22,"indoors":.12}.get(name,1.4)
        yield name, x*(.76+.24*sin(rate*t))*np.sin(np.pi*t/dur)**(.3 if dur>=4 else 1.45)
    t = tline(.76)
    yield "bird", sin(2650*t+7*sin(5*t))*np.maximum(0,sin(4*t))**2
    yield "whistle", sin(1670*t-780*t*t)*np.sin(np.pi*t/.76)
    yield "creak", sin(280*t+115*t*t+sin(28*t))*(.6+.4*sin(31*t))*exp(t,.32)


def main():
    bank = {}

    def add(name, group, sound, note=60):
        x = np.asarray(sound)
        if x.ndim == 2:
            x = x.mean(axis=1)
        x = x.copy()
        x[:24] *= np.linspace(0, 1, 24)
        x[-960:] *= np.linspace(1, 0, 960)
        assert SR == 44100 and np.all(np.isfinite(x)) and np.max(abs(x)) > 0, name
        data = (x*(24000/np.max(abs(x)))).astype("<i2")
        entry = bank.setdefault(name, {"group":group, "samples":{}})
        entry["samples"][note] = base64.b64encode(data.tobytes()).decode()

    for name in "piano pizz guitar bassoon marimba glock celesta strings".split():
        duration = {"strings":4, "marimba":1.6, "pizz":1.6, "bassoon":1.6}.get(name,2.8)
        for note in range(36,91,6):
            add(name, "Keys", key(name,note,duration), note)
    sounds = dict(effects())
    for group, names in {
        "Rhythm":"sleigh tap",
        "Snow":"step pat powder flump roll kaboom slide_off needles",
        "Motion":"whoosh whistle pop boing clatter",
        "Props":"wood brick china metal wall cloth chair teapot pour tick watch_tick click creak knock ice sip",
        "Air":"wind indoors bird"
    }.items():
        for name in names.split():
            add(name, group, sounds.pop(name))
    count = sum(len(s["samples"]) for s in bank.values())
    assert not sounds and len(bank) == 42 and count == 114
    output = "globalThis.SynthientBank="+json.dumps(bank,separators=(",",":"))+";\n"
    Path(__file__).with_name("bank.js").write_bytes(output.encode("ascii"))
    print(len(bank),"sounds,",count,"samples")


if __name__ == "__main__":
    main()
