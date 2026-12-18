# FLY MAINSTEM · listening notes and reconstruction

**[Second performance and three-way listening notes](FLY_V2.md)** cover the revised score, articulation, mid/side EQ and transient automation. The notes below document the first performance.

This listening study used a 238.333-second instrumental, separate parts and a legacy analysis sidecar. The reference media, transcription and comparison renders are private. The notes describe how to apply the same timing and mixing techniques to your own projects.

[Ableton's file guide](https://www.ableton.com/en/manual/managing-files-and-sets/) describes the role of analysis files. The [reader](asd_grid.py) handles the specific legacy binary layout observed here. It checks the original byte count and 11,183 monotonically increasing sample positions ending at the WAV's last boundary. A second array contains 499 likely onsets. Its interpretation is inferred from field names, vector lengths and agreement with audible events. These points are not 499 individual notes.

An apparent tempo estimate in the file reads 143.555 BPM. Searching around that value for the closest eighth-note grid gives 143.999 BPM. Median absolute distance from this grid is about 3.7 ms. The first drop has a candidate at beat 136.002. At exactly 144 BPM, 143 bars of 4/4 match the WAV duration down to the sample. That combination is why the score uses 144. One beat takes 18,375 samples. Eighth notes land on alternating whole and half samples, so the renderer rounds absolute positions to avoid drift.

## Arrangement

Bar counts start at one. Cue's beat offsets start at zero.

| Bars | Start | What carries the phrase |
|---|---:|---|
| 1–8 | 0:00.000 | A quiet rounded figure alternates the upper D5 with B♭4, opens to E♭5 and F5, and periodically leaps up to B♭5. The pitch slides into the target late enough to hear the motion. |
| 9–16 | 0:13.333 | A wide, bright layer pulses behind the continuing lead. Its energy drops at the back of each quarter. |
| 17–24 | 0:26.667 | The melodic foreground gives way to broad, short chord blocks. An exposed high G answers the stops. |
| 25–32 | 0:40.000 | The original alternating figure plays over the chord rhythm. The last phrase dwells on G minor. |
| 33–34 | 0:53.333 | An exposed descending pitch gesture, then nearly a whole bar of silence before the change of scale. |
| 35–50 | 0:56.667 | Low G, rough moving upper bass, then pitched chord answers. In successive four-bar units the opening call changes but the reply is recognizable. |
| 51–66 | 1:23.333 | The rhythm of the calls changes. Short high interruptions and a rising low line lead into a different succession of chord gates. |
| 67–82 | 1:50.000 | The sparse pulse returns with a darker attack and opens gradually. The sliding figure comes back over it. |
| 83–100 | 2:16.667 | Restatement of the build and the fall. The drop is withheld for another bar. |
| 101–116 | 2:46.667 | First drop shape returns, 264 beats after its first entrance. |
| 117–132 | 3:13.333 | Second drop shape returns. A short cut separates two late chord hits. |
| 133–143 | 3:40.000 | The pulsing high layer is exposed again. The pitch slows and falls around 3:51.667, leaving a tail and silence to 3:58.333. |

### What makes the transitions feel connected

The strongest lesson is in the **different note lengths at the same tempo**. At the start of the first build, the chord part runs from beat 64 to roughly 66, leaves a beat, returns from 67 to 70 and leaves two beats. The high reply occupies the spaces. The later return brings back the opening figure over an already familiar rhythm. The listener can follow one idea through three changes of texture.

In the drop the upper sound can change completely while the low pitch remains legible. The chord guide enters at beat 138, two beats after the first bass call, and cuts out near 142. The next group enters near 144 and cuts out near 149. The cadence of the response matters more here than adding timing jitter. The score keeps a stable grid, separates the low oscillator from the changing upper voice and writes the gaps explicitly.

The tonal center sounds like G minor. The chord vocabulary includes G minor, B♭, C minor, E♭, F, D minor and an A diminished color. Around the first drop the clearest low changes include G1 near 49 Hz, F1 near 43.65 Hz, B♭1 near 58.27 Hz, D2 near 73.42 Hz and E♭1 near 38.89 Hz. These are working voicings inferred by ear and from spectral peaks. The actual patch settings, octave doublings, noise sources and mix chains are unknown.

## How the rebuild works

The study used 1,242 events in a Cue score. All nine stereo float tracks started at frame zero.

1. The sliding figure connects successive pitches under a common envelope.
2. The upper reflections layer uses seven detuned oscillators per note and a recurring quarter-note level curve.
3. The chord stack uses several notes per voicing with short releases.
4. The gated answer places the high reply and its echoes in the gaps.
5. The low line carries clean pitch and selected glides through the heavier sections.
6. The bass syllables combine moving harmonic resonances, saturated oscillators, filtered noise and short, different delays on the left and right.
7. The turning lead handles exposed bends and the descent before the stop.
8. The fills use pitched transients and decaying noise.
9. The release part slows the final chord and closes the arrangement.

The [new voices](electronic.py) are also available to other Cue scores. The [long-form print path](longform.py) renders one track at a time. It supports dry notes, grooves, clip controls, track level and pan curves, plus a separate mix pass. It rejects loops, Cue inserts, ducking and sends on this path. Use cue.py for those features. This project is a code-editable Synthient Studio project. The browser can import individual audio bounces but cannot edit the new Python instruments directly.

The first mix pass measured the original and the synthesized bus in eight broad frequency bands with overlapping windows. The saved automation contains **gain moves in dB** at 1,024-sample intervals. No original PCM, spectral phases, isolated samples or vocals are in the synthesis score or mixer file. This is reference-assisted mixing. The saved gain curves carry some of the reference's timing and balance. For an unrelated score, start with fresh curves. The dry stems sum to dry.wav before the EQ, saturation and measured mastering stages.

A second render used just the score and saved gain automation. It reproduced the calibrated reconstruction byte for byte. This test measures recall of the new project, not identity with the supplied recording. The synth performance is an approximation. The most exposed differences are the bass consonants, the short fills, the lead's attack and the diffuse texture around the quieter chords.

## Validation and listening

The rebuilt master has the original 10,510,500 frames, 44.1 kHz and 24-bit stereo format. The source measures −7.5 LUFS integrated and +2.6 dBTP. I chose −12.0 LUFS and measured −1.4 dBTP for the rebuild to preserve headroom. The loudest material is more controlled than the original. The comparison reel uses the source first and the rebuild second within each pair, with matching listening targets. The quieter return deliberately stays quieter.

| Passage | Source in reel | Rebuild in reel |
|---|---:|---:|
| Opening figure | 0.00 s | 5.50 s |
| Gated chord entrance | 11.00 s | 16.50 s |
| First bass call | 22.00 s | 29.17 s |
| Second drop pattern | 36.33 s | 43.50 s |
| Quiet return | 50.67 s | 57.83 s |
| Pitch fall at end | 65.00 s | 70.50 s |

[The check](fly_check.py) compares dominant spectral peaks in half-beat windows. From beat 16 up to beat 64, the strongest 340–1080 Hz component is within one semitone in 96 of 96 windows. Over each 32-bar drop, the strongest 30–100 Hz peak is within one semitone in 224 of 256 windows. Some windows contain fills, overtones or little low-frequency energy. This is a limited pitch check. It does not measure the accuracy of all notes, rhythm, timbre or musical quality. Adjust the formant curves, transient colors and bend shapes from the alternating excerpts before trying more bus processing.


## Recall with your own material

Use a Cue score and a stereo guide of the same duration. Render a first pass, then use the saved automation to reproduce the balance without re-reading the guide. Run the following from the repository root with fresh output folders.

~~~sh
python longform.py score.local.json take-print --reference references/guide.wav --detail
python longform.py score.local.json recall-print --automation take-print/automation.json
~~~

The comparison scripts in this study assume its original bar grid and excerpt positions. Adapt those constants for another piece. Run `python check_longform.py` for a small synthetic test without a guide file.
