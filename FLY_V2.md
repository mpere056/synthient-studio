# FLY MAINSTEM · second performance

[Previous study](FLY.md). The measurements below describe an earlier listening session. Its source audio, scores and comparison reel are excluded.

The clearest break in flow was an early note ending. Listen at **49.56 seconds** in the comparison. The original holds the second chord through most of the phrase, then takes a short breath. The first reconstruction drops it early, so the next chord sounds like a restart. The revision restores the hold and keeps the short rest. At **38.42 seconds**, the opposite problem occurs. In the first reconstruction the bass carries on underneath the stops, separating it from the upper part.

## Listening map

Times are seconds into the reel. Each extract was measured after its edge fades and individually brought to −16 LUFS. The short pauses separate versions. The excerpts exaggerate the relative loudness of quiet passages. Use the full render to assess contrast across sections.

| What to follow | Original | Previous | Revision |
|---|---:|---:|---:|
| High answer and its tail | 0.00 | 3.71 | 7.43 |
| First growl into the chord | 11.14 | 16.52 | 21.90 |
| Accelerating roll | 27.28 | 30.99 | 34.71 |
| Bass stops and vowel movement | 38.42 | 42.13 | 45.85 |
| E♭ sustain and cut | 49.56 | 52.44 | 55.32 |
| Loud chord into quiet pulse | 58.20 | 61.08 | 63.96 |
| Falling final chord | 66.84 | 70.55 | 74.27 |

## What changed in the performance

- **Lead.** The previous figure restarted phase, vibrato and its amplitude envelope every four beats. Four longer phrases now span the 42 original bar-sized events, gliding at the joins. The quarter-note pulse remains separate. At the end the falling chord begins a beat earlier and continues to pulse as it descends.
- **Answer at 0:27.83.** The high G reply previously ran out of tail. In the 75 ms window starting at beat 66.8 its level was 25.6 dB below the original after accounting for programme loudness. A slower bloom, a longer pitched release and a shared filtered room leave it within 0.1 dB. Its stereo image is still narrower.
- **Roll at 1:03.33.** The old low swoop dominated the rhythm. The replacement has four sixteenths and eight thirty-seconds, a rising drum resonance, and a short kick-like fall beneath each group. A later three-hit answer gets much more snare noise. These are synthesized approximations.
- **Interruptions at 1:24.17.** The sub and upper voice now stop together twice. At beat 202.35 the old low line was still filling the gap, making that slice 8.9 dB too loud even as the treble disappeared. The revision is 1.3 dB below the original there. A quiet pitched double continues through the subsequent moving filter sound.
- **Holds around 1:35, 1:49, 3:25 and 3:39.** The E♭ chord and bass beginning at beats 227.5, 259.5, 491.5 and 523.5 previously lasted 1.1 beats. They now last two. The remaining half-beat rest is deliberate. The first corrected interval near beat 228.67 measures −8.7 dB on a common RMS scale, against −8.5 in the original and −58.8 in the first reconstruction.
- **Return at 1:50.** The original gets dark very quickly. In the short window from beat 264.02, energy above 3.5 kHz was 18.7 dB too high in the previous mix. The new high band closes independently of the body. The low thump is still lighter than in the source.

## Why the brightness changed

The previous mix had one control above 7.5 kHz, with a 93 ms analysis window and a 23 ms hop. It averaged across some stops. Driving the whole mix through a saturator also made the upper layers depend on the sub. The first drop was dull while the quiet return was excessively bright. A fixed shelf would move both in the same direction.

[The new mixer](detail_mix.py) uses 25 log-spaced EQ controls per mid and side channel, with limits on their divergence. A seeded, high-passed room gives different parts a common short decay. Three complementary bands split at 370 and 2,100 Hz have separate level curves every 256 samples (5.8 ms). The low band is smoothed more slowly. There is no full-band saturation before the oversampled master limiter in this mode. The original eight-band path is still available.

[The voices](electronic.py) now accept expression curves. Stack bite adds upper partials and air under the note envelope. Formant bite and diffusion control the balance between pitched resonance, detuned oscillators and noise. Roll shell blends the drum skin and snare noise. The new performance uses these controls on individual notes.

## Checks and limits

| Measure | Original | Previous | Revision |
|---|---:|---:|---:|
| Integrated loudness, LUFS | −7.5 | −12.0 | −12.1 |
| True peak, dBTP | +2.6 | −1.4 | −1.4 |
| Mean absolute 20 ms level error, dB | — | 2.38 | 0.63 |
| Time over 12 dB too quiet, seconds | — | 3.32 | 0.10 |
| 2–6 kHz share, dB relative to total | −10.71 | −11.62 | −10.72 |
| 12–18 kHz share, dB relative to total | −17.56 | −21.55 | −17.45 |
| First drop 12–18 kHz share | −18.74 | −22.86 | −18.75 |
| Quiet return 12–18 kHz share | −60.02 | −34.73 | −58.45 |


The level comparison offsets each version by its integrated LUFS difference, then compares stereo RMS in aligned 20 ms blocks with original level above −45 dBFS (225.38 s). The time count sums all qualifying blocks. It includes quiet tails and measures neither literal silence nor how often listeners perceive a disconnect. Band shares use a stereo power spectrum with 4,096-sample Welch windows. These are in-sample checks because the reference guided the mix automation. The numbers cannot establish perceptual identity or generalization to another song.

The revised growl still has a different metallic edge, the roll is more centered (correlation 0.98 versus 0.84), and the brief shout-like response is synthesized. Low-frequency peak agreement within one semitone is 225/256 and 223/256 half beats in the two drops, essentially unchanged overall. Future work should prioritize the attack shapes and stereo sound of those individual instruments. A useful test on an original score is to mute each layer through a transition and identify which voice carries the phrase, which hands it over, and which should stop with it.


## Recall with your own material

Use a Cue score and a stereo guide of the same duration. Render a first pass, then use the saved automation to reproduce the balance without re-reading the guide. Run the following from the repository root with fresh output folders.

~~~sh
python longform.py score.local.json take-print --reference references/guide.wav --detail
python longform.py score.local.json recall-print --automation take-print/automation.json
~~~

The comparison scripts in this study assume its original bar grid and excerpt positions. Adapt those constants for another piece. Run `python check_longform.py` for a small synthetic test without a guide file.
