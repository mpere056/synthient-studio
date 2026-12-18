"""Offline audio lab. Only local media and data files. See PRODUCTION.md."""
from pathlib import Path
import argparse
import base64
import json
import re
import subprocess as sp
import tempfile

import imageio_ffmpeg
import numpy as np
from scipy import signal
from scipy.io import wavfile
from diagnostics import musical, speech_check

ROOT = Path(__file__).resolve().parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 44100

def ff(*args):
    return sp.run([FF, "-hide_banner", "-nostdin", *map(str, args)],
                  check=True, stdout=sp.PIPE, stderr=sp.PIPE)

def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False, ensure_ascii=False) + "\n", encoding="utf8")

def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))

def decode(path, start=0, duration=300):
    raw = ff("-v","error","-ss",start,"-i",path,"-t",duration,"-vn","-ac",2,"-ar",SR,"-f","f32le","-").stdout
    if not raw:
        raise ValueError("Empty audio range")
    return np.frombuffer(raw, dtype="<f4").reshape(-1,2)

def meter(path):
    s = ff("-i",path,"-vn","-af","ebur128=peak=true:framelog=verbose","-f","null","-").stderr.decode(errors="replace")
    summary = s.rsplit("Summary:",1)[-1]
    def number(pattern):
        x = float(re.search(pattern, summary).group(1))
        return x if np.isfinite(x) else None
    return dict(lufs=number(r"I:\s+([-\d.]+) LUFS"), range_lu=number(r"LRA:\s+([\d.]+) LU"),
                true_peak_dbtp=number(r"Peak:\s+([-\d.inf]+) dBFS"))

def db(power):
    return 10*np.log10(np.maximum(1e-12,power))

def gain(db_value):
    return 10**(db_value/20)

def stats(a):
    if not np.all(np.isfinite(a)):
        raise ValueError("Nonfinite audio")
    l,r = a.T
    rms = np.mean(a*a, dtype=float)
    mono = np.mean((l+r)**2, dtype=float)/4
    norm = np.sqrt(np.mean(l*l,dtype=float)*np.mean(r*r,dtype=float))
    return dict(peak_dbfs=round(float(db(np.max(np.abs(a)).item()**2)),2),
                rms_dbfs=round(float(db(rms)),2),
                stereo_correlation=round(float(np.mean(l*r,dtype=float)/norm),3) if norm else None,
                mono_loss_db=round(float(db(mono)-db(rms)),2))

def profile(a,start=0):
    # 20 ms blocks and a 40 ms spectral hop. Keep the output small enough for a code review.
    mono=a.mean(axis=1)
    block=SR//50
    padded=np.pad(mono,(0,(-len(mono))%block))
    levels=db(np.mean(padded.reshape(-1,block)**2,axis=1,dtype=float))
    bounds=np.flatnonzero(np.diff(np.r_[0,levels<-55,0])).reshape(-1,2)
    quiet=[(round(start+x/50,3),round(start+min(y/50,len(a)/SR),3)) for x,y in bounds if y-x>=10]
    f,w=signal.welch(mono,SR,nperseg=min(4096,len(mono)))
    edges=[20,80,250,500,2000,5000,10000,20000]
    bands={f"{lo}-{hi}":round(float(db(w[(f>=lo)&(f<hi)].sum(dtype=float)*SR/min(4096,len(mono)))),2)
           for lo,hi in zip(edges,edges[1:])}
    flux=[]
    # Stream the FFT in blocks to avoid a full-length complex spectrogram in memory.
    prev=None
    for i in range(0,len(padded)-2047,1764*200):
        y=padded[i:i+1764*199+2048]
        frames=np.lib.stride_tricks.sliding_window_view(y,2048)[::1764]
        spec=np.log1p(np.abs(np.fft.rfft(frames*np.hanning(2048))))
        d=np.diff(spec,axis=0,prepend=prev if prev is not None else spec[:1])
        prev=spec[-1:]
        flux.extend(np.maximum(0,d).mean(axis=1))
    peaks=signal.find_peaks(flux,distance=4,prominence=.022)[0] if len(flux)>2 else []
    attacks=sorted(round(start+i*.04+.023,3) for i in sorted(peaks,key=lambda i:-flux[i])[:32])
    return {**stats(a),"start_s":start,"seconds":round(len(a)/SR,6),"band_power_dbfs_mono":bands,
            "quiet_ranges_mono":quiet[:60],"strongest_change_candidates_s":attacks,
            "rms_dbfs_mono_per_second":[round(float(db(np.mean(10**(levels[i:i+50]/10)))),1) for i in range(0,len(levels),50)]}

def automate(x,points):
    if not points:
        return
    times,values=np.array(points,dtype=float).T
    if np.any(np.diff(times)<=0) or np.any(np.abs(values)>120):
        raise ValueError("Use increasing times and dB gains within +/-120")
    for k in range(0,len(x),SR):
        block=x[k:k+SR]
        block*=gain(np.interp((np.arange(len(block))+k)/SR,times,values))[:,None]

def linked_comp(x,c):
    threshold,ratio,attack,release=c
    if ratio<1 or min(attack,release)<=0:
        raise ValueError("Compressor takes threshold dB, ratio >= 1, attack ms, release ms")
    # Link channels before peak detection, then smooth the reduction.
    step=44
    peak=np.max(np.abs(x),axis=1)
    peak=np.maximum.reduceat(peak,np.arange(0,len(peak),step))
    over=np.maximum(db(peak**2)-threshold,0)*(1-1/ratio)
    reduction=np.zeros(len(over))
    attack_coeff,release_coeff=np.exp(-1000*step/SR/np.array([attack,release]))
    state=0.
    for i,v in enumerate(over):
        state=v+(state-v)*(attack_coeff if v>state else release_coeff)
        reduction[i]=state
    if len(over)>1:
        automate(x,np.column_stack((np.arange(len(over))*step/SR,-reduction)).tolist())
    return round(float(reduction.max()),2)

def process(x,settings):
    allowed={'hp','lp','eq','compress','gain','automation','delay','width','fade','motion'}
    unknown=set(settings)-allowed
    if unknown:
        raise ValueError("Unknown processor "+str(unknown))
    def apply(sos):
        x[:]=signal.sosfilt(sos,x,axis=0)
    for k,kind in [('hp','highpass'),('lp','lowpass')]:
        if k in settings:
            apply(signal.butter(2,settings[k],kind,fs=SR,output='sos'))
    for hz,q,amount in settings.get('eq',[]):
        if not 10<=hz<SR/2 or not .1<=q<=20 or not -30<=amount<=30:
            raise ValueError("EQ takes Hz, Q and dB")
        A=gain(amount/2)
        w=2*np.pi*hz/SR
        alpha=np.sin(w)/(2*q)
        b=-2*np.cos(w)
        apply(signal.tf2sos([1+alpha*A,b,1-alpha*A],[1+alpha/A,b,1-alpha/A]))
    if settings.get('motion'):
        from motion import modulate
        modulate(x,settings['motion'])
    gr=linked_comp(x,settings['compress']) if 'compress' in settings else 0
    if 'width' in settings:
        mid=x.mean(axis=1,keepdims=True)
        x[:]=mid+settings['width']*(x-mid)
    if 'delay' in settings:
        seconds,feedback,wet=settings['delay']
        if not .01<=seconds<=5 or not 0<=feedback<1 or not 0<=wet<=1:
            raise ValueError('Delay takes seconds, feedback and wet gain')
        offset=round(seconds*SR)
        for i in range(offset,len(x),offset):
            # Repeat the original material, alternating channels on successive taps.
            tap=i//offset
            level=wet*feedback**(tap-1)
            if level<.0001 or tap>32:
                break
            if tap==1: original=x.copy()
            x[i:]+=level*(original[:-i,::-1] if tap%2 else original[:-i])
    x*=gain(settings.get('gain',0))
    automate(x,settings.get('automation'))
    a,b=[min(len(x),max(0,round(s*SR))) for s in settings.get('fade',[0,0])]
    if a:x[:a]*=np.linspace(0,1,a)[:,None]
    if b:x[-b:]*=np.linspace(1,0,b)[:,None]
    return gr

def output(path):
    path=Path(path)
    path.mkdir(exist_ok=False,parents=True)
    return path

def master(src,out,target,ceiling):
    # Keep a float premaster. Verify the actual 24-bit export after resampling.
    before=meter(src)
    if not -36<=target<=-8 or not -12<=ceiling<=-.3:
        raise ValueError('Target range -36 to -8 LUFS, ceiling -12 to -0.3 dBTP')
    if before['lufs']<=-69 or before['true_peak_dbtp'] is None:
        raise ValueError("No gated programme loudness. Use the unmastered file for short or quiet FX.")
    boost=target-before['lufs']
    limit=ceiling-.25
    history=[]
    for _ in range(5):
        filters=(f'aresample=176400,volume={boost}dB:precision=double,'
                 f'alimiter=limit={gain(limit)}:attack=5:release=90:level=false:latency=true,aresample={SR}')
        ff('-v','error','-y','-i',src,'-vn','-af',filters,'-c:a','pcm_s24le',out)
        m=meter(out)
        history.append(dict(gain_db=round(boost,3),limit_db=round(limit,3),**m))
        excess=m['true_peak_dbtp']-ceiling
        delta=target-m['lufs']
        if excess<=0 and abs(delta)<=.25:break
        if excess>0:limit-=excess+.15
        boost+=np.clip(delta,-2,2)
    if m['true_peak_dbtp']>ceiling:
        raise ValueError("Ceiling missed. Inspect the premaster and lower the target.")
    return dict(before=before,after=m,requested_lufs=target,ceiling_dbtp=ceiling,passes=history,
                target_met=bool(abs(target-m['lufs'])<=.25))

def phone_check(final,out):
    phone=signal.sosfilt(signal.butter(2,[280,5500],'bandpass',fs=SR,output='sos'),final.mean(axis=1))
    wavfile.write(out/'phone-check.wav',SR,phone.astype('float32'))

def finish(x,out,args,report):
    mix=out/'premaster.wav'
    wavfile.write(mix,SR,x)
    report['mix']={**profile(x),**musical(x,SR)}
    if not args.raw:
        report['master']=master(mix,out/'master.wav',args.lufs,args.peak)
        print('Measured master',report['master']['after'])
        if not report['master']['target_met']:
            report['warnings'].append('Loudness outside tolerance. Inspect the mix and try a lower target.')
        final=decode(out/'master.wav')
        report['master']['duration_delta_samples']=len(final)-len(x)
        report['master']['playback']=stats(final)
        # Listen through the exact final downmix and a deliberately restricted bandwidth.
        phone_check(final,out)
    for w in report['warnings']:print('Warning:',w)
    write_json(out/'report.json',report)

def build(args,out):
    with tempfile.TemporaryDirectory() as temp:
        d=Path(temp)
        sp.run(['node',str(ROOT/'float-stems.js'),str(args.input.resolve()),temp],check=True)
        manifest=load_json(d/'manifest.json')
        write_json(out/'manifest.json',manifest)
        report=dict(warnings=manifest['warnings'],stems={},markers=manifest['markers'])
        settings=load_json(args.mix) if args.mix else {}
        if set(settings)-{'channels','master','external'}:
            raise ValueError('Mix supports channels, master and external only')
        maps=settings.get('channels',{})
        tracks=manifest['tracks']
        extra=settings.get('external',[])
        unknown=set(maps)-{t['name'] for t in tracks+extra}
        if unknown:raise ValueError('Unknown mix channels '+str(unknown))
        n=int(np.ceil(SR*manifest['duration']))
        bus=np.zeros((n,2),dtype='float32')
        voice=None
        for i,t in enumerate(tracks+extra):
            name=t['name']
            if i<len(tracks):
                if not t['enabled']:continue
                x=np.fromfile(d/f'{i}.f32',dtype='<f4').reshape(n,2)
            else:
                # Additional bounce layers are post-ducking. Put narration in the DAW for automatic ducking.
                x=np.zeros_like(bus)
                at=round(t.get('at',0)*SR)
                if not 0<=at<n:raise ValueError('External stem outside timeline')
                source=decode(args.mix.parent/t['file'],t.get('trim',0),(n-at)/SR)
                x[at:at+min(len(source),n-at)]=source[:n-at]
            reduction=process(x,maps.get(name,{}))
            bus+=x
            if t.get('role')=='voice':
                if voice is None:voice=np.zeros(n,dtype='float32')
                voice+=x.mean(axis=1)
            key=f'{i+1:02d}-'+re.sub('[^a-zA-Z0-9_-]+','_',name)
            info=stats(x)
            info['max_reduction_db']=reduction
            if info['peak_dbfs']>0:report['warnings'].append(key+' has float peaks above 0 dBFS')
            if info['mono_loss_db']<-6:report['warnings'].append(key+' loses over 6 dB in mono')
            report['stems'][key]=info
            if args.stems:wavfile.write(out/(key+'.wav'),SR,x)
            del x
        if voice is not None:
            report['dialogue_contrast']=speech_check(voice,bus.mean(axis=1)-voice,SR)
        bus*=gain(manifest['master'])
        report['bus_reduction_db']=process(bus,settings.get('master',{}))
        write_json(out/'mix.json',settings)
        finish(bus,out,args,report)

def attach(args):
    # Embed audio in the existing DAW format. Do not alter the supplied audio file.
    p=load_json(args.input)
    if not 0<=args.at<300 or not 0<=args.trim:
        raise ValueError("Invalid time")
    samples=decode(args.audio,args.trim,301)
    length=len(samples)/SR
    if length+args.at>300:
        raise ValueError('Audio exceeds five-minute timeline')
    name=args.name
    if any(t['name']==name for t in p['tracks']):
        raise ValueError('Use a distinct track name')
    key='Take '+name
    if key in p['assets']:raise ValueError('Duplicate take')
    raw=np.rint(np.clip(samples,-1,1)*32767).astype('<i2')
    p['assets'][key]={'group':'Imports','channels':2,'samples':{'60':base64.b64encode(raw.tobytes()).decode()}}
    p['duration']=max(p['duration'],length+args.at)
    p['clips'].append(dict(track=len(p['tracks']),sound=key,at=args.at,len=length,note=60,db=0,
                           offset=0,attack=.001,release=.003,tone=100,reverse=False))
    p['tracks'].append(dict(name=name,color='#ec8aaa',role=args.role,db=args.gain,pan=0,room=0,mute=False,solo=False))
    with args.out.open('x',encoding='utf8') as f:
        json.dump(p,f,ensure_ascii=False)

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    commands=cli.add_subparsers(dest='cmd',required=True)
    add=commands.add_parser('attach',help='Add an audio file or video soundtrack as a DAW track')
    add.add_argument('input',type=Path)
    add.add_argument('audio',type=Path)
    add.add_argument('out',type=Path)
    add.add_argument('--name',default='Narration')
    add.add_argument('--role',choices=['voice','music','fx'],default='voice')
    add.add_argument('--gain',type=float,default=0)
    add.add_argument('--at',type=float,default=0)
    add.add_argument('--trim',type=float,default=0)
    for name in ('analyze','build','master'):
        sub=commands.add_parser(name)
        sub.add_argument('input',type=Path)
        sub.add_argument('out',type=Path,help='New output directory. Existing folders are never overwritten.')
        if name=='build':
            sub.add_argument('--mix',type=Path)
            sub.add_argument('--stems',action='store_true')
            sub.add_argument('--raw',action='store_true',help='Skip mastering for isolated sound effects')
        if name=='analyze':
            sub.add_argument('--start',type=float,default=0)
            sub.add_argument('--duration',type=float,default=300)
        else:
            sub.add_argument('--lufs',type=float,default=-14)
            sub.add_argument('--peak',type=float,default=-1.2)
    args=cli.parse_args()
    if not args.input.is_file():cli.error('Missing input')
    if args.cmd=='attach':
        if not -60<=args.gain<=12:cli.error('Gain must be -60 to +12 dB')
        return attach(args)
    if args.cmd=='analyze' and (args.start<0 or not 0<args.duration<=300):cli.error('Choose a range of up to 300 seconds')
    out=output(args.out)
    if args.cmd=='build':
        build(args,out)
    elif args.cmd=='analyze':
        a=decode(args.input,args.start,args.duration)
        with tempfile.TemporaryDirectory() as temp:
            src=Path(temp)/'excerpt.wav'
            wavfile.write(src,SR,a)
            report={**profile(a,args.start),**musical(a,SR,args.start),**meter(src)}
        write_json(out/'analysis.json',report)
        print({k:v for k,v in report.items() if not isinstance(v,list)})
    else:
        # Preserve the whole input. This command never silently trims a longer file to five minutes.
        src=out/'premaster.wav'
        ff('-v','error','-i',args.input,'-vn','-ac',2,'-ar',SR,'-c:a','pcm_f32le',src)
        result=master(src,out/'master.wav',args.lufs,args.peak)
        write_json(out/'report.json',result)
        print(result['after'],'target met:',result['target_met'])

if __name__=='__main__':
    try:main()
    except sp.CalledProcessError as e:
        if e.stderr:print(e.stderr.decode(errors='replace')[-1500:])
        raise
