"""Regression checks for continuous control, deterministic instrument and loop prints."""
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy.io import wavfile

from cue import Cue, place
from finish import ROOT, SR, decode, load_json, process
from players import VOICES, play
from motion import returns


def rejects(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError('Invalid setting accepted')


for name in VOICES:
    x = play(name, 54, .18, .77, 42)
    assert np.isfinite(x).all() and abs(x).max()>.001, name
    assert np.array_equal(x, play(name, 54, .18, .77, 42)), name

s = play('strings', 60, 5, .72, 77)
assert np.std(s[4*SR:5*SR])>.01 and np.std(s[:,0]-s[:,1])>.01
assert not np.array_equal(play('guitar', 60,.3,.7,8), play('guitar',60,.3,.7,9))
assert not np.allclose(play('keys',60,.4,.4,2)*2, play('keys',60,.4,.8,2))
clean = play('growl',36,.58,.8,4,upper=0)
assert np.array_equal(clean, play('growl',36,.58,.8,4,upper=0,drive=20,vowel=2.4))
assert not np.allclose(play('growl',36,.52,.81,4), play('growl',36,.52,.81,4,vowel=2.5))
rejects(lambda: play('reed',60,1,.5,7,bend=-85))

t = np.arange(SR)/SR
pure = np.tile((.18*np.sin(2*np.pi*43*t))[:,None], (1,2))
distorted = pure.copy()
process(distorted, {'motion':{'drive':18, 'split_hz':250}})
assert np.std((pure-distorted)[2000:-2000])<1e-4
bright = np.tile((.2*np.sin(2*np.pi*2350*t))[:,None], (1,2))
process(bright, {'motion':{'cutoff':[[0,200],[1,6900]],'resonance':.3}})
assert bright[-2000:].std()>20*bright[:2000].std()
rejects(lambda: process(pure.copy(),{'motion':{'wrong':1}}))

# A boundary-spanning note and tail must survive exactly once.
x = np.zeros(10)
place(x, np.arange(1.,14.), -2, True)
assert np.allclose(x,[16,4,5,6,7,8,9,10,12,14])
dry = np.zeros((SR,2))
dry[-1,0] = 1
echo,room = returns(dry, dry, .5, True, 4, rt=.72)
assert echo[:SR//2,1].any() and room[:SR//2].any()
_,long_room = returns(np.tile(dry,(3,1)), np.tile(dry,(3,1)), .5, False, 4, rt=.72)
# Only the first three passes of delay are present in the linear print.
assert np.max(abs(room-long_room[2*SR:])) < .01

c = Cue('Recall',144,7,seed=9,meter_beats=7,loop=True,space={'rt':1.4})
c.track('Pluck','guitar',db=-12,echo=.21,room=.18,groove={'ms':[0,9,1,11],'jitter_ms':2})
c.track('Solo','glide',duck=['Pluck',3,.072],motion={'cutoff':[[0,400],[3,2800],[7,400]]})
c.phrase('Pluck',[(0,[55,62],.4,.66),(6.75,56,.52,.58)],spread_ms=5)
c.line('Solo',.1,6.3,[(0,64),(2,67,.5),(5,62,.35)],.61)
assert c.bar(1)==7
rejects(lambda:c.line('Solo',0,1,[(0,52),(.9,55,.28)]))
with tempfile.TemporaryDirectory() as temp:
    out = Path(temp)/'new'
    r = c.print(out, studio=True)
    m = r['master']
    assert m['target_met'] and m['after']['true_peak_dbtp']<=-1.2 and not m['duration_delta_samples']
    assert m['seam_step'] < m['step_p999']
    assert len(decode(out/'three-passes.wav'))==3*c.frames
    rerender,_ = Cue(**load_json(out/'score.json')).render()
    assert np.array_equal(sum(rerender.values()),wavfile.read(out/'premaster.wav')[1])
    for k,info in r['stems'].items():
        assert np.array_equal(rerender[info['name']], wavfile.read(out/(k+'.wav'))[1])
    subprocess.run(['node',ROOT/'render.js',out/'studio.local.json',out/'preview.wav'],check=True)
    assert abs(len(decode(out/'preview.wav'))-c.frames)<=1
print(f'PASS: {len(VOICES)} voices, long stereo sustain, variation, sub isolation, automation, wrap, stems, Studio and recall')
