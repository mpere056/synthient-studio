# Producing Synthient Studio soundtracks from a coding session

Start with the [session workflow](WORKFLOW.md) for musical decisions, sound design and revision checks. For Python music, see [SCORING.md](SCORING.md) and [the worked scores](studies.py). Cue can print an editable score, float stems, measured master and a frozen Studio session. Use native Score for directly editable Aurora clips.

For pitch, level and stereo comparisons, see [Transcribing sounds into Aurora](TRANSCRIPTION.md). Try both meters with the [listening examples](examples/README.md).

No browser actions are necessary. Use Node 22+ and the system Python with numpy, scipy and imageio-ffmpeg. These tools run locally. If bank.js is missing, run python build_bank.py. Use original synthesis for music and effects. Preserve approved voice takes. Keep source media and revision files separate.

For music briefs, consult the [six reference analyses and instrument tests](MUSIC_REFERENCES.md). They compare the native renderer with Blue Hour's Python instruments and cover musical timing, orchestration, stereo balance and loop transitions. Use `python reference_scan.py "reference.wav" --cuts 4 8` to compare sections of a local recording longer than 8.2 seconds.

## Run the example

From the repository root in PowerShell, run the following with a **fresh output directory**. The example authoring script regenerates Northern.json. To work on a different cue, give it a different score source and session filename.

```powershell
node northern.js
python finish.py build Northern.json my-print --mix northern.mix.json --stems
python finish.py analyze my-print/master.wav my-check
```

[The Northern Post](northern.js) contains three original Aurora patches, six tracks, timed markers, a recurring tune and a custom effect. [The mix](northern.mix.json) is independent of the notes. The project JSON reopens in Studio. For the delivered version always run the finishing pass. The browser and render.js preview the arrangement, channel levels, room and automatic dialogue ducking. They do not run the separate Python mix and mastering chain.

## Working order for a new short

1. Establish picture duration, time origin, frame rate, shot boundaries and any locked voice. Use the approved audio and actual edit. Note whether each scene needs music, a recognizable sound, room tone or a pause.
2. Use `python finish.py analyze video.mp4 scan --start 5 --duration 12` on a local media file or stem. Times in quiet ranges and change candidates include the start offset. Per-second levels start at the excerpt's first second. Analysis defaults to the first 300 seconds. Pass a new start for longer sources. Listen to the same windows. A transient could be a consonant, a drum or a cut.
3. Author a small JS score with Score, harmonic and curve. Save a named .local.json file. Choose a stable seed. Keep motif pitches separated from timing and orchestrate repetitions through different instruments. For a sound effect, layer attack, body and tail on separate tracks. For variations change one patch parameter per take.
4. Attach narration at the correct time with the command below. Use a fresh output filename. The session embeds 44.1 kHz stereo PCM16 audio. Imported takes are private project content. The original file stays untouched. Use role voice to trigger the music ducking envelope, fx or music for other uses. Use --trim for seconds to skip at the start of the recording and --at for the placement.
5. Build the mix, read report.json, audition the stereo and phone-check files, then listen at marker boundaries against picture. Revise a named track, patch or time window. Rebuild into a new directory to preserve the last audition. Measure the encoded video again after delivery encoding. Lossy encoding can change true peaks.

```powershell
python finish.py attach score.local.json voice.wav voiced.local.json --name Narration --at 0 --gain -2
python finish.py build voiced.local.json pass01 --mix mix.json --stems --lufs -14 --peak -1.2
python finish.py build effect.local.json effect01 --raw --stems
python finish.py master mix.wav delivery01 --lufs -14 --peak -1.2
```

Use --raw for very short effects. A single knock should not be scaled like a whole programme. Isolated master accepts a premixed audio file or video soundtrack and exports audio only. Build, analyze and master each create a directory and refuse to overwrite an existing one.

## Write, transform and revise

```js
const {Score,harmonic,curve}=require('./score.js');
const s=new Score({title:'Relay',bpm:104,fps:24,duration:8,seed:17});
const t=s.track('Bell',{db:-10,room:24,pan:.1});
const inst=s.patch('Thaw','Glassfall',q=>{
  q.osc[0].frames[1]=harmonic([1,.1,[.18,.13],0,.04]);
  q.lfo[0].points=curve([-1,.2,1,-.2,-1]);
  q.lfo[0].sync='1/4';
  q.routes[0]={src:'LFO 1',dst:'A position',depth:26};
});
s.mark('Catch',s.frame(18));
s.phrase(t,inst,'Catch',[[0,'A4',.5],[1,['C5','E5'],1,-2]],{spread:.018});
s.event(t,inst,3.25,.5,'G5',-4);
s.save('relay.local.json');
```

Phrase rows contain start beat relative to the cue, note or chord, length in beats and optional dB offset. Phrase options include semitone transpose, gain in dB, time stretch multiplier, swing as an extra beat fraction on half beats, human timing jitter in seconds and chord spread in seconds per note. Event uses absolute seconds or a marker label. Pitch accepts MIDI numbers or names such as F#4 and Bb3. s.p is the underlying editable Studio session. Preserve timeline headroom for releases and delay tails.

```js
const {Score}=require('./score.js');
const s=Score.open('relay.local.json');
const bell=s.channel('Bell');
s.edit(c=>c.track===bell && c.at>=3, c=>{c.at+=s.frame(2);c.db-=2});
s.revise('Thaw',q=>{q.mix.cutoff=3100;q.env[0].r=.45});
s.save('relay-v2.local.json');
```

## Aurora instrument

This is a native Studio instrument, not an external VST. Run `node -e "const s=require('./score.js');console.log(Object.keys(s.presets()),Aurora.controls,Aurora.sources,Aurora.destinations)"` for names, ranges and routing. Inspect a patch with `console.dir(require('./score.js').presets().Glassfall,{depth:2})`.

- Two oscillators each morph between two 256-point single cycles. Position runs from 0 to 100. Draw samples in −1 to 1, call Aurora.wave with a shape name, or use harmonic with up to 64 amplitudes or sine/cosine pairs. Each pair represents a harmonic relative to the fundamental. The oscillator reconstructs octave-limited tables without DC. The visual editor exposes the first 32 partials. Extreme drive and fast modulation can still add aliasing. Check high pitches by ear.
- Up to seven unison voices per oscillator. Spread specifies maximum cents each side. Width pans the spread voices. Changing phase rotates the cycle. Voices are generated at the requested pitch. A note's length is its gate, followed by its release inside the project duration. Adjacent notes can overlap.
- The filter is a stereo state-variable design with four modes and drive before filtering. Amp and auxiliary envelopes use attack, decay and release seconds and sustain percent. LFO phase resets on each note by default. Set clock to project for arrangement time and beats to a positive cycle length for custom meter. Custom curves use 256 bipolar points. Standard bar divisions assume four beats per bar. Six rows sum modulation before bounds. At 100% depth pitch spans 12 semitones, fine spans 100 cents and cutoff spans six octaves. Key is centered at C4 with a three-octave range either way. Other destinations cover their normalized range.
- Save reusable patches as JSON objects with name and aurora fields. Pass the aurora object instead of a factory name to s.patch. To audition in Studio, open Aurora, load the patch, play the on-screen keys or computer row A W S E D F T G Y H U J K, and inspect the scope. Teal is the selected cycle. Gold shows the blend before modulation. Add creates a new asset. Update replaces all uses of an existing patch. Voice preview is pre-channel with its own protective saturation. The rendered project includes channel processing and its master bus.

## Finishing, diagnostics and handoff

The default mix map is empty. In a JSON mix file, channels maps exact track names to processor settings. master accepts the same fields. The optional external array can add full-resolution files relative to the mix file, for example `{"external":[{"file":"texture.wav","name":"Texture","at":2,"trim":0.1}]}`. These files bypass the DAW and its ducking and are cropped to the project. Keep dialogue on a voice track for automatic ducking. Use unique names.

Processing order per track is high-pass hp and low-pass lp in Hz, peak eq rows [Hz,Q,dB], optional motion, stereo linked compress [threshold dBFS,ratio,attack ms,release ms], width multiplier, ping-pong delay [seconds,feedback,wet], gain in dB, automation [seconds,dB] knots and fade [in seconds,out seconds]. Values between automation points interpolate linearly in dB. End values hold. The engine's room effect, mute/solo, panning and voice ducking precede these processors. Float stems include channel processing. Their sum precedes master gain and bus processing.

For example, this mix map takes the edge off the Bell part in the Relay example as it reaches the next phrase. The cutoff moves in Hz. The fader moves in dB. Both timelines use project seconds. Bypass each move separately before keeping it. To hear a change only on a single attack, edit that clip's patch or expression instead.

```json
{
  "channels": {
    "Bell": {
      "motion": {"cutoff": [[2.9, 9500], [3.25, 4200], [3.8, 9500]]},
      "automation": [[3.1, 0], [3.25, -2], [3.65, 0]]
    }
  }
}
```

- premaster.wav is stereo 32-bit float. The final master is 24-bit PCM. Mastering applies gain, 4× oversampled limiting, resampling and repeat measurement with FFmpeg EBU R128. Targets are adjustable. The default is −14 LUFS and −1.2 dBTP. Review target_met, peak ceiling and duration_delta_samples. A severe limit can damage dynamics even when numbers pass. Lower the target or fix the mix.
- report.json includes stem peaks, mono loss, correlation, compressor reduction, marker list, master passes and possible dialogue competition. For active voice windows the comparison uses non-overlapping 200 ms mid-channel blocks, before master processing. It flags voice-minus-bed margins below 3 dB in 200–900 and 1500–4000 Hz. A breathing pause, effect or intentional overlap can be a false positive. Listen to each flagged phrase before cutting background frequencies. A phone check is a bandwidth-limited mono audition, not a physical device test.
- analysis.json and the mix profile include mono frequency-band power, RMS, pulse candidates from spectral-change autocorrelation, and prominent pitch classes from spectral peaks in four-second windows. Values are descriptive. Pulse estimates can lock to speech or half/double time. Overtones may dominate pitch-class weights. These are not track IDs, chord labels, isolated stems or automatic transcriptions.
- The production manifest, mix settings, score source and project JSON are the recall set. Preserve external sources and the generated bank. Save independent versions of any user-approved takes. Never report an audition or listening test that was only measured.

## Checks

```powershell
node test.js
node test-production.js
node test-motion.js
python check_finish.py
python check_cue.py
python check_longform.py
```

The tests cover bank and patch playback, note frequency, deterministic revisions, JSON round trips, generated tone analysis, source import, stem reconstruction, dialogue checks and mastered duration.
