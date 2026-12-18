# Synthient Studio

**Synthient Studio is a digital audio workstation built for AI agents.** Agents can write scores in JavaScript or Python, design sounds, mix tracks and render WAV files locally. You can open sessions in the browser to listen and edit. Bring your own coding agent or use the editor directly.

Open [index.html](index.html) in Chrome or Edge, or double-click **Start Studio.cmd** on Windows. No server, account or network connection is needed. The app starts with the original 16-second, six-track demo *Lanterns at Dusk*. Press Space to listen. **New** gives you a blank session.

**Start a coding session with the [Synthient Studio workflow](WORKFLOW.md).** Choose a renderer, write a transition, shape the instruments, compare revisions and verify delivery. The [four-second A/B example](WORKFLOW.md#try-two-bass-endings) tests one change with the other tracks held fixed.

- [Scoring reference](SCORING.md) covers 24 Python instruments and articulations, connected phrases, automation, sends and loop mastering.
- [Production reference](PRODUCTION.md) covers native Score and Aurora, custom effects, picture timing, dialogue and mastering. See [The Northern Post](northern.js) and [its mix](northern.mix.json).
- [Musical flow](MUSICAL_FLOW.md) and [FLY V2](FLY_V2.md) document listening tests and why specific edits worked. The browser is optional.

## Listen to Synthient Studio

| WAV | Style | Listen for |
| --- | --- | --- |
| [Stillwater v2](examples/Stillwater%20v2.wav) | Ambient, 80 BPM | Moving chord voices, water-like percussion and overlapping calls |
| [Black Current v2](examples/Black%20Current%20v2.wav) | Dark dubstep, 144 BPM | Layered bass, metallic drums and a chime break |

Both masters were rendered entirely from synthesized parts. The [listening guide](examples/README.md) includes timings and commands you can run on the WAVs. The [transcription guide](TRANSCRIPTION.md) explains how to use the pitch and band meters to turn observations into editable notes.

## Developer setup

The browser uses the included sound bank. For offline scoring or development, use Node.js 22+ and Python 3.12. From the repository root, run

~~~sh
python -m pip install -r requirements.txt
node test.js
node test-production.js
node test-motion.js
python check_cue.py
python check_finish.py
python check_longform.py
python check_resynthesis.py
python check_meters.py
~~~

[Reference listening](MUSIC_REFERENCES.md) covers instrumentation and mix measurements. The [first](FLY.md) and [second](FLY_V2.md) long-form studies explain the calibration tools. [Resynthesis](RESYNTHESIS.md) demonstrates how to rebuild a stem using oscillators and noise. Bring your own audio for these optional reference workflows. The tests use generated fixtures.

## Score a film

1. Choose **New**, then **＋ Video**. Set the frame rate below the muted preview to match your export. Choose **Frame** in Grid. Step with the arrow keys and add named markers at visual beats. Click a marker to seek. Double-click to rename it or clear its name to remove it.
2. Put the cursor at zero with Home. Import a voice or guide stem with **＋ Audio**. Audio goes to a new voice track. For music or effects change the role in the channel inspector. Voices lower all active music channels by up to the master Duck value. FX channels stay independent.
3. Select a channel header. Choose a keyboard instrument above the lower grid. Click the keys to audition. Click a cell to create a note. Drag vertically for pitch, horizontally for time, or drag the right edge to adjust length. Stack notes in the lower grid to write chords. Change Octave to shift the visible three-octave range. The tempo controls grid spacing only. Existing notes stay locked to seconds.
4. Search sounds, preview with ▶ and drag a sound onto a lane, or use ＋ to insert on the current lane at the cursor. **Sound designer** creates custom effects with a sweeping oscillator, noise, filtering and an envelope. Preview a preset, change parameters, then add it to the current project's library or export a WAV. Select an existing Synth sound in the library and open the designer to make a variation.
5. Set gain, pan, room, mute and solo by channel. Select a clip to set start, duration, trim from the beginning of playback, pitch, tone, attack and release. Reverse reads from the end of the source. Pitch 60 preserves a non-key sample's original pitch. Pitch shifts change sample speed. The waveforms show source shape before fades and effects. Clips are one-shots. Extending beyond the source leaves silence. Duplicate for repeated events.
6. **Save project** downloads JSON with imported PCM audio, custom sound parameters, markers and the edit. Keep that file. There is no autosave. Use **Open** to reload. Reattach video separately. The app never embeds your reference video or sends files anywhere. Imported recordings are included even if you remove their clips. Treat the project as private.
7. **Export WAV** renders the session including mute/solo states. **Stem** renders the selected active track, including voice-driven ducking, before master gain and peak trim. Unmute and clear solos for a complete set. **Clip** isolates a single clip with its track processing and master gain. Allow time at the end of the timeline for reverb. WAVs are 44.1 kHz stereo signed 16-bit PCM. The master reduces gain if the sample peak exceeds 0.88. It does not normalize to LUFS or measure intersample peaks. Check loudness on the final encoded video.

### Keys

Space plays or pauses. Stop resets. Home rewinds. Left and right step one frame. Hold Alt to bypass snapping while dragging. Ctrl+D duplicates after the clip. S splits at the ruler cursor. Delete or right-click removes a clip. Ctrl+Z and Ctrl+Y navigate edit history. Ctrl+S downloads the JSON. Shortcuts apply outside form controls. Click the ruler after editing a numeric field.

## Use from a future coding session

From this folder, use Node 22+ with no npm dependencies. The browser and CLI share [engine.js](engine.js). The [demo score](demo.js) shows chords, melody, ambience, punctuation and markers. [example.json](example.json) is its editable session.

```powershell
node test.js
node render.js demo Lanterns.wav
node render.js "path/to/score.local.json" "score.wav" --stems
```

The renderer writes the named file and, with --stems, numbered WAVs alongside it. Choose fresh output names to preserve previous takes. The demo command also regenerates example.json.

For a new score, create a JS file next to engine.js. This minimal example produces a project you can reopen in the DAW.

```js
require('./bank.js');
require('./engine.js');
const p = Synthient.project();
p.title = 'First snowfall';
p.duration = 6;
p.bpm = 96;
p.markers.push({name:'Glint', at:2});
const beat = 60 / p.bpm;
[62, 69, 67, 74].forEach((midi, i) => {
  p.clips.push(Synthient.clip(0, 'celesta', i * beat, 1.1, midi, -5));
});
p.clips.push(Synthient.clip(1, 'ice', 2, .6, 60, -9));
require('node:fs').writeFileSync('first.local.json', JSON.stringify(Synthient.validate(p)));
```

Track indices start at zero. Times are seconds. Key sounds use MIDI pitch numbers. For custom synthesis set p.assets[name] to an object with group 'Synth' and patch containing start and end frequencies in Hz, seconds, noise percent, cutoff Hz, attack seconds, decay, flutter Hz and seed. Use the designer to generate and save an example. The deterministic seed allows repeatable edits. Video-linked markers are in project seconds.

## Sound bank and limits

The bundled bank contains 42 sounds and 114 samples. [The builder](build_bank.py) uses local instrument models, oscillators and filtered noise. Run `python build_bank.py` to regenerate it. Older sessions can recall the same sound IDs but may sound different. Keep the bank with your projects for exact recall.

Designed for desktop browsers and up to five minutes per project. Playback renders the mix in memory and edits stop playback to rebuild it. Large imports or long projects may take a few seconds and significant RAM. Use audio files below 100 MB each. Frame stepping uses the chosen nominal frame rate. Video decoding and preview sync are browser-dependent. The app exports audio separately for the video editor. It does not record live inputs, host external plug-ins or mux video.
