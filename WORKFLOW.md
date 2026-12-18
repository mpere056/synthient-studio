# Synthient Studio session workflow

Use this guide when composing, designing sounds or revising a mix from code. Start from the last approved take. Keep it playable while working on a new version.

**First listen.** Play the cue straight through at a comfortable level. Write down the first instant the ear loses the phrase, the picture loses focus or the next sound feels unprepared. Loop the two seconds around that spot. Find which part ends, enters or changes character. Try one edit there before changing the master.

[Choose a renderer](#choose-a-renderer) · [Compose](#write-the-transition-first) · [Example](#try-two-bass-endings) · [Design sounds](#shape-the-sound) · [Troubleshoot](#diagnose-by-ear) · [Compare](#compare-takes) · [Deliver](#finish-and-recall)

## Choose a renderer

Run commands from the repository root. Python 3.12 with NumPy, SciPy and imageio-ffmpeg supports the offline workflow. Native sessions also use Node 22+ and the local bank. See [bank setup](README.md#sound-bank-and-limits). Give each take a new output folder ending in `-print`. Preserve the generator as well as its outputs.

| Job | Start with | What stays editable |
|---|---|---|
| Original score, loop or phrase study | [Python Cue](SCORING.md) and [rephrased examples](phrasing.py) | Notes, articulation, inserts, motion, sends, rhythmic ducking and loop boundaries |
| Wavetable instrument, custom effect, picture edit or dialogue | [Native Score and Aurora](PRODUCTION.md) | Studio clips and patches in the native project, finishing moves in a separate mix file |
| Python music under a native edit | Cue with `--studio` for frozen clips, or [external float stems](PRODUCTION.md#finishing-diagnostics-and-handoff) | Edit notes in Cue. Reprint after changing the performance. Use each stem once. External layers bypass voice ducking. |
| Long, non-looping electronic arrangement | [Long-form print](longform.py) and [FLY V2](FLY_V2.md) | Score, track level and pan, dry parts, optional calibrated bus curves. This path rejects Cue inserts, sends, ducking, buses and loops. |

For a [transcription](TRANSCRIPTION.md), use the pitch meter to locate possible notes and the band meter to compare levels and stereo width. Write the notes, bends and noise envelopes in the score. The [listening examples](examples/README.md) demonstrate each meter on a finished master.

**Check the clock before editing.** Cue notes and markers use project beats. A note's bend, shape, color and expression use beats from its own start. Electronic attack and release use seconds. Native events and markers use seconds, phrase rows use beats, and Aurora clip expression uses source-relative seconds. Native finishing automation uses seconds. At fixed tempo, beat = frame × BPM / (60 × fps). Calculate absolute positions before rounding. Keep the real cut and voice in sync even when a musical pickup comes earlier.

## Write the transition first

1. **Define the job.** Establish duration, music-only or full soundtrack, loop or ending, and any locked picture or speech. For a short, mark the setup, turn, payoff and space after it. Name the sound that should hold attention at each point.
2. **Take a reference apart by ear.** Track one line per pass. Tap the subdivision, follow the bass through rests, hum the foreground, then listen only for tails and width. Mark both starts and ends. Label observations, inferred pitches and proposed production choices separately. A stereo file, analysis sidecar or prominent spectral peak alone cannot identify the original tracks or patches.
3. **Write a small dry passage around the hardest change.** Begin with the pulse, a bass contour and one phrase. Sing the pickup, peak, rest and landing. At the boundary, specify what continues, what stops together and what answers. Try an early pickup, a held common tone or a deliberately empty beat. Keep the version where the arrival makes sense with the lead muted too.
4. **Give the return a reason.** Preserve a recognizable interval or rhythm. Move the high point, shorten the reply, change the register or let a supporting part take over. If the scene lasts eight seconds, one exchange with a payoff may be enough.
5. **Perform the phrase.** Use `line` or Aurora `legato` for a single breath. Retrigger for a fresh consonant. Decide gate length separately from release. Vary the time spent approaching, holding and leaving the note. Add repeating groove offsets only where the pocket needs them. Recheck cut sync after any jitter.

### Choose what to borrow from a reference

| Musical need | Study | First experiment |
|---|---|---|
| Relaxed groove | Bodega Cat | Keep the backbeat. Move a picked pickup into the gap before the drums thin out. |
| Aggressive bass | Dub Zap and FLY | Split sub and upper gestures. Try carrying the sub through syllables, then cutting both for punctuation. |
| Quiet tension | Traversing | Keep a subdivision steady while a filter swell spans several attacks. |
| Comic orchestration | Gaiety in the Golden Age | Let the last short bow stroke lead into a held wind reply. |
| Escalation | Apprehensive at Best | Hold the first bass pitch through two accents and start the next swell early. |
| Floating melody | Somnia | Carry a slide across a chord change and leave a shorter reply over the continuing bed. |

[Listening evidence](MUSIC_REFERENCES.md) · [Controlled arrangement comparisons](MUSICAL_FLOW.md) · [FLY three-way listening map](FLY_V2.md#listening-map)

## Try two bass endings

This four-second exercise isolates one decision. The sub supports two short upper gestures. A ends the bass with the second gesture. B holds it until the chord reply. The lead glides through both. Listen for the space just before beat 3. Keep the gap if the scene calls for a catch of breath. Keep the hold if the phrase loses momentum. This example needs no reference or sample bank.

Run once in PowerShell with fresh output names.

```powershell
@'
from cue import Cue

for take, gate in [('A', 2.30), ('B', 3.0)]:
    c = Cue('Handoff ' + take, bpm=120, beats=8, seed=41)
    c.track('Anchor', 'sinebass', db=-13)
    c.track('Call', 'formant', db=-19)
    c.track('Line', 'ribbon', db=-19)
    c.track('Reply', 'stack', db=-25)
    c.markers['Reply'] = 3
    c.note('Anchor', 0, 34, gate, .82, shape=.3, release=.035)
    for at, end in [(0, 1.25), (1.65, 2.30)]:
        c.note('Call', at, 34, end-at, .74, bite=.45, diffuse=.27,
               color=[[0,.3],[.38,1.6],[end-at,.9]], release=.04)
    c.line('Line', 2, 3.4, [(0,65),(.78,67,.34),(2.1,62,.2)], .73,
           expression=[[0,.42],[1.25,1],[3.4,.45]], shape=.23, release=.12)
    for pitch in [43, 50, 58, 62]:
        c.note('Reply', 3, pitch, 2.7, .64, bite=.25, spread=18, release=.16)
    c.note('Anchor', 3, 31, 2.7, .74, shape=.22, release=.08)
    c.print('Handoff-' + take + '-print', raw=True)
'@ | python -
```

Compare the two `premaster.wav` files at the same monitor gain. In this controlled test, changing the gain of each file would also change the apparent level of the unchanged parts. Check that the other three numbered WAVs match. To hear the selected take mastered, for example B, run `python cue.py Handoff-B-print/score.json Handoff-B-final-print --lufs -14 --peak -1.2`.

## Shape the sound

- **Give every layer a job.** Start with one clear source. Add a second only after naming what is missing on the small speaker, at the attack or in the decay. Solo to identify a defect, then decide in context. Check low-frequency reinforcement for cancellation and doubled fundamentals.
- **Express the note locally.** Use velocity for emphasis at entry, expression for the continuing breath, bend for pitch travel and shape or color for the evolving spectrum. Stagger their peaks. A filter opening on a falling note can keep an answer audible without a level jump. See the [player controls](SCORING.md#players).
- **Move across notes deliberately.** Use Cue track motion or Aurora's project clock for a sweep that survives retriggers. Use a note clock for a repeatable pluck. Keep lows centered while adding detuning or width to upper voices. Check mono before widening again.
- **Design effects against picture.** Align the audible attack with the action. Start a reverse swell early enough to land there. Keep impact, body and debris or room tail on separate tracks while editing. Test at least one softer variation. Leave a gap for the next line or joke. Print isolated effects raw and set their level against the actual scene.
- **Give parts a common distance cue.** Start dry. Add a short shared room, then vary sends for foreground and background. If an echo crowds the answer, automate its send before the last note or shorten feedback. Muting a send does not erase the tail already in the return.

## Diagnose by ear

For a picture mix, hold the approved score and dialogue constant while comparing effects. Audition the effects alone, then listen again in context at matched loudness. Check attack, distance and the space left for speech.

| Symptom | Isolate | First change to audition |
|---|---|---|
| Effects feel flat after a music revision | Match full-program loudness. Compare the approach, contact, decay and underlying ambience in the same shot. | Keep the preferred music. Restore one object's pitch movement, resonance or room return, then check the next spoken word in mono. |
| Disconnected handoff | Loop the dry join with bass, then without it. Inspect the last audible sample of each phrase and the next attack. | Restore a missing hold or tail. If a planned silence still feels weak, stop the low and upper parts together. |
| Mechanically repeated phrase | Compare note lengths, accents and bend timing across two returns. | Keep the pulse fixed. Change one pickup, one articulation or the answering voice. |
| Dull drop, harsh quiet passage | Compare the same instrument in both sections before and after the bus. | Adjust the source's bite or attack first. Automate a local filter or level through the change. |
| Whistling or thin bass | Solo sub and upper layers separately, then mono the pair. | Broaden the vowel resonance with diffusion, reduce narrow peaks or detuning, and restore a clean fundamental if needed. |
| Dense, muddy chord | Remove an octave double and bypass room and delay. | Separate registers, shorten overlapping releases, then cut the competing band on the supporting track. |
| Punch disappears on the master | Compare the premaster and master at matched loudness. | Lower the offending peak or drive, shorten an excessive release, or ease the loudness target. |
| Dialogue is unclear | Listen to voice plus one competing part. Check the flagged words against picture. | Move a musical attack, reduce a send or ride the backing level through the words. Check that the voice actually triggers ducking. |
| Loop clicks or feels reset | Play three passes. Inspect edges, bass phase, room tail and last-to-first harmony. | Fix the musical pickup and control endpoints. Use Cue circular rendering and recheck the delivered loop itself. |

**Mix in order.** Set faders and register first. Correct an individual source with EQ before reaching for bus processing. If one note masks speech, ride that note. For a repeated problem try a track curve. Use compression when the envelope needs reshaping and check the next attack. Compare with the processor bypassed at matched level. Leave limiting until the arrangement and mix work.

## Compare takes

When judging the contrast between a loud event and a quiet reaction, use a single matched gain per full take for all its excerpts. Normalising the two moments independently erases the difference being tested. For an isolated tone or arrangement comparison, use the excerpt method below.

For different mixes, use the same excerpt boundaries and include a little lead-in and decay. Measure each trimmed excerpt. For a common audition level, choose the lower of −16 LUFS and the safest attainable loudness across all clips. For each clip that upper bound is measured LUFS + desired peak ceiling in dBTP − measured true peak in dBTP. Apply only the gain difference and remeasure. Avoid loudness matching a single isolated hit or silence. Also compare uninterrupted full takes to catch lost section contrast.

```powershell
python finish.py analyze Handoff-B-final-print/master.wav Handoff-check-print --start 0.5 --duration 2.5
python reference_scan.py Handoff-B-final-print/master.wav --cuts 1.5 3
```

Read the local `analysis.json` for loudness, peaks, quiet regions and possible attacks. The second command prints section measurements including stereo energy and level spread. Pulse and pitch results are hypotheses. Compare similar musical roles across different songs. Reserve time-aligned error measurements for genuinely aligned versions.

### Reference-assisted reconstruction

For a synchronized reconstruction, verify length, downbeats, pickups, part entrances and intentional rests first. The long-form guide must be stereo 44.1 kHz 24/32-bit integer PCM with exactly the score's frame count. Use `--reference guide.wav` for broad balancing. Add `--detail` for separate mid/side EQ and faster low, middle and high trims. Listen to `dry.wav` before calibration. The mixer cannot invent a missing gesture. Keep a separate uncalibrated take to hear how much the automation contributes.

Recall using `--automation path/to/automation.json` alone. Recalibrate after meaningful changes to the performance. The file carries the timing and balance of that particular recording. For original music, write fresh curves around its own phrases. The [FLY comparison script](fly_review.py) assumes a specific duration, beat length and passage map. Adapt those before using it on another recording.

In [FLY V2](FLY_V2.md), correcting a 0.9-beat early release at 144 BPM recovered 375 ms of each affected chord. Elsewhere the sub needed to stop sooner. The first drop needed more upper treble and the quiet return needed less. This is why the first check is local. Measurements learned from the same guide show how well the mix followed it. They cannot establish a perceptual match.

## Finish and recall

1. **Listen three ways.** Stereo for depth and tails, mono for cancellation and a limited-bandwidth check for the hook, consonants and impact. The generated phone file is a 280–5,500 Hz mono approximation. For picture, play the actual encoded edit and check the first frame, transitions and end.
2. **Read the report.** Check warnings, exact duration, loudness, true peak, any limiter retries and mono loss. For a loop inspect the seam and listen through both joins. Cue and native finishing start at −14 LUFS and −1.2 dBTP. Long-form starts at −12 LUFS and −1.2 dBTP. Use the requested delivery spec when supplied. These defaults are starting points.
3. **Keep the edit recoverable.** Save the generator, seed, score, patch definitions, mix settings, automation, dependency versions, render command, reports, float parts and approved master. Include required banks or external audio in the private recall set. Keep reference excerpts separate from original deliverables. Git ignores local print folders and new WAVs by default. The two approved [example masters](examples/README.md) are tracked. Keep test renders in their own folders so they never overwrite a tracked master.
4. **Prove recall when it matters.** Render into a fresh folder. Compare format, frame count and file hashes with unchanged software. Cue stems including returns sum before its bus. Long-form numbered parts sum to `dry.wav`. Neither sum includes final mastering. Report what was heard separately from what was measured.

### Take notes to keep with the project

Copy this block into the session notes. Fill only relevant fields.

```text
Cue / version / previous approved take
Purpose, duration, fps, tempo, seed and delivery target
Locked inputs and reference windows
Transition time | carries through | stops | answers | reason
What I heard and where
One change under test / what stayed fixed
Stereo, mono, phone, loop or picture listening results
Measured loudness, true peak, duration and unresolved warnings
Decision, remaining audible differences and next useful experiment
Generator, score, mix, automation, render command and output paths
```
