# Listening examples

Both pieces were synthesized in Synthient Studio. Each master was rebuilt in a fresh folder from its score and mix code without any input recordings. The rebuilt WAVs matched the published files byte for byte. These are stereo 44.1 kHz, 24-bit PCM masters. Download a WAV to listen or run the analysis examples below.

| Master | Duration | Tempo | Integrated loudness | True peak |
| --- | ---: | ---: | ---: | ---: |
| [Stillwater v2](Stillwater%20v2.wav) | 22.827 s | 80 BPM | −11.6 LUFS | −1.4 dBTP |
| [Black Current v2](Black%20Current%20v2.wav) | 21.250 s | 144 BPM | −10.0 LUFS | −1.5 dBTP |

## Stillwater v2

An ambient transcription built with [Score and Aurora](../PRODUCTION.md). The 21 tracks contain 1,413 clips using 31 patches. The first sound enters at 1.45 seconds. Listen for the changing balance of the sustained chord, the falling tone around 6.65 seconds, and the short, overlapping calls after the impact at 13.45 seconds. Each call has its own timing, pitch and gain.

Try the [pitch meter](../TRANSCRIPTION.md) on the falling tone. Run these commands from the repository root after installing the [Python dependencies](../README.md#developer-setup).

~~~sh
python pitch_meter.py "examples/Stillwater v2.wav" --start 6.2 --duration 1 --window .12 --step .06 --band 800 1050 --compact
~~~

Follow the peak descending toward 880 Hz. Check adjacent rows before deciding whether a new note started.

## Black Current v2

A dark dubstep score with 12 bars and a release tail. The custom Python score uses Synthient's [instrument models](../blue_instruments.py), [electronic oscillators](../electronic.py) and [players](../players.py). It generates the drum, bass, chime and voice-like layers from oscillators and noise, then mixes the generated parts with rhythmic ducking, echo and synthesized room reflections.

Listen for the exposed chimes around 8.3 seconds and the return of the bass at 11.67 seconds. Use the [band meter](../TRANSCRIPTION.md#comparing-a-performance-with-its-reference) to compare the stereo width of the sub and the upper layers across that change.

~~~sh
python band_meter.py "examples/Black Current v2.wav" --start 8 --duration 6 --window .4 --step .25 --metric width --edges 25 120 500 2000 8000 16000
~~~

Negative numbers indicate more energy in the center than the sides. The sub stays close to the center while the higher parts spread out.

## Scope

This folder contains the two finished masters. The scores, intermediate renders, stems and listening references remain private. For a score you can open and edit in the browser, use [example.json](../example.json).
