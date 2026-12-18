# Why the six studies feel rigid

The studies show the range of the instruments, but several play like separate demonstrations happening at the same tempo. I kept restarting the musical idea when I changed notes. The clearest giveaway is what happens at the end of a bar. Too often the next bar starts in exactly the same way, regardless of what the melody just did.

I also compressed longer musical arcs into very short excerpts. The Missing Mitten tries to show most of an orchestra in eight seconds of activity. In Gaiety the first short-note texture has time to establish itself before the transition near 29 seconds. For an eight-second shot I would usually choose one of those ideas and give it a payoff.

## Listen for the difference

Generate the one-minute comparison with `python studies.py Studies-print` followed by `python phrasing.py fresh-flow-print`. Open `fresh-flow-print/Phrasing.wav`. Each pair starts with the original study. The second take follows a one-second gap. Only our own music is in the file. Both versions of each passage use the same tempo, duration, synth models, track settings and mix. I changed musical events, including some pitches, durations, voicings and velocities. The exercise tests the arrangement as a whole. It cannot isolate the effect of each individual edit.

| Pair | First / second start | What stays fixed | What to listen for |
|---|---|---|---|
| Window Seat | 0 / 11 s | The three dry drum stems and lead match sample for sample. | Follow the lead through the first two chord changes. The accompaniment anticipates the change and leaves more room for the lead. The picked part takes over as the drums drop out. |
| Lake Glass | 22 / 35 s | The stereo pad matches sample for sample. | In the first version each chord gets one near-identical swoop. In the second, listen at 3 s and 9 s within the take. The lead stays alive over the change of harmony, then pauses for a shorter reply. |
| Downshift | 48 / 55.67 s | All three drum stems match sample for sample. | In the second version the low note continues under the clipped upper sounds. A high answer carries across the next downbeat. Some attacks are still very square, but they belong to a longer gesture. |

The controls were checked on float stems before the master. Reverb, delay and limiting naturally respond to different performances. Playback copies use matched gain and brief edge fades. Each version also has its own untouched loop master. My strongest preference is the second Downshift. Window Seat's revised guitar is quieter and more conversational, though some of the first take's bounce goes with it. Lake Glass still has a very uniform synth color in both takes.

## Where I hear it, pair by pair

### Bodega Cat and Window Seat

**The backbeat is stable in both. The supporting parts are the difference.** In Bodega Cat near 10.32 s, the drums and bottom thin out. A smaller click and ringing picked sound continue the groove. It sounds as though something that was already moving has come forward.

In Window Seat, the keys play the same three attacks, lengths and strengths in every bar. The guitar has its own repeated three-attack pattern. The bass repeats four attacks in each of the first three bars, including across the change in kick rhythm. Small timing offsets are already present. By 7.5 s the kick, backbeat, bass and lead have all stopped together. Removing those parts exposes a repeated backing pattern that never changes its role.

**Next pass.** Sing the lead over the drums alone. Place the guitar in the pauses and let its first solo pickup start just before the break. Let a finger hold a chord tone while another moves. Keep some sharply separated chord stabs. The reference has more local level contrast than either of my versions.

### Dub Zap and Downshift

**The low part keeps time while the upper part speaks.** In Dub Zap from 5.22 s, the succession of different bass sounds is easy to hear as a single line. Listen for the weight underneath the longer vowel and the short pickup leading back into the phrase.

In Downshift each growl also triggers its own low oscillator and envelope. A short syllable chops the supporting bass with it. The answers recur in the same two positions every bar, even when the previous sound changes. The result is a sequence of isolated exclamations.

**Next pass.** Give the low part its own note lengths and let the top articulate independently. Use a two-bar question and answer. The revision preserves the kick and backbeat. The reference still has more high-frequency texture and a more distinct change of bass character.

### Traversing and Undertow

**A clock can be very precise and still feel alive.** Around 30.65–38.82 s, Traversing has a soft continuing bed, sharper subdivisions and an answering sound that swells over the top. The apparent distance between them changes.

In Undertow there are 64 pulse notes with the same 80 ms gate, the same eight-note pitch sequence repeated eight times and the same four velocity values cycling sixteen times. The actual sound has a release beyond the gate. The filter sweeps, but the little melodic figure keeps insisting on the same accents. The bass enters every eight pulses and the larger voice lasts exactly 1.7 beats each time.

**Next pass.** Keep the quiet subdivision steady. First listen with every other strong accent muted. Then let the larger voice pass through the pulse for a different length each time and sustain a quiet low tone through selected gaps. Let one swell reach its peak while the ostinato is receding. The contrast here is as much about near versus far as loud versus quiet.

### Gaiety in the Golden Age and The Missing Mitten

**Listen to how the players prepare the change.** Around 24–32 s, Gaiety accelerates the surface activity into a flourish and a decisive punctuation before the long phrase unfolds. The earlier short notes have a destination.

My cellos alternate root and fifth on the beat and the upper strings answer the offbeat. All 24 upper string notes use the same written duration and touch. At 3.2 s the upper stabs stop, the reed gives way to flute and the sustained bows come in. At 6.4 s the short texture comes back. These switches advertise the section boundaries. The synthetic attacks and very shallow impression of front-to-back distance make them even more exposed.

**Next pass.** Write one four-bar comic exchange. Use the last short figure as the pickup to a held note. Let one player keep moving under the handoff. Give the low part a direction and have the ensemble shorten or lean into a particular arrival together. Listen dry before adding the room. A new room sound alone cannot supply the missing preparation.

### Apprehensive at Best and Seventh Landing

**The reference lets the listener wait.** Near the start, its high figure decays over quiet internal movement. The spaces change meaning as the music thickens over many returns. The approximately 2.917 s accent interval is a useful anchor, but only one component of that feeling.

In Seventh Landing the bass changes under every accent. On the second return the keys enter exactly an octave below the bell at the very same times. The repeated bow strokes first occupy three beats and then seven. At 8.75 s we are already at the final attack. This reads as adding tracks on schedule. The last harmony also leaves a strong pull toward another chord.

**Next pass.** Keep a bass note through the first two arrivals. Let the keys answer the bell's last two notes in the gaps. Begin the crescendo before the next accent and stop one part early. Decide whether the final harmony should point to a cut or resolve. If the scene is short, use a single escalation.

### Somnia Variation 9 and Lake Glass

**There is plenty of sustain in my version. The repetition is in the gesture.** In Somnia the relative length of the hold, slide and landing varies, the register changes and a second layer remains audible while the foreground rests. The first larger return comes roughly 12.15 seconds in.

In Lake Glass, all four phrases start on the chord change, last 3.54 beats, use the same strength and follow the same expression curve. The three slides begin 0.49, 1.72 and 2.65 beats into every bar. The keys answer at the same two offsets each time. This is why a technically connected, smooth sound can still feel mechanical.

**Next pass.** Keep the backing stable, give the lead a long arc crossing the first chord change and a much shorter answer, then move the next phrase's high point. The revised score tests that. A separate sound-design problem remains. About 93% of the original study's measured power lies in 120–500 Hz, against 54% in the reference passage. The revised take still sits around 92%. I would next separate the registers and vary the attack color in the upper part.

## What the measurements support

I compared the supplied recordings by ear with the six standalone studies, including level-matched mono excerpts, then checked the stereo files and the actual written events. The diagnostic below uses active passages with comparable musical roles. The short studies do not cover the full development of the longer tracks.

The numbers give the difference in dB between louder and quieter moments within each excerpt. Specifically, I measured the 90th minus 10th percentile of stereo RMS in 50 ms blocks, filtered to 20 Hz–17 kHz. A larger number means more contrast between those blocks. It does not measure musical quality, groove, or the length of literal silence. Compression and instrumentation both affect it. The direction of all six original comparisons also holds with 100 ms blocks.

| Reference window in seconds | Study window | Reference | Study | Rephrased |
|---|---|---:|---:|---:|
| Bodega Cat 2.581–10.323 | Window Seat 0–7.5 | 12.1 | 10.3 | 6.8 |
| Dub Zap 5.220–12.077 | Downshift 0–6.667 | 5.2 | 11.8 | 5.9 |
| Traversing 30.65–38.82 | Undertow 0–8 | 8.3 | 15.3 | — |
| Gaiety 24–32 | The Missing Mitten 0–8 | 6.0 | 9.3 | — |
| Apprehensive 0.47–9.22 | Seventh Landing 0–8.75 | 15.6 | 11.5 | — |
| Somnia 0–12.152 | Lake Glass 0–12 | 6.9 | 6.4 | 7.2 |

Three conclusions matter for future work.

1. **Preserve useful contrast.** The reference groove and suspense opening have more short-term contrast than my studies. Stretching every note or adding a blanket of reverb would make them less similar. In Downshift the low note needed to last longer. In Seventh Landing the listener needs more room between important events.
2. **Write across the bar line.** In Blue Hour, the earlier sample that worked better, a pickup at beat 3.5 leads into the next chord and a break makes room for a changed reprise. That gives the ear something to anticipate. Before arranging a new piece, decide which voice carries the listener into the next phrase, which one stops and which one responds. Change those roles on the return.
3. **Separate score problems from sound problems.** Each of the six original studies has higher left/right correlation than its reference window. This is consistent with the tightly centered presentation I hear, though a shared bass can also raise correlation. Establish a foreground, support and room with different registers and distances. Make sure the musical exchange still reads in mono. Use human timing as a finishing choice after that exchange works.

## Practical checks for the next score

- Sing or tap the main phrase without the instruments. Identify its pickup, peak, rest and landing.
- Mute the lead. The rhythm section should still lead into the next phrase. If four bars sound interchangeable, vary the accompaniment around one important arrival.
- Bring back the lead. If a second player duplicates it, decide whether the doubling adds emphasis or would work better as an answer.
- Loop the two seconds around each handoff. Try moving a single pickup earlier or carrying one part across the boundary before moving the entire beat.
- Compare at matched loudness. Check exposed tails, small-speaker playback and the original stereo mix. Keep intentional repetition where it supports the scene.

[Source scores](studies.py) · [Controlled revisions](phrasing.py) · [Comparison script](compare_flow.py)

For optional reference measurements, keep the original Studies-print folder with its numbered WAV stems. Put the recordings listed in compare_flow.py in references/ and run `python compare_flow.py "references" fresh-flow-print` in this folder. The scripts read the named references for analysis only. The rephrased scores use the existing instruments without changing the engine or original studies.
