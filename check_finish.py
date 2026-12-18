"""Production smoke test. Uses only temporary outputs and synthesized test signals."""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from finish import ROOT,SR,load_json,stats

def run(*args):
    subprocess.run([sys.executable, str(ROOT/'finish.py'),*map(str,args)],check=True)

with tempfile.TemporaryDirectory() as folder:
    d=Path(folder)
    t=np.arange(2*SR)/SR
    tone=.14*np.sin(2*np.pi*440*t)
    wavfile.write(d/'tone.wav',SR,tone.astype('float32'))
    run('analyze',d/'tone.wav',d/'scan')
    r=load_json(d/'scan/analysis.json')
    assert r['pitch_class_weights']['A']>.95
    assert stats(np.stack((tone,-tone),axis=1))['mono_loss_db']<-60
    run('attach',ROOT/'example.json',d/'tone.wav',d/'linked.json','--at','1')
    run('build',d/'linked.json',d/'print','--stems')
    r=load_json(d/'print/report.json')
    assert r['master']['target_met'] and r['master']['after']['true_peak_dbtp']<=-1.2
    assert r['master']['duration_delta_samples']==0
    assert r['dialogue_contrast']['200-900']['overlap_windows']>0
    assert len(r['stems'])==7
    # The sum of exported float stems with project gain reconstructs the unprocessed bus.
    stems=sum(wavfile.read(d/'print'/(k+'.wav'))[1] for k in r['stems'])
    stems*=10**(load_json(d/'linked.json')['master']/20)
    assert np.allclose(stems,wavfile.read(d/'print/premaster.wav')[1],atol=1e-6)
    print('PASS: analysis, embedded track, voice/bed contrast, float stem reconstruction, mastering and file duration')
