"""Source-independent checks for the long-form renderer, resynthesis and EQ automation."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.io import wavfile

from cue import Cue
from finish import SR, write_json
from longform import apply, learn, render, H, N, CENTERS
from detail_mix import process, split, equalize, CENTERS as DETAIL_CENTERS


def test():
    s = Cue('longform',144,572,seed=319)
    assert s.frames == 10510500 and s.beats == 572
    c = Cue('test',144,6,seed=17)
    c.track('tone','ribbon',db=-11)
    c.line('tone',0,3,[(0,74),(.5,70,.12),(1,74,.14)],shape=.15)
    c.track('bass','formant',db=-12)
    c.note('bass',3,31,2.8,grit=.58,color=[[0,.2],[1.5,2],[2.8,.65]])
    rng = np.random.default_rng(107)
    for n in [1,234,1024,8401,SR*3]:
        x = rng.standard_normal((n,2)).astype('float32')*.03
        flat = dict(sr=SR,frames=n,hop=H,
                    gain_db=np.zeros(((n+H-1)//H+N//H-1,len(CENTERS))))
        assert np.allclose(apply(x,flat),x,atol=2e-7)
        assert np.allclose(apply(x,learn(x,x)),x,atol=2e-7)
        moves = np.zeros(((n+H-1)//H+N//H-1,2,len(DETAIL_CENTERS)))
        assert np.allclose(equalize(x,moves),x,atol=2e-7)
        assert np.allclose(sum(split(x)),x,atol=2e-7)
    y,settings = process(x,guide=x*.65)
    assert np.array_equal(process(x,settings=settings)[0],y)
    assert np.all(np.isfinite(y))
    for bad in [dict(settings,frames=0), dict(settings,trim_db=[[float('nan')]]),
                dict(settings,centers=[])]:
        with np.testing.assert_raises(ValueError):
            process(x,settings=bad)
    with TemporaryDirectory() as temp:
        d = Path(temp)
        write_json(d/'score.json',vars(c))
        sample = rng.normal(0,.04,(c.frames,2))
        wavfile.write(d/'guide.wav',SR,(sample*2**31).astype('int32'))
        render(d/'score.json',d/'first',reference=d/'guide.wav')
        render(d/'score.json',d/'second',automation=d/'first/automation.json')
        for name in ['part-01.wav','part-02.wav','master.wav','premaster.wav']:
            assert (d/'first'/name).read_bytes()==(d/'second'/name).read_bytes()
    print('PASS: score duration, overlap-add boundaries, source-free recall and calibrated master')


if __name__ == '__main__':
    test()
