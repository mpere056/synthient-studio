# Transcribing sounds into Aurora

Try the [listening examples](examples/README.md) with [pitch_meter.py](pitch_meter.py) and [band_meter.py](band_meter.py). Both tools run locally after the [developer setup](README.md#developer-setup).

Use the local pitch meter to identify candidate pitches, then build the part with the Score API or editor. No recording or measurement data needs to be loaded when the session plays.

~~~powershell
python pitch_meter.py reference.wav --start 2 --duration 6 --window .45 --step .25 --band 25 1500
python pitch_meter.py reference.wav --start 4 --duration 1 --window .035 --step .02 --band 1800 7500 --compact
~~~

Each row begins with the window midpoint in seconds. Each peak is labeled with the nearest equal-tempered note (A4 = 440 Hz), cents from that note, then frequency in Hz and approximate sinusoidal level in dBFS. Compact mode hides the note label. The level uses both channels and compensates for the Hann window. It is a peak estimate for a steady sine, not the loudness of the mix. Short windows blur close pitches. Overtones can be stronger than the fundamental. Check several adjacent windows, octaves and the audible line before assigning a note.

## Building an editable performance

1. Set the score length from the decoded audio. Preserve rests, pickups and the cut at the end. Mark the times of important attacks before quantizing anything.
2. For a chord that seems to change color without a new attack, hold the common notes. Give the individual notes independent gain curves. Try slow fine-pitch modulation and stagger the entry of a second, detuned layer. Check unison in mono.
3. For a gliding tone, draw a few pitch landmarks. A target frequency f relative to a note at f0 needs a pitch value of 12 × log2(f/f0) semitones. Use seconds from the clip onset in Aurora expression lanes. Set the last release short if the source ends on a held sound.
4. Split a call or scrape into components. Try a bent sine for the pitched part and an oscillator-free Aurora patch with noise and a moving band-pass for the breath. Use separate gain and cutoff curves. For a cutoff at f relative to the patch cutoff f0, enter log2(f/f0) octaves.
5. For short impacts, layer a pitch drop, a narrow resonant knock and a high noise click. Offset the attacks by a few milliseconds. If it sounds too much like a wood block, shorten the pitched decay before changing the EQ.
6. Keep the project portable. Check that every clip references a project Aurora patch and the finishing mix has no external audio. Reopen the JSON in Studio and audition the native mix as well as the mastered WAV. The offline finishing inserts are separate from the browser preview.

See [production](PRODUCTION.md) for native rendering and [workflow](WORKFLOW.md) for listening checks.

## Comparing a performance with its reference

Use `band_meter.py` to check whether a particular note, register or attack is too strong or weak. Listen at similar loudness and align both timelines first. These commands read audio and print measurements. They generate no audio or score data.

~~~powershell
python band_meter.py reference.wav --compare master.wav --midi 53 60 62 67 69 71 72 74 79 86 --window .4 --step .2
python band_meter.py reference.wav --compare master.wav --metric width --edges 20 185 340 570 830 1250 1700 4000 18000
python band_meter.py reference.wav --start 2 --duration .15 --edges 600 2100 4200 9000 20000 --step .005 --window .008
~~~

- Time is the window center in seconds. MIDI columns span half a semitone either side of the named key. Frequency columns are labeled with the lower edge of each interval in Hz.
- The default reading is stereo mean power expressed as dBFS using a Hann window. A full-scale sine reads about -3 dBFS in a band wide enough to contain its energy. Width measures side relative to mid in dB. Balance measures right relative to left in dB. Both ratios read zero in near silence. With `--compare`, each value is the second file minus the first. Only complete windows common to both files are included. The default analysis covers the first 30 seconds. Use `--start` and `--duration` to select another passage. A positive RMS difference means that the render has more energy in that band.
- Semitone power can include harmonics, noise or a different pitch crossing the band. Check `pitch_meter.py` on either side of a suspect note before adding it to a chord. Low pitches need longer windows. Shorten the window substantially for transients, and use broad frequency bands there.
- For a washed-out chord, listen for changes in which pitch leads. Try independent gain curves for the direct voices, a quieter detuned layer, and separate bent notes for moving accents. Extra held harmonies can obscure the movement.
- For taps and rattles, inspect the next 20 to 100 milliseconds after the loudest peak. Try a separate, delayed noise voice with its own envelope if the upper frequencies come back after the first impact. For animal-like calls, check whether two pitches overlap before programming a single glide.
- Compare short passages, the full mix and a mono fold-down. A closer band reading can coexist with an unnatural sound. In particular, a steady hiss and a group of short calls can have similar average energy.
