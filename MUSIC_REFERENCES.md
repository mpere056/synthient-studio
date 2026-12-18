# Music references and Synthient Studio

**Development update.** This is the pre-upgrade listening study. The [current scoring guide](SCORING.md) documents the resulting instruments, connected phrases, project-time controls, effect returns and loop prints. [Six new original studies](studies.py) demonstrate them. The standalone bank preserves the sound IDs. Its synthesized timbres differ from the ones in the original listening study. The orchestral models are still stylized.

## What I would build next

Keep the current mixer and mastering tools. The biggest improvements will come from **how notes connect, how a sound changes over a phrase and how acoustic players are represented**. The six recordings need different balances of these things. A brighter, louder default master would move several of them in the wrong direction.

There are two ways to produce a cue here. The [session renderer](engine.js) plays [Score](score.js) events, [Aurora](aurora.js) patches and a generated sample bank. [Blue Hour](blue_hour.py) uses its own Python instruments, arrangement, ducking and reverb, then calls [the shared mastering code](finish.py). Its sound demonstrates what we can write offline. Its parts are still tied to that score. For future coding sessions, a shared Python instrument library and float stem output would be a practical first step.

| Reference | What we can reasonably attempt now | Main obstacle to comparable production |
|---|---|---|
| Dyalla, *Bodega Cat (Loop)* | Closest fit using the Blue Hour rhythm section and new chord voicings | Repeatable groove offsets, varied pick attacks and a clean loop return |
| Biz Baz Studio, *Apprehensive at Best* | A convincing suspense sketch with bells, low pulses, piano, pads and carefully placed rests | Control of overlapping decay, sustained parts and phrase-wide crescendos |
| Godmode, *Traversing* | A resonant pulse and dark stereo echoes | Modulation that keeps moving across dozens of note starts |
| Reed Mathis, *Somnia Variation 9 Relax Sleep (Loop)* | A warm pad and a scripted sliding lead | Curved legato from one note to the next, independent ambience and continuous tails |
| Gunnar Olsen, *Dub Zap* | A synchronized wobble, a rise and a drop | Several distinct bass articulations with an independent low fundamental |
| Aaron Kenny, *Gaiety in the Golden Age* | A stylized comic arrangement with plucks, bells and a reed | Largest gap. Expressive strings, winds, brass, section balance and a believable shared room |

These are feasibility judgments after listening, measurement and short instrument tests. None of the rows certifies a finished production at the standard of the original. All sounds for new music should be made here. The references are listening and measurement sources only.

## What to take from each recording

### Dub Zap · Gunnar Olsen

**The bass changes character while the beat stays legible.** The first 5.2 seconds move from a descending rasp into an ascending, widening sound. The drop near 5.22 s strikes with a very centered bottom. Short, clipped sounds alternate with a longer vowel-like answer, then there is a quick syncopated pickup. Listen again around 18.94 s, when the pattern opens up and the percussion gets more room. The excerpt ends during the groove.

- A 3.429 s repeat, a 1.714 s subdivision and a 0.429 s pulse fit two bars around 140 BPM with a 70 BPM half-time feel. Use the fast grid for edits and the slow pulse for the backbeat.
- From the opening to 5.22–18.94 s, 20–120 Hz power rises by **15.7 dB**. In that central section the side signal below 120 Hz is 25.8 dB below the mid. This is a useful recipe for scale. Narrow the low end as the upper voice becomes animated.
- **Writing move:** Make a two-bar conversation between a short rasp, a held vowel and a clipped answer. Keep a separate mono sub on the intended pitches. Leave a pocket for each snare. Change the last answer before changing chords.
- **Tool decision:** Aurora has driven filtering and tempo-synced LFOs. Try two differently filtered voices first. A reusable growl needs independently moving resonant bands, a clean sub path and oversampled distortion on the upper part. The mastering limiter cannot remove aliasing already printed by a synth. Compare two variants with the sub muted, then restore it and check mono.

### Bodega Cat (Loop) · Dyalla

**The arrangement makes the downbeat at the loop join.** The first four bars carry the deep kick, crisp backbeat, light subdivision and soft chord stabs. Around 10.32 s the bottom drops out. A plucked, guitar-like part and finger-click sound take over. Around 15.48 s the upper voicing changes again. The missing weight makes the first hit of the next pass satisfying.

- A 2.581 s bar gives about **93 BPM**. Two-bar detail repeats at 5.161 s. Inspection of the 1.7–6 kHz peaks in the first four bars places the backbeat close to beats two and four. Extra accents sit near 1.83 and, on alternate bars, 2.34 beats from bar start. These are mixed peaks, not isolated drum timings.
- From the first four bars to the first two exposed bars, 20–120 Hz falls **11.8 dB** while 500–2500 Hz rises **4.1 dB**. A prominent 391 Hz component continues across the handoff. A volume fade alone misses the change.
- **Writing move:** Keep a common upper chord tone, remove kick and bass together, and let a shorter, more exposed instrument answer the same rhythmic idea. Preserve the backbeat through the change. Use fixed offsets by instrument and repeat them each bar. Reserve small random variation for touch.
- **Tool decision:** Score already accepts fractional beats, spread, swing and jitter. Save per-instrument offsets and accent patterns alongside the phrase. Extract the Blue Hour kit, electric piano and bass. Add multiple pick attacks with harder strokes changing tone as well as level. Check three consecutive passes, with particular attention to the first kick after the quieter section.

### Traversing · Godmode

**A steady pulse gives the listener a way to hear very slow change.** In the opening, a rounded pluck blooms and recedes over a quieter ticking pattern. From roughly 33–35 s a longer, hollow answering voice becomes obvious. The two layers have different rates of movement. Around 90 s the rhythm recedes into the remaining resonance.

- Attacks recur near 0.51 s and 0.13 s. Longer recurrences near 6.13, 12.26 and 24.52 s fit a grid near **117.5 BPM**. Use those longer spans to shape the sound. A local estimate of 118 BPM is close enough for a sketch, but would drift over the full recording.
- The opening and 6–12 s windows differ by **8.7 dB** in the 500–2500 Hz band. The 24.52–34.74 and 49.04–73.56 s windows are within 0.1 dB of one another in overall RMS despite the different foreground. Across the track, power above 2.5 kHz is exceptionally low. Do not automatically add hats or a bright high shelf.
- **Writing move:** Make one repetitive, dry pulse. Give each note a short attack filter, then put a second slower resonant filter over the entire stream. Let the answer arrive during the trough of the first layer. Keep the delay darker than the dry attack.
- **Tool decision:** Use a continuous processor on the printed pulse stem or a project-time modulation source. A per-note LFO restarts too early. A repeating gain curve can change the level, but cannot move the resonant peak. Listen to the dry stem at the beginning, middle and end of a sweep before adding echoes.

### Gaiety in the Golden Age · Aaron Kenny

**The comic timing comes from passing a phrase between players.** The opening flourish yields to low, short, bouncing notes by roughly 3 s. High bells and quick reed-like answers enter the spaces. Around 29 s the texture opens into a sustained singing line. The short figures return around 48 s. Listen for the accented interruption around 64–67 s, the more exposed upper wind voice that follows, the thinning around 86–92 s and the brass-led finish. The pause and final low punctuation matter.

- A roughly 0.20 s subdivision and 0.40 s pulse fit **150 BPM**. The short and singing sections at 16–28.8 and 28.8–48 s measure almost exactly the same overall RMS (−18.63 and −18.66 dBFS). The latter has 6.1 dB more power above 2.5 kHz. Duration, register and orchestration create the lift.
- **Writing move:** Give the bass a short step, a second section an offbeat response and a high voice one isolated comment. Then give the melody to sustained strings and simplify the accompaniment. Stagger breaths and bow changes. Make the next hit feel large by clearing the beat just before it.
- **Tool decision:** The [source instruments](players.py) include a stereo string model and touch controls. [Bank generation](build_bank.py) folds stereo to mono and freezes one touch per sampled pitch. Restore stereo and variable note duration first. Then build short bow, sustained and connected transitions, alternate attacks, dynamics that change the spectrum, separate wind and brass models and a common space with player positions.
- **Acceptance test:** Play the same original line with short bows, then connected bows, then hand it to a wind instrument. Listen dry for repeated attacks, breathing and note joins. Add the room last. A lively cartoon sketch is feasible now. A convincing full ensemble remains the biggest research project.

### Apprehensive at Best · Biz Baz Studio

**The music gets more urgent by filling the spaces between the same landmarks.** A low strike and a high, fragile figure establish the pattern from about 0.47 s. Listen at 12.14 s for the thickening bed, 23.8 s for the more piano-like middle register, 47.14 s for the stronger low rhythm and 70.47 s for the high figure over the fullest texture. A long dark decay follows the final emphasis near 91 s.

- The strongest waveform repeat is **5.833 s**, with accents about 2.917 s apart. Early hits land near 0.47, 3.39, 6.31, 9.22 and 12.14 s. Subdivisions around 0.208, 0.417 and 0.625 s support counting seven quarter-note pulses at 144 BPM per accent cycle. This is a practical scoring grid. Exact written meter is uncertain. The 95.5 BPM first choice from the existing detector would hide this grouping.
- The 200 ms level spread declines through the five main windows from **13.6 to 11.1 to 6.8 to 4.2 to 1.8 dB**. Overall RMS rises about 4.2 dB from the opening window to the fullest one. The quiet moments fill in much more than the loud ones grow.
- **Writing move:** Place the accent cycle first. Keep the opening figure recognizable while shifting its register or instrument. Let the sustained bed extend farther across each rest, then add a counterpulse. Leave a real release at the end. For an 18 s cue, three 5.833 s phrases would leave just half a second of decay. Shorten the third phrase or drop its answer.
- **Tool decision:** Score can place seven beats today. Use absolute offsets or a seven-beat phrase helper. Aurora's bar-synced sources assume four beats. Support explicit cycle lengths and automate the individual layers, with a separate long reverb return. Compare the level spread before and after mastering to catch a flattened build.

### Somnia Variation 9 Relax Sleep (Loop) · Reed Mathis

**The slide has a beginning, a journey and a landing.** A rounded voice sits on a pitch before it starts moving. Its upper answer and the softer, diffuse tones continue underneath. Returning to the lower register feels unhurried because the next sound is already present. A little grain is audible in the background. Its source is uncertain.

- The opening gesture returns after **12.152 s**, consistent with four bars near **79 BPM** if counted in four. Individual attacks fluctuate. In short windows around the first gesture, the strongest 150–500 Hz peak sits near 233 Hz, passes through approximately 247, 258 and 270 Hz and settles near 275 Hz. The movement repeats around 12.5 s. These peaks are from the full mix and suggest a delayed glide of about three semitones.
- Below 120 Hz the side signal is 28.2 dB below the mid. Above 120 Hz the gap is only 2.1 dB. The diffuse part lives mainly above the low anchor. The top band is very subdued. The loop join carries a quiet bed into a soft attack, unlike the kick-led return in Bodega Cat.
- **Writing move:** Hold a rounded tone, bend after the attack, settle, then add slight drift. Keep one anchoring voice stable. Offset the upper answer from the lower glide and let a very quiet texture continue across the join. Audition the join without the lead as well as with it.
- **Tool decision:** A drawn Aurora pitch curve works for one gesture. Add a connected note mode with independently timed pitch bends, optional envelope retrigger and a slow drift shared across notes. For loops, render several passes with continuing reverb and delay, extract a settled cycle at exact sample boundaries and audition it repeated. A long or changing tail may require a separate crossfade on the return. Check the decoded delivery too. The file length alone does not establish an exact musical loop.

## Measured comparison

These are the supplied files in full, including the 24.67 s **WAV excerpt** of Dub Zap, the two supplied loops and the finished 18 s Blue Hour WAV. Timing and instrument descriptions above combine listening with measurements. None of the measurements isolates a player or identifies a particular plug-in.

| Recording | Seconds | Integrated LUFS | True peak dBTP | L/R correlation | Mono change dB | Side vs mid below / above 120 Hz, dB |
|---|---:|---:|---:|---:|---:|---:|
| Dub Zap | 24.67 | −6.2 | +1.3 | .896 | −0.23 | −25.9 / −8.8 |
| Bodega Cat | 20.66 | −14.7 | −3.2 | .708 | −0.69 | −18.3 / −4.9 |
| Traversing | 98.08 | −13.7 | −0.2 | .498 | −1.26 | −6.2 / −4.2 |
| Gaiety | 118.40 | −16.4 | −1.5 | .189 | −2.27 | −0.9 / −2.1 |
| Apprehensive | 102.81 | −9.1 | +2.1 | .442 | −1.42 | −6.8 / −2.1 |
| Somnia | 24.34 | −15.6 | −2.0 | .271 | −2.00 | −28.2 / −2.1 |
| Blue Hour | 18.00 | −13.0 | −1.4 | .889 | −0.25 | −34.6 / −8.4 |

**How to use this table.** Match listening loudness before judging punch. The references span 10.2 LU and two decoded true peaks exceed 0 dBTP. Keep delivery headroom and check the encoded video. Blue Hour is quite centered compared with five examples. Widen selected supporting voices or the room when the story calls for depth. Do not raise the stereo width of every instrument to hit a correlation number. Check what disappears in mono and on the bandwidth-limited phone preview.

## What the native tests showed

[Run the six short checks](reference-probes.js) using a fresh directory. These are original diagnostic gestures, not attempted covers. They test the stock renderer without Blue Hour's Python layers or mastering.

| Listen from | What I heard or measured | Consequence |
|---|---|---|
| 0 s | The bass switches convincingly between two wobble rates but retains one rounded filter character. | Rate control works. Test separate vowel bands next. |
| 3 s | The first 200 ms of two equal dry strums are sample-identical. Room reflections can mask this. | Vary pick and excitation at the source. |
| 5.5 s | The first and seventh 250 ms pulse windows match exactly despite a four-second LFO. | Preserve modulation phase across the notes. |
| 8.6 s | The pluck and reed are distinct. The dry C4 string sample at 9.5 s has one source channel and its five-second gate is silent throughout the last second. | Restore the stereo source, duration control and bow transitions. |
| 14.6 s | Seven beats take 2.917 s at 144 BPM. Aurora's one-bar oscillator runs in 1.667 s. | The note placement works. Give modulation a cycle length in beats. |
| 18 s | One held gate can bend smoothly. The next pair of pitches has two attacks. | Use phrase-level pitch curves and explicit legato. |

## Order of work for future sessions

1. **Reuse the good sounds.** Extract Blue Hour's kit, bass, keys, plucks and stereo room into functions with explicit sample rate, seed and duration. Print named float stems and bring them through the existing finishing path. Re-render Blue Hour with the same seed and check for an unintended difference before moving on.
2. **Make time continuous.** Add project-time curves for pitch, cutoff, resonance, drive, width and send level. Support beats or seconds, non-four-beat cycles and the choice of a new attack or a connected note. Test a four-second sweep over short notes, a seven-beat return and a held bend. This benefits five styles immediately.
3. **Build groove and tail handling.** Store repeatable per-part offsets and touch, a few deterministic alternate attacks, and a loop render with pre-roll and separately controllable returns. Test both a hard drum return and a soft exposed join by listening to three passes.
4. **Extend specific instrument families.** For electronic work, isolate the sub and build animated resonant bands. For comic scoring, start the longer acoustic work with dry short and connected string lines, then add winds, brass and a shared room. Have the same phrase survive a handoff between families before producing a full arrangement.
5. **Judge each result in context.** For a short, pick one foreground event, an answering layer and one structural turn. Compare an original cue at matched loudness in stereo, mono, phone bandwidth and eventually under dialogue. Leave a place for the punchline. A musical cue can succeed with different notes, instrumentation and measured values.

## Reproduce the analysis

From this folder, with the normal Studio Python and Node dependencies, use a fresh test output directory.

```powershell
python blue_hour.py Blue-Hour-print
python reference_scan.py "Blue-Hour-print/Blue-Hour.wav" --cuts 8.276 14.483
node reference-probes.js new-probes-print
```

[Reference measurements](reference-measurements.json) contain the seven complete results with filenames only. [The scanner](reference_scan.py) accepts one 1–300 s file. Pass the internal section starts in seconds after --cuts. The boundaries are listening choices, not automatic transcriptions. The input is decoded to stereo at 44.1 kHz. Integrated loudness and true peak use the existing FFmpeg EBU meter. Band power uses the mean of the two channels' power spectra. Frequencies are mixed-signal peaks, which may be harmonics. The meter and power values can vary slightly with decoder version.

- `band_dbfs` gives integrated stereo power in 20–120, 120–500, 500–2500 and 2500–20000 Hz. `dominant_hz` takes the strongest bins in 30–150 and 151–1199 Hz.
- `side_mid_db` compares (L−R)/2 with (L+R)/2 for 20–120 and 120–20000 Hz. More negative means more centered. `mono_loss_db` measures full-band mid power relative to mean stereo power.
- `level_spread_db` is the 90th minus 10th percentile of non-overlapping 200 ms stereo RMS levels in dB. Long silent tails inflate this measure. Compare musical windows separately. It is distinct from EBU loudness range.
- `waveform_s` and `attack_s` list pairs of lag in seconds and normalized autocorrelation. The former compares downsampled mono audio. The latter compares positive log-spectrum changes in three registers at roughly 5 ms resolution. Both penalize short overlaps. A periodic waveform, a repeated note, a delay and a bar can all produce peaks. Check multiple lags against the music before choosing a grid.
