"""Offline, editable scores for Synthient Studio. Times in beats unless explicitly in seconds."""
import argparse
import base64
import re
import zlib
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np
from scipy.io import wavfile

from finish import (SR, db, decode, ff, finish, gain, load_json, master, meter,
                    output, phone_check, process, stats, write_json)
from motion import modulate, periodic, returns
from players import VOICES, curve, play


def stem_seed(seed, name, index=0):
    # Reordering unrelated tracks must leave every existing performance intact.
    return zlib.crc32(name.encode(), seed+index) & 0xffffffff


def place(track, x, start, loop):
    if loop:
        while len(x):
            start %= len(track)
            size = min(len(track)-start, len(x))
            track[start:start+size] += x[:size]
            x = x[size:]
            start += size
    else:
        if start < 0:
            x, start = x[-start:], 0
        end = min(len(track), start+len(x))
        if end > start:
            track[start:end] += x[:end-start]


def master_cycle(audio, path, target, ceiling):
    """Warm the lookahead limiter, then take a sample-exact central cycle."""
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        wavfile.write(tmp/'triple.wav', SR, np.tile(audio, (3, 1)))
        n = len(audio)
        trials = []
        adjusted = target
        for _ in range(3):
            result = master(tmp/'triple.wav', tmp/'full.wav', adjusted, ceiling)
            ff('-v','error','-y','-i',tmp/'full.wav','-af',f'atrim=start_sample={n}:end_sample={2*n}',
               '-c:a','pcm_s24le',path)
            result['three_cycle_after'] = result['after']
            result['after'] = meter(path)
            error = target-result['after']['lufs']
            trials.append(dict(input_target=adjusted, **result['after']))
            if abs(error) <= .25:
                break
            adjusted = float(np.clip(adjusted+error,-36,-8))
    result['cycle_trials'] = trials
    result['requested_lufs'] = target
    result['target_met'] = abs(result['after']['lufs']-target) <= .25
    if result['after']['true_peak_dbtp'] > ceiling:
        raise ValueError('Peak ceiling exceeded on loop')
    check = decode(path)
    if len(check) != n:
        raise ValueError('Wrong loop length')
    edge = np.abs(check[0]-check[-1]).max()
    typical = np.quantile(np.abs(np.diff(check, axis=0)), .999)
    result['seam_step'] = float(edge)
    result['step_p999'] = float(typical)
    result['duration_delta_samples'] = len(check)-n
    result['playback'] = stats(check)
    phone_check(check, path.parent)
    wavfile.write(path.parent/'three-passes.wav', SR, np.tile(check, (3, 1)))
    return result


def freeze(tracks, score, path):
    """Studio playback copy with embedded post-fader stems. Keep score.json for edits."""
    p = dict(title=score.title, version=1, bpm=score.bpm, fps=30,
             duration=score.frames/SR, master=0, duck=0, tracks=[], assets={}, clips=[],
             markers=[dict(name=k, at=b*score.beat) for k, b in score.markers.items()])
    for i, (name, x) in enumerate(tracks.items()):
        # Leave headroom on loud stems, with playback gain restoring the level.
        trim = max(1, float(abs(x).max())*1.01)
        if trim > gain(12):
            raise ValueError(f'Reduce {name} before freezing')
        data = np.rint(x*(32767/trim)).astype('<i2')
        key = f'Print {i+1}'
        p['assets'][key] = dict(group='Imports', channels=2,
                                samples={'60':base64.b64encode(data.tobytes()).decode()})
        color = ['#5addc3','#9bafff','#f2b461','#ec8aaa'][i%4]
        p['tracks'].append(dict(name=name, role='music', color=color, db=float(db(trim*trim)),
                                pan=0, room=0, mute=False, solo=False))
        p['clips'].append(dict(track=i, sound=key, at=0, note=60, len=p['duration'],
                               db=0, offset=0, attack=0, release=0, tone=100, reverse=False))
    write_json(path, p)


class Cue:
    def __init__(self, title, bpm, beats, seed=42, loop=False, meter_beats=4,
                 space=None, tracks=None, markers=None, bus=None):
        self.title, self.bpm, self.beats = title, bpm, beats
        self.seed, self.loop, self.meter_beats = seed, loop, meter_beats
        self.space, self.tracks, self.markers, self.bus = space or {}, tracks or {}, markers or {}, bus or {}
        if not 30 <= bpm <= 240 or not 1 <= beats*60/bpm <= 300 or meter_beats <= 0:
            raise ValueError('Use 30–240 BPM, positive bar length and a 1–300 second score')
        if not isinstance(seed,int) or not 0 <= seed < 2**32:
            raise ValueError('Use an unsigned 32 bit seed')

    @property
    def beat(self):
        return 60/self.bpm

    @property
    def frames(self):
        return round(self.beat*self.beats*SR)

    def bar(self, index):
        return index*self.meter_beats

    def track(self, name, instrument, *, db=-15, pan=0, echo=0, room=0,
              groove=None, motion=None, level=None, mix=None, duck=None):
        if name in self.tracks or name in ('Room','Echo') or instrument not in VOICES:
            raise ValueError(f'Duplicate/reserved track or unknown sound {name} {instrument}')
        self.tracks[name] = dict(instrument=instrument, db=db, pan=pan, room=room, echo=echo,
                                 groove=groove or {}, motion=motion or {}, level=level or [],
                                 mix=mix or {}, duck=duck, events=[])
        return name

    def note(self, track, at, n=60, length=.25, v=.8, **controls):
        self.tracks[track]['events'].append(dict(at=at, n=n, length=length, v=v, controls=controls))
        return self

    def phrase(self, track, rows, at=0, spread_ms=0, transpose=0):
        for b, notes, length, v, *params in rows:
            for i, n in enumerate(notes if isinstance(notes, (list, tuple)) else [notes]):
                self.note(track, at+b+i*spread_ms/(1000*self.beat), n+transpose, length, v,
                          **(params[0] if params else {}))
        return self

    def line(self, track, at, length, rows, v=.8, **controls):
        """A single connected gate. Rows are [beat, MIDI pitch, glide beats]."""
        if not rows or rows[0][0] != 0:
            raise ValueError('Start a connected line at beat zero')
        root = rows[0][1]
        bend = [[0,0]]
        for b, n, slide in rows[1:]:
            if slide <= 0 or b < bend[-1][0] or b+slide > length:
                raise ValueError('Overlapping or out of range slide')
            if b > bend[-1][0]:
                bend.append([b,bend[-1][1]])
            bend.append([b+slide,n-root])
        return self.note(track,at,root,length,v,bend=bend,**controls)

    def _performance(self, name, spec):
        groove = spec['groove']
        if set(groove)-{'step','ms','velocity','jitter_ms'}:
            raise ValueError('Use step, ms, velocity, jitter_ms')
        offsets, accents = groove.get('ms',[0]), groove.get('velocity',[1])
        step = groove.get('step',.25)
        jitter = groove.get('jitter_ms',0)
        if step <= 0 or not offsets or not accents or jitter < 0:
            raise ValueError('Invalid groove')
        for i,e in enumerate(spec['events']):
            if not 0 <= e['at'] < self.beats:
                raise ValueError(f'Event outside score {name} {e}')
            pos = round(e['at']/step)
            seed = stem_seed(self.seed, name, i)
            offset = offsets[pos%len(offsets)]+np.random.default_rng(seed).uniform(-jitter,jitter)
            at = round(SR*(e['at']*self.beat+offset*.001))
            v = e['v']*accents[pos%len(accents)]
            bend = {}
            for k, shape in e['controls'].items():
                if k in ('bend','expression','vowel','shape','color') and not np.isscalar(shape):
                    shape = [[b*self.beat, val] for b,val in shape]
                bend[k] = shape
            yield at, v, seed, e, bend

    def _insert(self, x, mix, motion, level):
        if self.loop and set(mix) & {'delay','fade','motion','automation'}:
            raise ValueError('Use beat lanes and the echo send for loops')
        if mix:
            def insert(y):
                process(y, mix)
                return y
            x = periodic(x, insert, self.loop, max(1, mix.get('compress',[0]*4)[3]*.01))
        if motion:
            def moving(y):
                # Repeat the control signal with the same sample boundaries as audio.
                pad = (len(y)-len(x))//2
                b = ((np.arange(len(y))-pad)%len(x))*self.beats/len(x)
                lanes = {k:v if k=='split_hz' else curve(b,v) for k,v in motion.items()}
                modulate(y, lanes, sampled=True)
                return y
            x = periodic(x, moving, self.loop, .8)
        if len(level):
            x *= gain(curve(np.arange(len(x))*self.beats/len(x), level))[:,None]
        return x

    def render(self):
        if not self.tracks or any(not 0 <= b <= self.beats for b in self.markers.values()):
            raise ValueError('Missing tracks or invalid markers')
        parts, warnings = {}, []
        room_in = np.zeros((self.frames,2), dtype=np.float32)
        echo_in = np.zeros_like(room_in)
        b = np.arange(self.frames)*self.beats/self.frames
        for name, spec in self.tracks.items():
            x = np.zeros_like(room_in)
            for at,v,seed,e,controls in self._performance(name,spec):
                note = play(spec['instrument'], e['n'], e['length']*self.beat, v, seed, **controls)
                if note.ndim == 1:
                    note = note[:,None]
                if not self.loop and (at < 0 or at+len(note)>len(x)):
                    warnings.append(f'{name} at beat {e["at"]} crosses boundary')
                place(x, note, at, self.loop)
            x = self._insert(x, spec['mix'], spec['motion'], spec['level'])
            pan = np.clip(curve(b,spec['pan']), -1, 1)
            x *= gain(spec['db'])*np.sqrt(np.column_stack((1-pan, 1+pan)))
            if spec['duck']:
                key, depth, release = spec['duck']
                if not (0 < release <= 5 and 0 <= depth <= 60):
                    raise ValueError('Use [source track, positive depth dB, release seconds]')
                t = np.arange(round(release*5*SR))/SR
                dip = -depth*(1-np.exp(-t/.002))*np.exp(-t/release)
                reduction = np.zeros(self.frames)
                for hit, velocity, *_ in self._performance(key, self.tracks[key]):
                    place(reduction, dip*velocity, hit, self.loop)
                x *= gain(reduction)[:,None]
            if not np.isfinite(x).all():
                raise ValueError('Nonfinite stem '+name)
            parts[name] = x
            room_in += x*curve(b, spec['room'])[:,None]
            echo_in += x*curve(b, spec['echo'])[:,None]
        echo, room = returns(room_in, echo_in, self.beat, self.loop, self.seed, **self.space)
        if echo.any():
            parts['Echo'] = echo.astype('float32')
        if room.any():
            parts['Room'] = room.astype('float32')
        return parts, warnings

    def print(self, folder, lufs=-14, peak=-1.2, studio=False, raw=False):
        folder = output(folder)
        write_json(folder/'score.json', vars(self))
        parts, warnings = self.render()
        report = dict(warnings=warnings, stems={}, frames=self.frames, loop=self.loop,
                      markers=self.markers, bus=self.bus)
        for i,(name,x) in enumerate(parts.items()):
            key = f'{i+1:02d}-'+re.sub('[^a-zA-Z0-9_-]+','_',name)
            report['stems'][key] = dict(name=name, **stats(x))
            wavfile.write(folder/(key+'.wav'), SR, x)
        if studio:
            freeze(parts, self, folder/'studio.local.json')
        audio = self._insert(sum(parts.values()), self.bus, {}, [])
        if not np.isfinite(audio).all():
            raise ValueError('Nonfinite bus output')
        if not self.loop or raw:
            finish(audio, folder, SimpleNamespace(raw=raw,lufs=lufs,peak=peak), report)
        else:
            wavfile.write(folder/'premaster.wav', SR, audio)
            m = master_cycle(audio, folder/'master.wav', lufs, peak)
            report.update(master=m, mix=stats(audio))
            if not m['target_met']:
                warnings.append('Single cycle loudness outside tolerance')
            if m['seam_step'] > max(.001, m['step_p999']):
                warnings.append('Check unusually large step at loop join')
            write_json(folder/'report.json', report)
        return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('score', type=Path)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--lufs', type=float, default=-14)
    parser.add_argument('--peak', type=float, default=-1.2)
    parser.add_argument('--studio', action='store_true')
    parser.add_argument('--raw', action='store_true')
    args = parser.parse_args()
    info = Cue(**load_json(args.score)).print(args.folder,args.lufs,args.peak,args.studio,args.raw)
    print(info.get('master',{}).get('after',{}), info['warnings'])
