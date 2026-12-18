"""Short-form soundtrack diagnostics used by finish.py. All spectral estimates are mix-wide."""
import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d

def musical(a,sr,start=0):
    # Periodicity of positive log-spectrum changes. Candidate pulse rates, not a metronome lock.
    x=signal.resample_poly(a.mean(axis=1),1,4)
    fs=sr/4
    hop=110
    onset=[]
    prev=None
    for i in range(0,len(x)-1023,hop*300):
        part=x[i:i+hop*299+1024]
        frames=np.lib.stride_tricks.sliding_window_view(part,1024)[::hop]
        spec=np.log1p(np.abs(np.fft.rfft(frames*np.hanning(1024))))
        change=np.diff(spec,axis=0,prepend=prev if prev is not None else spec[:1])
        prev=spec[-1:]
        onset.extend(np.maximum(0,change).mean(axis=1))
    candidates=[]
    if len(onset)>500 and np.max(onset)>.01:
        novelty=np.maximum(0,np.array(onset)-gaussian_filter1d(onset,12))
        r=signal.correlate(novelty,novelty,method="fft")[len(novelty)-1:]
        r=r/max(r[0],1e-9)
        peaks=signal.find_peaks(r,distance=3,height=.08)[0]
        for j in sorted(peaks,key=lambda k:-r[k]):
            bpm=60*fs/(j*hop)
            if 55<=bpm<=200:
                candidates.append(dict(bpm=round(bpm,1),correlation=round(float(r[j]),3)))
            if len(candidates)==4:break
    # Peak bins voted into equal-tempered pitch classes. Reject flat/noise-like spectra.
    names='C C# D D# E F F# G G# A A# B'.split()
    votes=np.zeros(12)
    phrases=[]
    for i in range(0,len(x),44100):
        block=x[i:i+44100]
        if len(block)<2048:continue
        f,power=signal.welch(block,fs,nperseg=min(len(block),4096),nfft=16384)
        sel=(f>70)&(f<1700)
        pk=signal.find_peaks(power)[0]
        pk=pk[sel[pk]]
        cell=np.zeros(12)
        if len(pk) and power[pk].max()>1e-10:
            threshold=max(np.median(power[sel])*30,power[pk].max()*.003)
            for j in sorted(pk,key=lambda j:-power[j])[:16]:
                if power[j]<threshold:break
                note=int(round(69+12*np.log2(f[j]/440)))
                cell[note%12]+=np.sqrt(power[j])
        if cell.sum():
            votes+=cell
            phrases.append([round(start+i/fs,2),[names[j] for j in np.argsort(-cell)[:4] if cell[j]>0]])
    return dict(pulse_candidates=candidates,
                pitch_class_weights={n:round(float(v/max(votes.sum(),1e-12)),4) for n,v in zip(names,votes)},
                prominent_classes_per_4s=phrases)

def speech_check(voice,others,sr):
    # Windowed mid-channel energy contrast. Only score when the supplied voice bus is active.
    def rms(x):
        win=sr//5
        blocks=np.pad(x,(0,(-len(x))%win)).reshape(-1,win)
        return 10*np.log10(np.maximum(1e-12,np.mean(blocks**2,axis=1)))
    broadband=rms(voice)
    active=broadband>max(-52,broadband.max()-28)
    results={}
    for lo,hi in [(200,900),(1500,4000)]:
        sos=signal.butter(3,[lo,hi],fs=sr,btype='bandpass',output='sos')
        speech=rms(signal.sosfilt(sos,voice))
        bed=rms(signal.sosfilt(sos,others))
        keep=np.where(active&(speech>-65)&(bed>-65))[0]
        diff=speech-bed
        alerts=[]
        for j in sorted(keep,key=lambda i:diff[i]):
            if diff[j]>=3 or len(alerts)>=10:break
            if all(abs(j/5-x['time_s'])>=.59 for x in alerts):
                alerts.append(dict(time_s=round(j/5,1),voice_minus_bed_db=round(float(diff[j]),2)))
        results[f'{lo}-{hi}']=dict(overlap_windows=len(keep),
             median_margin_db=round(float(np.median(diff[keep])),2) if len(keep) else None,listen_here=alerts)
    return results
