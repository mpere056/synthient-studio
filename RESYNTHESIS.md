# Rebuilding a short stem

Use [resynthesis.py](resynthesis.py) on a local excerpt you have permission to use. Supply up to 30 seconds per pass to bound memory use. The decoder converts the input to stereo at 44.1 kHz. Choose new output names for each pass.

~~~sh
python resynthesis.py trace references/part.wav part.npz --mode Music
python resynthesis.py render part.npz take.wav
python resynthesis.py render part.npz variation.wav --seed 27
~~~

The trace step follows moving spectral peaks independently in the mid and side signals. It saves frequencies, amplitudes, oscillator IDs and short-time band energy. The control file carries recognizable musical information. Keep it with your local sessions.

The render step needs only that control file. It starts oscillators at seeded phases, connects their pitch and amplitude from frame to frame, and adds shaped noise to fill the remaining bands. It writes a stereo floating-point WAV. Check the peak before mixing or converting to fixed-point audio.

## Listening checks

- Use Music for pitched parts. Listen for held notes joining naturally across frames.
- Use Drums for short attacks. In this mode the oscillators follow low frequencies while the noise layer carries most of the cymbal and snare energy.
- Use FX for pitched effects with quick changes in texture. It combines long pitch windows with short energy windows.
- Align the source and render at zero, match loudness and switch between them. Check the side channel separately, then fold down to mono. Detuned phase, voice texture and very sharp attacks can differ even when broad-band levels agree.
- For a multitrack study, trace one stem at a time. Sum the rebuilt stems before adding a shared room, leaving room for its decay. [Long-form scoring](SCORING.md) covers separate mix automation and mastering.

Run `python check_resynthesis.py` to verify all three modes using a short stereo tone.
