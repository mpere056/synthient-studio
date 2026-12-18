"""Six original instrument studies. Run with a fresh output directory."""
import argparse
from pathlib import Path

import numpy as np
from scipy.io import wavfile

from cue import Cue
from finish import SR, decode, output, write_json


def drums(c, bars, stop, half=False):
    c.track('Kick', 'kick', db=-7 if half else -9, mix={'hp':30})
    c.track('Snap', 'snare', db=-7 if half else -12, room=.24, groove={'ms':[11], 'jitter_ms':2})
    c.track('Top', 'hat', db=-17 if half else -21, pan=.24, groove={'ms':[1,15,3,13], 'jitter_ms':2})
    for bar in range(bars):
        at = bar*4
        hits = ([0,1.5,3.25] if bar%2 else [0,2.75]) if half else (
            [0,1.75,2.5] if bar%2==0 else [0,.75,2.25,3.5])
        for k in hits:
            if at+k < stop:
                c.note('Kick',at+k,v=.98 if k==0 else .78)
        for k in ([2] if half else [1,3]):
            if at+k < stop:
                c.note('Snap', at+k, v=.82)
        for j in range(16):
            if j%2 and j not in (7,15):
                continue
            t = at+j*.25
            c.note('Top',t,60,.45 if j==14 else .14,
                   [.42,.27,.78,.31][j%4]*(.48 if t>=stop else 1))


def window():
    c = Cue('Window Seat',96,16,seed=17,loop=True,markers={'Break':12},
            space={'rt':1.25, 'feedback':.24})
    drums(c,4,12)
    c.track('Bass','bass',db=-11,duck=['Kick',6,.09],mix={'hp':30})
    c.track('Velvet','keys',db=-18,pan=-.22,room=.24,
            groove={'ms':[4,21,7,20],'jitter_ms':3})
    c.track('Pick','guitar',db=-20,pan=.51,room=.24,echo=.16,
            groove={'ms':[6,18,3,20],'jitter_ms':3},mix={'hp':160,'lp':5200})
    c.track('Hook','glide',db=-17,pan=-.08,room=.28,echo=.22,mix={'hp':245,'lp':2900})
    for i, (root,chord) in enumerate([(31,[53,57,62,65]),(36,[52,58,62,67]),
                                      (29,[52,55,57,60]),(34,[50,53,57,60])]):
        b = 4*i
        if i<3:
            c.phrase('Bass',[(0,root,1.4,.97),(1.75,root+12,.32,.68),
                             (2.5,root+7,.76,.83),(3.5,root+5,.4,.66)],b)
        c.phrase('Velvet',[(0,chord,1.18,.72),(1.75,chord,.33,.52),(2.5,chord,.88,.6)],b,10)
        c.phrase('Pick',[(.5,chord[1:],.41,.76),(2.25,chord[1:],.25,.56),
                         (3.5,chord[1:],.35,.72)],b,7,12)
    c.phrase('Hook',[(.75,74,.88,.68,{'bend':[[0,-2],[.2,0]]}),(2,72,.35,.62),
                     (2.75,69,.57,.69),(3.5,67,.35,.59),(4,70,1.2,.74),
                     (5.75,67,.27,.58),(6,64,.62,.64),(7.5,67,.37,.57),
                     (8,69,1.4,.72,{'bend':[[0,0],[.58,0],[.89,3]]}),
                     (10,67,.33,.64),(10.5,64,.34,.59),(11,60,.75,.55)])
    return c


def downshift():
    c = Cue('Downshift',144,16,seed=62,loop=True,space={'rt':.62,'delay':.5})
    drums(c,4,16,True)
    c.track('Throat','growl',db=-15,duck=['Kick',8,.084],room=.14,mix={'hp':31},
            motion={'split_hz':165,'drive':[[0,1],[7,4],[11,1],[13,5],[16,1]]})
    c.track('Answers','lead',db=-13,room=.32,echo=.28,mix={'hp':260})
    c.track('Sides','growl',db=-19,pan=[[0,-.72],[6,.83],[12,-.4],[16,-.72]],
            room=.31,mix={'hp':480})
    for i in range(4):
        b = 4*i
        n = [29,32,27,24][i]
        c.note('Sides',b+.14,n+12.12,.67,.76,sub=0,drive=21,edge=.48,vowel=1.8)
        c.note('Sides',b+2.28,n+11.91,.83,.68,sub=0,drive=17,edge=.44,vowel=2.7)
        c.note('Throat',b,n,.85,.85,vowel=[[0,.3],[.36,1.1],[.84,0]],drive=16,sub=.88)
        for j in range(2 if i%2==0 else 3):
            c.note('Throat',b+1+j*.25,n+12,.185,.58,vowel=2.8-j*.6,drive=13)
        c.note('Throat',b+2.25,n,1.33,.81,vowel=[[0,2.8],[.64,.3],[1.3,1.3]],
               bend=[[0,0],[.7,0],[1.3,-3 if i!=3 else 5]],drive=18,sub=.96)
        c.note('Answers',b+1.75,n+36,.18,.7,glide=-1)
        c.note('Answers',b+3.72,n+43,.13,.57)
    return c


def undertow():
    c = Cue('Undertow',120,16,seed=22,loop=True,space={'rt':3.9,'damping':2200,
                                                       'feedback':.47,'delay':.75})
    c.track('Steps','pulse',db=-14,echo=.35,room=.28,pan=[[0,-.48],[8,.4],[16,-.48]],
            motion={'cutoff':[[0,245],[4,1040],[9,215],[13,815],[16,245]],
                    'resonance':.74},mix={'lp':1420})
    c.track('Deep','bass',db=-17,mix={'lp':175})
    c.track('Current','growl',db=-26,room=.64,echo=.3,
            motion={'cutoff':[[0,460],[4,260],[10,1290],[16,460]],'resonance':.49})
    for j in range(64):
        c.note('Steps',j*.25,[48,55,60,55,51,55,58,55][j%8],.16,[1,.38,.62,.3][j%4])
        if j%8==0:
            c.note('Deep',j*.25,36 if j<32 else 32,.54,.87)
    for at,n in [(3,36),(9,39),(11,34)]:
        c.note('Current',at,n,1.7,.61,vowel=[[0,.04],[.8,2.43],[1.67,.05]],
               bend=[[0,-4],[.72,1],[1.6,0]],sub=.1,drive=5)
    return c


def tiptoe():
    c = Cue('The Missing Mitten',150,24,seed=83,space={'rt':1.41,'predelay':.016})
    c.track('Celli','pizz',db=-15,pan=.45,room=.49,mix={'lp':1950})
    c.track('Upper','spiccato',db=-20,pan=-.47,room=.5,groove={'jitter_ms':5})
    c.track('Wood','reed',db=-18,pan=-.12,room=.44)
    c.track('Bells','bell',db=-25,pan=.36,room=.43)
    c.track('Bow','strings',db=-22,pan=-.25,room=.51)
    c.track('Air','flute',db=-20,pan=.32,room=.46)
    c.track('Brass','horn',db=-21,pan=.14,room=.46)
    for i,root in enumerate([48,43,45,41,43]):
        b=4*i
        for j in range(4):
            c.note('Celli',b+j,root+(7 if j%2 else 0),.46,.94 if j%2==0 else .62)
        third=3 if root==45 else 4
        chord=[root+12+third,root+19]
        if i in (0,1,4):
            for j in range(4):
                c.phrase('Upper',[(j+.5,chord,.23,.71)],b,4)
        else:
            c.phrase('Bow',[(0,chord,3.87,.69,{'expression':[[0,.6],[2,1.25],[3.87,.78]]})],b)
    c.phrase('Wood',[(0,60,.57,.74),(.75,64,.23,.62),(1,67,.56,.77),(2.25,72,.24,.65),
                     (2.5,71,.28,.59),(3,69,.51,.64),(4,67,.92,.74),(5.5,62,.34,.62),
                     (6,59,.34,.75),(6.5,62,.32,.61),(7,67,.67,.78)])
    c.phrase('Air',[(8,76,3.9,.93,{'bend':[[0,0],[1.4,0],[1.52,3],[2.8,3],[3,0]]}),
                    (12,77,1.45,.83),(13.5,76,.38,.62),(14,74,.88,.73),(15,72,.8,.7)])
    c.phrase('Bells',[(3.5,84,.4,.56),(7.5,79,.4,.52),(15.5,81,.4,.44),(20,84,.41,.62)])
    for j,n in enumerate([67,71,74,79,77,74,71]):
        c.note('Wood',16+j*.4,n,.31,.7)
    c.phrase('Brass',[(18.95,[55,59,62],.55,.72),(20,[48,55,64],.6,.91)],spread_ms=6)
    c.note('Celli',20,36,.94,1)
    return c


def seven():
    c = Cue('Seventh Landing',144,28,seed=86,meter_beats=7,
            space={'rt':3.8,'predelay':.029,'feedback':.36})
    c.track('Strike','kick',db=-11,room=.35)
    c.track('Shadow','bass',db=-13,room=.19,mix={'lp':365})
    c.track('Chime','bell',db=-17,room=.64,echo=.29)
    c.track('Felt','keys',db=-18,room=.41)
    c.track('Veil','pad',db=-24,room=.32,level=[[0,-18],[7,-7],[18,1],[22,0],[25,-36]])
    c.track('Bows','marcato',db=-20,room=.45)
    for i,n in enumerate([38,34,31,33]):
        b=c.bar(i)
        c.note('Strike',b,v=.98)
        c.note('Shadow',b,n,[1.5,2.5,5,2.3][i],.99,glide=1.8)
        chord=[[50,57,65],[53,57,62],[50,55,58],[52,57,61]][i]
        c.phrase('Veil',[(0,chord,6.7 if i<3 else 2.6,.81)],b)
        for j,p in enumerate([[81,77,76,74],[81,77,76,74],[79,74,70,69],[73]][i]):
            at=b+[0,1,2.5,4.5][j]
            c.note('Chime',at,p,.38,.81-j*.11)
            if i>0:
                c.note('Felt',at,p-12,1,.8)
        if i in (1,2):
            for j in range(3 if i==1 else 7):
                c.note('Bows',b+j,n+12,.5,.7)
    for name in c.tracks:
        c.tracks[name]['level'] = c.tracks[name]['level'] or [[0,0],[25,0],[28,-60]]
    return c


def glass():
    c = Cue('Lake Glass',80,16,seed=94,loop=True,space={'rt':5.5,'damping':3120,
                                                        'delay':1.5,'feedback':.37})
    c.track('Slide','glide',db=-14,pan=-.12,room=.51,echo=.28,mix={'lp':1750})
    c.track('Haze','pad',db=-31,room=.63,motion={'width':1.6,'cutoff':900})
    c.track('Reflection','keys',db=-24,pan=.62,room=.64,echo=.22,mix={'lp':1310})
    for i,(root,notes) in enumerate([(50,[57,61,66]),(46,[53,57,62]),(48,[55,60,64]),(45,[52,57,61])]):
        b=4*i
        c.phrase('Haze',[(0,notes,4,.68)],b,17)
        c.note('Reflection',b+.63,notes[2]+12,2,.69)
        c.note('Reflection',b+2.5,notes[1]+12,.79,.56)
        c.line('Slide',b,3.54,[(0,root+7),(.49,root+(11 if i%2==0 else 10),.41),
               (1.72,root+14,.38),(2.65,root+9,.47)],.69,
               expression=[[0,.81],[1,1],[1.9,.57],[2.6,1],[3.54,.31]],vibrato=.62)
    return c


STUDIES = [window,downshift,undertow,tiptoe,seven,glass]


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('--studio',action='store_true')
    args = p.parse_args()
    root = output(args.directory)
    reel, index = [], {}
    for study in STUDIES:
        cue = study()
        folder = root/study.__name__
        info = cue.print(folder,studio=args.studio)
        index[cue.title] = round(sum(map(len,reel))/SR, 3)
        print(cue.title, info['master']['after'], info['warnings'],flush=True)
        x = decode(folder/'master.wav').copy()
        if cue.loop:
            x[:176] *= np.linspace(0,1,176)[:,None]
            x[-4410:] *= np.linspace(1,0,4410)[:,None]
        reel.extend([x, np.zeros((round(.55*SR),2),dtype=np.float32)])
    write_json(root/'chapters.json', index)
    wavfile.write(root/'Studies.wav', SR, np.rint(32767*np.concatenate(reel[:-1])).astype('<i2'))
