# Synthient Studio music production

Use the [session workflow](WORKFLOW.md) to choose a renderer and plan the next pass. This reference covers score authoring and playback.

For longer electronic arrangements see the [FLY reconstruction](FLY.md). The new Python voices are ribbon, stack, sinebass, formant and roll. They bring the available player and articulation count to 24. The longform.py print path supports dry lanes and saved multiband automation for long sessions. Use check_longform.py to test recall.

The [second FLY pass](FLY_V2.md) adds continuous expression, stack brightness, growl diffusion, drum skin and snare controls. For a performance aligned to a guide, longform.py can learn mid/side EQ and fast three-band volume curves with `--reference guide.wav --detail`. Recall the resulting `automation.json` with `--automation`. The saved file chooses the processing mode. Keep a new song's arrangement independent of the FLY automation.

Read the [musical flow comparisons](MUSICAL_FLOW.md) before arranging a new cue. The six studies demonstrate the instruments. Their repeated accompaniments and abrupt handoffs need another pass when writing for a scene.

For a new original cue, use [studies.py](studies.py) as a set of small working scores. They demonstrate the techniques in [the reference study](MUSIC_REFERENCES.md). No attached recording supplies samples or an impulse response. For dialogue and picture edits keep using [the production guide](PRODUCTION.md).

## Choose a path

- **Python Cue** for music with custom players, phrase-level controls, printed stereo effects, cyclic processing, isolated stems and measured mastering. Change notes in the source or in the generated score.json. The Python renderer runs locally and needs numpy, scipy and imageio-ffmpeg. Tested with Python 3.12.
- **Native Score and Aurora** for directly editable Studio clips, wavetable patches, track ducking and synthesis in the shared JS engine. The same project plays in Node and Studio. The new project clock and per-clip expression are available on this path.
- **Combine them** by printing a Cue with studio=True, then opening studio.local.json in Score or Studio. Each instrument and effect return is frozen as an editable audio clip on a separate track. Add new native parts or attach dialogue, then run finish.py build. For maximum precision, reference float WAVs using the external array in a native mix file. External layers bypass automatic dialogue ducking. Avoid including the same stem twice.

The original Blue Hour arrangement still renders with `python blue_hour.py new-blue-print`. Its kit, electric piano, lead, bass, pad, bell and room now live in [blue_instruments.py](blue_instruments.py). A fixed-seed recall produced byte-identical float and mastered files.

## Auditions and recall

Run these commands from the repository root. Each print requires a new folder.

```powershell
python studies.py session-print --studio
python cue.py session-print/window/score.json revision-print --studio --lufs -14 --peak -1.2
node render.js revision-print/studio.local.json revision-print/preview.wav
```

The first command generates a listening reel, chapter index and six directories. Each contains a score, numbered stereo float stems, premaster, measured 24-bit master, phone check and report. --studio additionally embeds a 16-bit preview of each post-fader stem in a local Studio session. The Studio preview has its own trim and clip smoothing. The Cue bus, limiter and circular processing belong to the Python render. Use the mastered WAV for delivery. --raw skips mastering for comparisons and short sounds.

| Study | Start in reel | How to reuse it |
|---|---:|---|
| Window Seat | 0.00 s | Layer an offset kit, rolled keys and plucks. Pull the bass out before the loop returns. |
| Downshift | 10.55 s | Separate a mono fundamental and moving resonances. Add a second high part and drive above a crossover. |
| Undertow | 17.77 s | Run a slow resonant sweep across 64 short gates. Listen to the dry pulse and the filtered repeats separately. |
| The Missing Mitten | 26.32 s | Trade a comic figure between reed, short bows, sustained strings, flute and horn. |
| Seventh Landing | 36.47 s | Build an accent cycle seven beats long. Increase the held material across the gaps. |
| Lake Glass | 48.68 s | Delay a pitch bend after the attack. Sustain a stereo bed across the join. |

The reel is a 16-bit listening copy with short fades on the loop examples. The separate 24-bit masters retain their true boundaries. The modeled acoustic players are intended for stylized scoring. They have no recorded concert-hall samples. Short notes and reduced arrangements are their strongest use. Check exposed held notes for synthetic timbre.

## Write and revise

```python
from cue import Cue
c = Cue('After dusk', bpm=108, beats=14, meter_beats=7, loop=True, seed=31,
        space=dict(rt=2.9, delay=.75, feedback=.32))
c.markers['Answer'] = c.bar(1)
c.track('Steps', 'pulse', db=-15, echo=.23, room=.19,
        groove=dict(step=.25, ms=[0,11,1,9], velocity=[1,.64,.77,.61], jitter_ms=1.5),
        motion=dict(cutoff=[[0,325],[7,1560],[14,325]], resonance=.59))
c.track('Arc', 'glide', db=-17, room=.42, pan=-.18)
for i in range(56):
    c.note('Steps', i/4, [50,57,65,62][i%4], .17, .8)
c.line('Arc', 1, 5, [(0,69),(.7,72,.4),(3,65,.56)], .78)
c.line('Arc', 8, 5, [(0,67),(1,62,.6),(2.8,64,.3)], .72)
c.print('after-dusk-print', studio=True)
```

Set the seed before composing. Each track name and event index determines a variation seed. Changing another track or reordering tracks leaves the existing performances intact. Inserting notes earlier in the same event list changes the later variations. Keep the score and original source for recall.

### Time and touch

- Cue time uses **beats**. The project has one tempo, a total number of beats and an optional meter_beats for zero-based bar positions. Choose beats = seconds × bpm / 60 for a picture lock. The frame count is rounded once to the nearest sample at 44.1 kHz. Markers use beats.
- note takes a track, beat, MIDI pitch in 12–108, length in beats and velocity in 0–1. The gate controls sustained instruments. Kick, snap and bell have their own decays. Hat length sets decay. Release tails extend beyond gates. phrase rows hold beat, note or chord, length, velocity and an optional control dictionary. Pass spread_ms for strumming and transpose in semitones.
- Groove maps the nearest step to cyclic timing offsets in ms and velocity multipliers. Offset and accent lists repeat independently. Keep the resulting velocity within 0–1. Small seeded jitter adds variation around these offsets.
- For one continuous phrase use line. Its first row is (0, pitch). Each later row is (start beat, destination pitch, glide duration). The pitch holds until each slide. Non-overlapping smooth transitions share one attack and release. Use separate note calls to retrigger.
- Local note controls bend in semitones, expression as a multiplier and vowel as a position accept numbers or increasing beat/value pairs relative to the note. Curves hold their ends and ease between knots.

### Players

| Voice | Controls and behavior |
|---|---|
| kick, snare, hat | Generated drum and noise transients. Trigger notes at the desired beats. |
| keys, bass, lead, pad, bell | Blue Hour voices. The keys change tine brightness with velocity. bass and lead accept glide as an initial semitone offset. |
| guitar, pizz | Fractional delay feedback strings, position-dependent pick cancellation, touch and body resonances. |
| strings, spiccato, marcato | Four independently detuned bowed voices in stereo with different onset timing, bow attack and vibrato. Sustain follows the actual gate. |
| reed, horn, flute, glide | Connected additive voices with breath or soft attack. These and the bowed players take expression, bend and vibrato depth multiplier. |
| growl | Three moving resonances. vowel moves from 0 to 3. drive sets upper saturation in dB at 4× rate. edge sets harmonic floor. sub and upper control the two paths independently. bend moves both. Use upper=0 to isolate the fundamental. |
| pulse | A short harmonic pluck for filtering across time. |
| ribbon | Single sliding lead. Raise `shape` from a pure tone towards a driven, brighter wave. Use `line` across bar lines and vary expression independently of pitch. |
| stack | Seven detuned voices per note. Use `spread` in cents, `shape` for wave blend, `drive` for density and `bite` for high-frequency detail. Check a full chord for buildup. |
| sinebass | Independent mono fundamental. `shape` adds second and third harmonics. Write its duration explicitly. If paired with `growl`, audition the latter with `sub=0` to avoid duplicate fundamentals. |
| formant | Upper bass with a moving `color` from 0 to 3. `grit` adds a stereo comb texture, `bite` adds a pitched resonance and breath, and `diffuse` blends a less periodic detuned layer. Use `color` here and `vowel` on growl. |
| roll | Tuned fill. Omitting `shell` gives the original decaying strike. Setting `shell` selects the drum model, from a resonant head at 0 toward snare noise at 1. Program individual hits, changing spacing, pitch and accent toward the arrival. |

The last five [electronic voices](electronic.py) share the following controls. See the [bass ending exercise](WORKFLOW.md#try-two-bass-endings) for working values.

- In a Cue score, `bend` is a semitone offset, `expression` a gain multiplier clipped to 0–2, `shape` a 0–1 blend and `color` the formant position. These accept scalars or increasing note-relative beat/value pairs. `line` supplies the bend itself. Direct calls to `players.play` take seconds for curve times.
- `attack` and `release` are seconds, even in Cue. The ranges are 0.0001–4 and 0.001–5 respectively. `flutter` is pitch depth in semitones at 5.05 Hz. `cycles` specifies 0–128 modulation cycles across the gate, with `depth` from 0 to 1 controlling the volume dip. Lengthening the gate slows the same cycle count.
- `bite`, `grit`, `diffuse` and `shell` take scalar values from 0 to 1 where supported. `spread` is 0–65 cents on stack. Electronic `drive` is a scalar factor from 0 to 24 where supported. The separate growl player and motion drive use dB.

### Long-form recall

Use plain dry tracks, groove, note controls, level and pan. A Cue with track motion, inserts, sends, ducking, loop processing or a bus needs `cue.py`. Use [the calibration checklist](WORKFLOW.md#reference-assisted-reconstruction) before learning curves. These commands assume a long-form-compatible score and distinct output folders.

```powershell
python longform.py session.local.json dry-print
python longform.py session.local.json calibrated-print --reference guide.wav --detail --lufs -12
python longform.py calibrated-print/score.json recall-print --automation calibrated-print/automation.json --lufs -12
```

The first run's `dry.wav` is the unprocessed sum. Its premaster still includes saturation. A detail print applies a short shared room, mid/side EQ, three-band volume automation and a linear trim before mastering. The saved automation selects the processing mode on recall. Retain the original loudness flag as well. [FLY V2](FLY_V2.md#recall) includes a full example.

### Mix and master

1. Each track has a static mix dictionary compatible with finish.process. Use hp, lp, eq and compress for corrective work. For Cue loops put time-varying processing in the beat lanes below. Static inserts run with wraparound history.
2. The motion dictionary runs after mix. Use cutoff in Hz, resonance from 0–1, drive in dB from 0–30, width as a multiplier and pan from −1 to +1. Inputs can be constants or project-beat curves. Optional split_hz is a **fixed** crossover between 65 and 4000 Hz for high-band drive. The moving filter blends warmed neighboring filters spaced one sixth of an octave apart. It trades processing time for continuous movement across note boundaries.
3. Set track db for trim, level to a project-beat dB curve, and pan for balance. duck=[source track, maximum dB reduction, release seconds] follows the source's scheduled attacks and velocity. This is a rhythmic envelope, separate from Studio's audio-triggered dialogue ducking.
4. room and echo are post-fader send amounts, constant or automated in beats. The Echo bus alternates channels with filtered taps. The Room bus convolves a seeded stereo impulse response with early reflections and a diffuse decay. Set space with rt and predelay in seconds, damping in Hz, delay in beats and feedback and diffuse as fractions. diffuse is the echo send into the room.
5. Stems include processing and sends are printed as separate returns. Summing the numbered stems reconstructs the signal entering the optional bus dictionary. For a native Studio project, finish.py build also accepts motion in a channel or master mix map. In those maps, curve positions are **seconds**, consistent with the existing finishing API.
6. A loop wraps note releases and send tails, primes processors and masters three cycles before taking the middle one. The final file is measured again. Inspect seam_step versus step_p999, play three-passes.wav across both joins and listen to the phone check. Match control endpoints unless the cut is intentional. A small sample step cannot guarantee a musical join. Frozen clip playback in Studio can alter a seam. Use the loop master directly.
7. Keep report.json, score.json and the generator together. For large scores print only the needed sections while iterating. Stereo float processing, long sustains, filtering and embedding every stem use substantial memory. A score file contains the musical events and mix. Supply the same print flags for the same delivery.

## Native Aurora additions

```js
const {Score}=require('./score.js');
const s=new Score({duration:9,bpm:112});
const t=s.track('Orbit');
const sound=s.patch('Breathe','Snow Pluck',q=>{
  Object.assign(q.lfo[0],{clock:'project',beats:7});
  q.routes[0]={src:'LFO 1',dst:'Cutoff',depth:35};
});
for(let j=0;j<28;j++)s.event(t,sound,s.beats(j/4),.09,53,-6);
const lead=s.patch('Arc','Polar Drift');
s.legato(t,lead,4,6,[[0,'D4'],[1,'F4',.34],[3.5,'A4',.7]],-7,
         {pan:[[0,-.52],[2,.45]],cutoff:[[0,-1],[1,.6],[3,-1]]});
s.save('orbit.local.json');
```

Clock defaults to note. project follows arrangement time during rendering. An explicit beats value overrides sync and rate. Select a standard speed division in the editor to remove this override. Live keyboard audition has no arrangement playhead. The optional clip expression object holds pitch offsets in semitones, cutoff offsets in octaves, db, drive offsets in dB and pan. Times are seconds from the untrimmed source start. The legato rows themselves are in beats. Saved native projects retain these curves. Existing sessions keep their default trigger behavior.

## Regression checks

Run `node test.js`, `node test-production.js`, `node test-motion.js`, `python check_finish.py`, `python check_cue.py` and `python check_longform.py`. The tests include project-phase cache isolation, seven-beat timing, continuous pitch, five-second stereo sustain, touch and pick variation, sub isolation, filter movement, boundary wrap, stem reconstruction, score recall, mastered length, frozen Studio playback and detailed automation recall.
