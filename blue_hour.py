"""Blue Hour. Instrumental, 8 bars in F# minor. All instruments made here."""
import sys
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
from finish import master,stats,write_json,linked_comp
from blue_instruments import Blue, SR, tline, hz, filt, exp, a, sin, mono, low, rhodes, voice, bell
N=18*SR
beat=60/116
kit=Blue()
rand=kit.rand
noise,room,hat,snap,ensemble=kit.noise,kit.room,kit.hat,kit.snap,kit.ensemble

def put(track,x,at,amp=1,pan=0):
    i=round(at*SR)
    if i>=N:return
    if i<0:x=x[-i:];i=0
    if x.ndim==1:x=mono(x,pan)
    j=min(len(x),N-i)
    track[i:i+j]+=amp*x[:j]
def send(src,seconds,amt):
    x=np.zeros_like(src)
    for j in range(1,6):
        put(x,src[:,::-1] if j%2 else src,j*seconds,amt*.41**(j-1))
    return filt(x,380,5700)
def buf():return np.zeros((N,2))
def level(x,vol):
    # active material level, avoiding large jumps on short layers
    blocks=np.sqrt(np.mean(x.reshape(180,-1)**2,axis=1))
    return x*10**(vol/20)/np.percentile(blocks,94)
T=tline(18)
kick,snare,hats,bass,body,chimes,theme,halo,echoes=[buf() for _ in range(9)]
onsets=[]
K=kit.kickdrum()
def groove(b):return b*beat+.018*(round(4*b)%2)+rand.normal(0,.003)
for bar in range(8):
    for k in [[0,1.75,2.5],[0,1.5,2.75,3.5],[0,1.75,2.5],[0,1.5],[0,1.75,2.5,3.5],[0,1.5,2.75],[0,1.5,2.5],[0]][bar]:
        hit=(4*bar+k)*beat+.020
        onsets.append(hit);put(kick,K,hit,1 if not k else .8)
    if bar==7:break
    for b in [1,3]:
        if bar==3 and b==3:continue
        at=(4*bar+b)*beat+.033+rand.normal(0,.004)
        put(snare,snap(),at,.86 if b==1 else 1)
        put(snare,hat(.023),at-.008,.22,-.44)
    for j in range(16):
        if bar==3 and j>=11:continue
        if j%2 and j not in [3,7,15]:continue
        if j in (7,15) and bar%2:continue
        if bar==0 and j<4:continue
        v=[.22,.16,.48,.14][j%4]*rand.uniform(.8,1.15)
        dur=.081 if j==14 and bar in [1,4,6] else [.021,.012,.038,.009][j%4]
        at=groove(4*bar+j*.25)+.02
        put(hats,hat(dur),at,v,-.24 if j%2 else .27)
        if bar>=4:put(hats,hat(.04),at+.016,v*.29,-.65)
    if bar in (1,5,6):put(snare,snap(),groove(4*bar+3.75),.125,-.15)
# root and passing tones, with gentle pitch settling into the sustained notes
for i,items in enumerate([
 [(0,30,1.52),(1.75,30,.53),(2.5,37,.82),(3.5,33,.39)],
 [(0,26,1.35),(1.5,38,.71),(2.75,33,.64),(3.5,38,.32)],
 [(0,33,1.52),(1.75,33,.53),(2.5,40,.74),(3.5,37,.32)],
 [(0,28,1.3),(1.5,35,.43),(2,37,.76)],
 [(0,30,1.53),(1.75,30,.55),(2.5,37,.79),(3.5,33,.39)],
 [(0,26,1.41),(1.5,38,.93),(2.75,33,.91)],
 [(0,35,1.28),(1.5,42,.34),(2,37,.83),(3,37,.38)],
 [(0,30,2.45)]]):
    for b,n,d in items:put(bass,low(n,d*beat,-1.5 if b==3.5 else 0),(4*i+b)*beat+.03,1 if b==0 else .83)
chords=[(0,4,[45,52,56,61,64]),(4,4,[45,52,54,61,64]),(8,4,[47,52,56,61,64]),
        (12,2,[47,52,57,62,66]),(14,2,[47,53,56,62,65]),
        (16,4,[45,52,56,61,64]),(20,4,[45,50,54,61,64]),(24,2,[45,50,54,61,66]),
        (26,2,[47,53,56,62,65]),(28,4,[45,52,56,61,66])]
for b,size,nn in chords:
    for j,n in enumerate(nn):
        pan=-.48+.19*j
        at=b*beat+.028+j*.009+rand.normal(0,.003)
        put(body,rhodes(n,(size-.34)*beat,.73),at,.78 if j<3 else .55,pan)
        if j>0:put(halo,ensemble(n,size*beat-.11),at,.77 if b<8 else 1)
        if size==4 and b!=28 and j>0:
            put(body,rhodes(n,.29,.48),at+beat*(1.75 if b!=4 else 1.5),.46,pan)
            put(body,rhodes(n,.17,.36),at+beat*3.25,.25,pan)
motif=[(0,76,.26,.77),(.5,73,.19,.58),(.75,78,.95,1.04),(2,76,.32,.72),(2.5,73,.42,.75),
       (3.5,69,.32,.68),(4,73,.85,.94),(5.5,71,.32,.62),(6,69,.24,.68),(6.25,66,.79,.77)]
answer=[(8,76,.26,.77),(8.5,73,.2,.58),(8.75,81,.91,.98),(10,80,.4,.78),(10.5,76,.4,.66),
        (11.5,73,.3,.62),(12,71,.92,.84),(13.25,69,.22,.6),(13.5,71,.21,.69),(14,73,.8,.88),(15.5,77,.35,.64)]
cadence=[(24,74,.35,.76),(24.5,78,.33,.82),(25,81,.71,.92),(26,80,.4,.85),
         (26.5,77,.42,.72),(27.5,73,.27,.62),(28,78,1.8,1)]
reprise=[(16,76,.26,.86),(16.5,73,.17,.66),(16.75,78,.89,1.04),(18,76,.32,.77),(18.5,73,.44,.74),
         (19.25,76,.16,.55),(19.5,78,.24,.81),(20,81,.68,1),(21,80,.32,.78),(21.5,76,.38,.75),
         (22,73,.69,.81),(23,69,.26,.59),(23.5,73,.32,.69)]
for b,n,d,v in motif+answer+reprise+cadence:
    at=groove(b)+.022
    put(theme,voice(n,d*beat,v,-1.05 if d>.66 else -.16),at,v)
    if 16<=b<28 and d>.3:
        put(theme,voice(n-12,d*beat,v,-.3),at+.009,v*.48)
    if d>.65 or b>=16:
        put(chimes,bell(n+12),at+.006,v*(.51 if d>.65 else .23),-.19)
for b,n in [(1.5,88),(2.75,85),(4.75,81),(7,81),(7.25,85),(7.5,88),(9.5,85),(11,81),(13,78),(17.5,88),(18.75,85),(20.75,81),(23,81),(23.25,85),(23.5,88),(25.75,86),(28.75,85),(29.25,88),(29.75,90)]:
    put(chimes,bell(n),groove(b)+.046,.22 if b<28 else .29,rand.uniform(-.74,.74))
# Palm-muted high ostinato with an alternating stereo double.
arp=buf()
for b,notes in [(0,[61,68,69,73]),(4,[62,66,69,73]),(8,[61,68,71,76]),(12,[62,66,69,71]),
                (14,[61,65,68,71]),(16,[61,68,69,73]),(20,[62,66,69,73]),(24,[62,66,69,73]),(26,[61,65,68,71])]:
    for idx,j in enumerate([1,2,4,5,7,9,10,11,13,15]):
        if b in [12,14,24,26] and j>=8:continue
        if b<8 and j%2:continue
        if b==14:continue
        n=notes[[0,1,2,1,3,0,1,2,3,1][idx]]
        at=groove(b+j*.25)+.019
        t=tline(.41)
        p=hz(n)*t
        x=sin(p)+.46*sin(2*p)+.31*sin(3.007*p)+.22*sin(4.02*p)*exp(t,.024)+.19*noise(t,2300,9600)*exp(t,.006)
        x*=a(t,.002)*exp(t,.053)
        put(arp,x,at,rand.uniform(.63,1)*(.48 if b<16 else 1),.74*(-1)**idx)
# Live overdubs for the backbeat.
for i in range(1,28,2):
    if i==15:continue
    t=tline(.22)
    for pan in [-.89,.89]:
        x=noise(t,940,8900)*exp(t,.038)*a(t,.002)
        put(snare,x,i*beat+rand.uniform(.012,.051),.55,pan)
    if i>15:
        for j in range(8):
            t=tline(.132)
            x=noise(t,6200,14200)*exp(t,.017)*a(t,.008)
            put(hats,x,groove(i-1+j*.25)+.02,rand.uniform(.22,.48),-.68)
# Dynamics and space. Each musical part feeds its own early/late balance.
duck=np.ones(N)
for at in onsets:
    i=max(0,int((at-.009)*SR));u=tline(.39)
    duck[i:i+len(u)]-=.70*a(u,.003)*exp(u,.138)
duck=duck[:,None]
# Syncopated chord swells.
q=T/beat
env=np.interp(q,[0,3,7,12,14,15.8,16,21,25,27.75,28,31],[.63,.55,.79,.94,.69,.05,1.88,1.57,1.82,.25,1,.62])
pulse=np.interp((q-.03)%2,[0,.09,.34,.5,.72,.77,1.1,1.44,1.61,1.95,2],[.23,.88,.92,.27,.27,1,.81,.36,.94,.28,.23])
halo*=env[:,None]*(.16+.84*pulse[:,None])

bass=level(filt(np.tanh(bass*1.86),30,1300),-14.4)*duck**1.5
body=level(filt(body,138,7500),-20)*duck
halo=level(filt(halo,210,5500),-18.9)*duck
theme=level(filt(theme,185,11600),-18.6)*duck**.35
chimes=level(filt(chimes,650,12500),-30)*duck**.5
kick=level(filt(kick,30,9200),-13.4)
snare=level(filt(snare,140,12800),-21.7)
hats=level(filt(hats,4000,17400),-29)
arp=level(filt(arp,465,9600),-27.9)*duck
echoes=send(arp,beat*.5,.33)+send(theme,beat*.75,.22)+send(chimes,beat*.75,.19)
echoes+=room(theme+chimes+echoes+halo*.65+body*.33,3.3,.027,7700)*.38
echoes+=room(snare+hats+body*.24,.57,.009,9000)*.19
echoes*=duck**.45
parts={'arp':arp,'bass':bass,'keys':body,'pad':halo,'melody':theme,'bells':chimes,'kick':kick,'snare':snare,'hats':hats,'space':echoes}
out=Path(sys.argv[1]);out.mkdir()
mix=sum(parts.values())
# Bring out articulation on small speakers and open the stereo field above the bass.
mix=filt(mix,26,18600)
mix+=.33*filt(mix,1160,13800,1)
mix+=.23*filt(mix-mix.mean(axis=1,keepdims=True),225,order=1)
mix*=np.clip((18-T)/1.22,0,1)[:,None]**1.3
gr=linked_comp(mix,[-10,1.7,25,160])
mix=np.tanh(mix*.96)*.76
write(out/'mix.wav',SR,mix.astype('float32'))
m=master(out/'mix.wav',out/'Blue-Hour.wav',-13,-1.2)
write_json(out/'print.json',dict(**m,bus_gr=gr,**stats(mix)))
print(m)
