"""Isolate phrasing from patch and tempo changes in three original studies."""
from pathlib import Path
import argparse

import numpy as np
from scipy.io import wavfile

from cue import Cue
from finish import SR, decode, gain, load_json, meter, output, write_json

HERE = Path(__file__).resolve().parent


def window(s):
    # Keep the entire kit and the sung line. Play through the bar instead of
    # restarting the same comp, picking figure and bass pattern every time.
    for name in ('Velvet','Bass','Pick'):
        s.tracks[name]['events'] = []
    # Gm9 / C9 / Fmaj9 / Bbmaj9. Keep a few upper voices ringing.
    s.phrase('Velvet', [
        (0,[53,57,62],1.62,.65), (.04,65,2.2,.46),
        (1.78,[57,62],.42,.38), (2.52,[53,57,62],1.33,.56),
        (3.79,[52,58],1.86,.55), (3.96,[62,67],2.23,.51),
        (5.79,[52,58,62],.48,.46), (6.56,[58,62,67],1.16,.52),
        (7.78,[52,57],2.41,.53), (8,[55,60],1.35,.55),
        (9.84,[55,60,64],.42,.46), (10.5,[52,55,57,60],1.35,.52),
        (11.86,[50,53],2.6,.5), (12.01,[57,60],1.66,.6),
        (14.27,[53,57,60],1.69,.58), (15.72,62,.47,.46)
    ], spread_ms=9)
    s.phrase('Bass', [
        (0,31,1.57,.92),(1.75,43,.45,.61),(2.5,38,.79,.74),(3.38,37,.48,.61),
        (4,36,1.75,.87),(6.25,43,.69,.71),(7.48,28,.44,.65),
        (8,29,1.62,.96),(9.75,41,.49,.67),(10.5,36,.71,.76),
        (11.29,34,.62,.59)
    ])
    # Short answers in the holes, then let the picked voice take over.
    s.phrase('Pick', [
        (.51,[69,74],.47,.58),(1.71,77,.36,.54),(2.43,74,.28,.49),
        (3.28,69,.31,.43),(4.54,[70,74],.77,.49),
        (5.4,79,.29,.57),(6.76,[70,76],.54,.57),(7.21,74,.43,.42),
        (8.52,[69,72],.59,.53),(9.56,76,.33,.6),(10.27,72,.43,.41),
        (11.78,69,.65,.55),(12.29,72,.56,.78),(12.91,77,.94,.7),
        (13.81,76,.42,.51),(14.32,[69,74],.69,.68),(15.24,72,.42,.59),
        (15.58,69,.35,.45)
    ],spread_ms=11)


def glass(s):
    # Retain every pad event. Let the melody and answers cross its changes.
    for name in ('Slide','Reflection'):
        s.tracks[name]['events'] = []
    s.line('Slide',.10,4.73,[(0,57),(.54,61,.38),(1.86,64,.26),(3.04,62,.48)],.7,
           expression=[[0,.9],[1.1,1],[2,.6],[3.48,.95],[4.73,.27]],vibrato=.62)
    s.line('Slide',5.27,1.87,[(0,57),(.26,53,.46)],.57,
           expression=[[0,.67],[.54,1.03],[1.87,.22]],vibrato=.62)
    s.line('Slide',7.59,5.14,[(0,55),(1.05,59,.61),(1.87,60,.16),
                                 (3.27,64,.31),(4.04,61,.6)],.69,
           expression=[[0,.31],[.82,.95],[2.41,.66],[3.6,1],[5.14,.28]],vibrato=.62)
    s.line('Slide',13.14,2.29,[(0,52),(.82,57,.69)],.64,
           expression=[[0,.77],[1.42,1],[2.29,.48]],vibrato=.62)
    s.phrase('Reflection', [
        (.63,78,1.92,.58),(2.5,73,1.1,.57),(3.66,69,1.73,.54),
        (4.57,74,1.87,.76),(6.94,69,1.37,.63),(7.46,65,1.06,.47),
        (9.06,72,2.15,.52),(10.51,76,1.3,.68),(12.65,73,1.42,.78),
        (14.81,69,1.42,.56),(15.57,73,1.41,.46)
    ])


def downshift(s):
    # An unshifted electronic grid. Sustain the low part through the syllables.
    for name in ('Throat','Answers','Sides'):
        s.tracks[name]['events'] = []
    for i,n in enumerate([29,32,27,24]):
        b = i*4
        # Two-bar contour. Hold the clean oscillator through each growl change.
        s.note('Throat',b,n,3.94,.9,sub=1.05,upper=0)
        if i%2==0:
            s.note('Throat',b,n,1.37,.83,sub=0,drive=14,edge=.25,
                   vowel=[[0,.1],[.37,1.45],[1.29,.22]])
            s.note('Throat',b+1.5,n+12,.36,.57,sub=0,vowel=2.3,drive=18)
            s.note('Throat',b+2,n,1.59,.8,sub=0,vowel=[[0,1.4],[.25,3],[1.53,.08]],
                   bend=[[0,7],[.38,0],[1.15,0],[1.58,-2]],drive=17)
            s.note('Sides',b+.25,n+12.12,1.38,.61,sub=0,drive=19,vowel=1.2)
            s.note('Answers',b+3.25,n+36,.48,.79,glide=-2)
            s.note('Answers',b+3.75,n+43,.67,.72)
        else:
            s.note('Throat',b,n,1.96,.71,sub=0,vowel=[[0,.04],[.74,.93],[1.93,.21]],drive=20,edge=.36)
            s.note('Sides',b,n+11.9,2,.63,sub=0,drive=20,vowel=[[0,2],[1.92,.6]])
            for j in range(2 if i==1 else 3):
                s.note('Throat',b+2+j*.25,n+12,.21,.62,sub=0,vowel=2.8-j*.8,drive=14)
            s.note('Throat',b+2.75,n,1.21,.84,sub=0,drive=18,edge=.28,
                   vowel=[[0,.09],[.71,1.26],[1.2,.3]],bend=[[0,0],[.5,0],[1.2,-5 if i==1 else 5]])
            s.note('Sides',b+3,n+12,1,.56,sub=0,vowel=1.6,drive=19)


def compare(root):
    timeline, cuts = [], []
    for name, edit in [('window',window),('glass',glass),('downshift',downshift)]:
        source = HERE/'Studies-print'/name
        s = Cue(**load_json(source/'score.json'))
        edit(s)
        s.print(root/name)
        unchanged = dict(window=['01-Kick','02-Snap','03-Top','07-Hook'],
                         glass=['02-Haze'],downshift=['01-Kick','02-Snap','03-Top'])
        for stem in unchanged[name]:
            a,b = [wavfile.read(d/(stem+'.wav'))[1] for d in (source,root/name)]
            assert np.array_equal(a,b), 'Control stem changed: '+stem
        for version,folder in [('original',source),('rephrased',root/name)]:
            file = folder/'master.wav'
            x = decode(file).copy()
            assert len(x) == s.frames
            # Attenuate to the same listening level. Short fades on the listening copy only.
            level = meter(file)['lufs']
            x *= gain(-16-level)
            x[:100] *= np.linspace(0,1,100)[:,None]
            x[-2205:] *= np.linspace(1,0,2205)[:,None]
            cuts.append(dict(start=sum(map(len,timeline))/SR, title=s.title, version=version,
                             source_lufs=level))
            timeline.extend([x,np.zeros((SR,2),dtype=np.float32)])
    sample = np.concatenate(timeline[:-1])
    assert np.abs(sample).max()<1
    pcm = np.rint(32767*sample).astype('<i2')
    wavfile.write(root/'Phrasing.wav',SR,pcm)
    for i,name in enumerate(('window','glass','downshift')):
        start = round(cuts[2*i]['start']*SR)
        end = round(cuts[2*i+2]['start']*SR)-SR if i < 2 else len(pcm)
        wavfile.write(root/name/'AB.wav',SR,pcm[start:end])
    write_json(root/'cuts.json',cuts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    compare(output(parser.parse_args().folder))
