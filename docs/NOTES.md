# Lab notes

What was tried, what it did, and what was thrown away. Newest version first. The background is in [RESEARCH.md](RESEARCH.md).

Nothing here has been judged by a listening test. These are measurements, and a good number is not the same as a good sound.

## 2.4: recordings decide, captures only help

A capture is a model of an amp. From here on the score that counts is against the recorded output of a physical amp.

**JVM410H, guitar to speaker.** The whole amp looked 15% off while the preamp was 1% off, so the power amp was blamed. The real fault was one value: the output transformer passed bass down to 14 Hz. A plain low cut at 42 Hz after the amp took the error from 15% to 1%. Raising the transformer's own limit to 125 Hz does the same from inside the feedback loop. That is about 2 henries, where 14 Hz meant 19. The preset now has the transformer value.

| Seconds 308 to 316, never studied | 2.3 | 2.4 |
|---|---|---|
| Tone at noon, 7 gain settings | 0.145 | **0.013** |
| 8 unseen tone settings | 0.151 | **0.027** |

The value was chosen on four study passages with the tone at noon. Master, Presence and Resonance were set by hand from the study passages, because the dataset does not give them. The low cut is not copied to the other amps: it makes the JCM800 and the Rectifier worse.

**A correction about the JCM800.** 2.3 said its captures may come from two amps. The original file names say one 1989 amp, recorded in February 2023 and March 2024. At Gain 10 the 2024 set starts to clip with about 7 dB less input. The same knobs were driven at different levels, and fitting both at once bent the parts. The network learned to cancel the wrong level of one session, which is why it ruined the other. A refit with one level per session puts them 12 dB apart, but still leaves 16% on settings it did not see, so it is not in.

**How good are the captures?** Where the recordings exist, the captures by vossen are 0.1 to 2% away from them.

**Alignment.** A capture compared with itself, late by one sample, already shows 0.7 to 5.7% error. Real recordings of the JVM stay within 0.2 samples of each other. The Rectifier study files were up to 1.3 samples apart at the same setting, a fault in the study material that is not fixed yet.

**Orange channel.** The Rectifier's orange channel was only checked by waveform error. By ear it would fail: the treble is almost 3 dB too strong.

## 2.3: a network for the Rectifier, and none for the JCM800

**A correction to 2.2.** The 9% given for the Rectifier below holds with the tone knobs at noon. On captures of the same amp with the mids at 0 and Treble at 8.5, 2.2 is 16 to 20% off. Refitting with both tone settings brought the circuit to 8 to 14% there, and moved the tone stack back towards the schematic.

**The first networks were under-trained.** 3,000 steps, against tens of thousands for an ordinary capture. The error on the study material was as high as on new material. What changed:

- A trainer written by hand for one CPU instruction set, checked against PyTorch to a few parts in a million. With 16 channels instead of 12 it still takes about half the time per step.
- Learning *through* the power amp. The correction goes in before the power amp, which squashes it. A linear shortcut had errors as large as the correction. A small network that imitates the solved power amp (0.2% error) stands in for it during training. It does not ship.
- One level and one delay learned per capture, because the files carry neither.
- Four times more playing per setting, and 18,000 steps with the SOAP optimiser. About 90 minutes on two cores.

**The Gain pot.** With the rest of the circuit fixed, each capture was matched to the knob position that fits it best. The label and the best match differ in the same way on both channels and both tone settings:

| Label | 1 | 2 | 4 | 5 | 6 | 8 | 10 |
|---|---|---|---|---|---|---|---|
| Position used on the old curve | 0.3 | 1.75 | 4.4 | 5.2 | 6.4 | 8.5 | 8.6 |

The curve was drawn from these study settings. Gain 9, kept out, matches best at about 8.6, and the curve says 8.5. Gain 3 and 7 match less well: at least 3.6 and 7.6, against 3.1 and 7.4. On the study material this took the circuit's error at Gain 1 from 0.58 to 0.14, and at Gain 10 from 0.47 to 0.26.

**Result,** in the real engine at 4x, on playing not used for training. Level and delay are matched per clip:

| Capture | Circuit | With network |
|---|---|---|
| Gain 3 / 5 / 7 / 9, not studied | 0.127 / 0.082 / 0.119 / 0.104 | 0.044 / 0.024 / 0.045 / 0.023 |
| Scooped, Gain 7.5, not studied | 0.126 | 0.054 |
| Orange channel, Gain 4 / 7, not studied | 0.066 / 0.102 | 0.019 / 0.048 |
| Gain 6, scooped 5 and 10, studied | 0.087 / 0.082 / 0.136 | 0.023 / 0.016 / 0.037 |

It is one amp. Another Rectifier will differ.

**False notes.** Sine tones, energy that is not a harmonic, at Gain 8: -51 dB, against -61 dB for the circuit alone and -30 dB for the capture it was trained on.

**The JCM800 network failed.** The captures come in two sets: one marked as a 1989 amp, the other with no information in the files. They disagree about where the Gain knob sits. (2.4: they are one amp, recorded at two input levels.) Trained on the unmarked set, the network reached 6 to 9% on what it studied. On the 1989 set it raised the error of the preamp alone from 8 to 41%. Part of its last material was made with a wrong Presence curve, a bug found later, but that preamp capture does not pass through the knob. It does not ship.

**Two bugs worth remembering.** The trainer reused a buffer before the backward pass had read it, which ruined every fourth step without an error message. And the first network started with a loud click, because its memory was empty. All networks now start from rest.

**Still off.** The network uses about a third more CPU on this amp, and there is still no blind listening test.

## 2.2: two more real amps, fitted as circuits

**The source.** Vossen (northernfox on TONE3000) shares his captures and reamps in a public folder: a 1989 JCM800 2203 at several knob settings, with its preamp and power amp also captured alone, and a three channel Dual Rectifier at every whole number on the Gain knob with the other controls at noon. All through a Suhr reactive load. The TONE3000 page licenses the files for use and lets people publish what they output, but not the files. None is in this repository.

**Blind.** Textbook values gave a JCM800 within about 1.1 dB of the real tone at full gain, and a Rectifier within 1.2 dB at Gain 10 but 10 dB off at Gain 1. A sweep showed why: the real Gain knob at 5 did what ours did at 3. The error was in the parts around the pot.

**Fit.** 22 values for the Rectifier and 25 for the JCM800, each held near its textbook value, by least squares on the wave itself. Error is waveform error, tone in brackets:

| Captures | Textbook | Fitted and rounded |
|---|---|---|
| Rectifier, Gain 2, 4, 6, 8, 10 (fitted) | 0.195 (2.2 dB) | 0.082 (1.4 dB) |
| Rectifier, Gain 1, 3, 5, 7, 9 (held out) | 0.237 (3.6 dB) | 0.090 (2.2 dB) |
| Rectifier, orange channel, never fitted | 0.181 (2.7 dB) | 0.097 (2.0 dB) |
| JCM800, 4 settings (fitted) | 0.252 (1.3 dB) | 0.114 (0.7 dB) |
| JCM800, 3 settings (held out) | 0.256 (1.6 dB) | 0.159 (1.0 dB) |

**What moved.** The Rectifier's Gain pot has a steeper taper than the usual audio law, and smaller treble capacitors around it. The JCM800's Preamp pot behaves close to linear, and its power amp has much less feedback than the schematic suggests. A fit can hide one wrong part behind another, so these are values that behave like the amp and not a parts list. One was pulled back by hand: the Rectifier's fit asked for output valves idling at 148% of their rating, and ships at 110%.

**Still off.** Rectifier Gain 1 is 6 dB out in tone. One JCM800 capture doesn't state its Presence setting, and 5 was assumed.

**Networks.** The JVM410H and 5150 keep their own, with the same weights. The code that runs them was rewritten to work on four numbers at a time, which makes the network about 3.6 times cheaper in the browser. The output differs from the old code by as much as the old code differs from itself under another compiler setting.

**Riffs.** The four metal riffs were cut from longer takes, looped and doubled left and right, which sounded artificial. The page now has nine single takes of 10 to 15 seconds with no loops inside. The page splits them into slices, renders them on several cores, and starts to play before the end is ready.

## 2.1: more sources, and one network for every amp

The sound of the engine did not change in this version. Three questions were asked, and none of the answers earned a place in it.

**Is the 808 right?** The [TS808HW dataset](https://zenodo.org/records/24165365) by Andričević, Hahn, Meisen and Tercan (CC BY 4.0) has a real pedal at 121 positions of Overdrive and Tone. One input level was fitted for all clips, and the loudness of each clip was matched. Mean waveform error on 187 clips kept out of the fit:

| Pedal | Error |
|---|---|
| As shipped | 0.047 |
| With knob curves fitted to the real one | 0.042 |
| With knob curves and part values fitted | 0.043 |

The gain is too small to move the knobs in everyone's saved projects. The pedal stays.

**Is the Mark IIC+ right?** Probably not at high gain. It was compared with a [GuitarML](https://github.com/GuitarML/ToneLibrary) model of a real one that has a working Drive knob. The best of a few knob positions leaves this much of the sound that no equaliser can explain:

| Drive on the model | Left over |
|---|---|
| 0% | -8.4 dB |
| 25% | -6.2 |
| 50% | -4.3 |
| 75% | -3.9 |
| 100% | -4.2 |

The model is small and has its own error, so this is a warning and not a measurement. The page and the plugin now say that this amp is the least certain.

**Can one network improve every amp?** Two attempts.

*One better valve for all.* The same correction to the valve curve, plus a tiny network, went into every valve of the JVM410H and the 6505 and was fitted on both at once. The curve alone moved the JVM410H from -11.54 to -11.75 dB and the 6505 from -8.54 to -8.60. The tiny network took the training error from 0.256 to 0.249. What the circuits miss is not in the valve curve.

*One shared network that reads the part values.* It was trained on both amps for 45 minutes.

| Waveform error | Circuit | Separate networks | Shared network |
|---|---|---|---|
| 6505, unseen tone and gain | 0.187 | 0.031 | 0.032 |
| 6505, the same with overdrive | 0.406 | 0.094 | 0.092 |
| JVM410H, gain 1, 5 and 8 | 0.098 | about 0.024 | 0.065 |

Then it met amps it was never trained on. Sound that no equaliser can explain, lower is better:

| Capture | Circuit | Shared network |
|---|---|---|
| JCM2000, gain 6 | -6.9 dB | -6.5 |
| JCM2000, gain 8 | -7.1 | -6.7 |
| Jet City, gain 4 | -8.6 | -7.1 |
| Jet City, gain 6 | -7.2 | -6.1 |
| Block Letter 5150 | -11.2 | -13.5 |

It makes four of five worse. The fifth is a close relative of the 6505, and the 6505's own network does better there (-14.3). With two amps to learn from, it learned two amps. The JVM410H and the 5150 keep their own networks.

**What would change the answer:** more amps recorded at known knob settings. A handful of very different circuits is a guess at the minimum.

## 2.0: a second real amp at known settings

The 6505 pack by OutmodedElectronics (TONE3000) has 101 captures with every knob position in the file name. 41 are the plain lead channel. They were made with a DIYRE reamp box and a Suhr reactive load, at 11.5 dBu. The files are not in this repository.

**The circuit, blind.** Tone was 4.3 dB off, but nearly all of that was one constant shape. The knobs themselves behaved to within 0.7 dB. After entering the known load and fitting the feedback and tone stack values, the error was 0.64 dB on three tone settings kept out of the fit.

**The speaker load.** The old model had a bass resonance about three times too wide and too little inductance. All amps now use the values of the reactive load. With the knobs refitted, the tone error against captures of other amps moved little:

| Capture | Before | After |
|---|---|---|
| JCM2000, gain 6 | 1.05 dB | 1.04 dB |
| JCM2000, gain 8 | 0.87 | 0.87 |
| Mark IV | 1.11 | 1.22 |
| Twin | 0.82 | 0.74 |
| AC15 against our AC30 | 7.44 | 6.30 |
| JVM410H | 2.36 | 1.92 |
| Jet City against our SLO | 0.88 | 0.82 |
| 5152 against our 5150, whose circuit also changed | 1.08 | 1.42 |

Six of eight are equal or better, two are worse. It is a correction to the physics, not a jump in sound. The JVM410H preset needed Resonance at 3 instead of 1.5 after the change. Its tone error on the page's recording is now 0.31 dB, from 0.54.

**A delay hiding in the captures.** The first network lost 3 to 4 dB above 2.5 kHz. The cause: each capture carries its own latency, anywhere from 9 to 25 samples, and one shared value had been used. Averaged over files, the highs blur and the network learns to turn them down. Measuring the delay for each capture fixed the highs and cut the error from 0.061 to 0.031.

**A pedal in front.** Trained on plain guitar only, the network was poor behind an overdrive (0.2 to 0.3). Playing simulated 808 signals through the same captures for training brought that to 0.09.

**One network for every amp?** A shared network was built that is told the part values of each valve and generates its own input weights from them. Trained on one amp and tested on the other (these runs used the single shared delay, so read them as a direction):

| Trained on | Error on the 6505 | Error on the JVM410H |
|---|---|---|
| Nothing, circuit only | 0.255 | 0.039 to 0.142 |
| JVM410H | 0.220 | 0.011 to 0.039 |
| 6505 | 0.059 | 0.61 to 0.77 |

From the JVM410H to the 6505 it helps a little. The other way it ruins the amp. Two amps are not enough for a network to learn what part values mean, so each amp keeps its own.

**Cinder Ultimate** now uses the whole measured 5150 preamp with its correction, a Powerball power amp and the graphic EQ. Tar and Flare were scored too and left alone.

**Cost.** The network runs at 96 kHz on the 5150 (192 at 8x quality). False notes stay 40 dB down or more. Cinder Ultimate needs about 0.8 of one core on the slow test machine at 4x, up from 0.7 for the circuit alone.

**Tried and dropped.** A loss on third-octave balance (worse waveform, little gain in tone). A shelf after the network to restore highs (unnecessary once the delays were right).

## Version 1.9

The question: where does a neural network earn its place in a circuit model?

### Where

The 1.8 tests had already found the gap. The tone controls and the power amp were close as circuits. What was left was in the distorting preamp. So the network sits there and nowhere else: it reads the guitar and the voltage at each of the four valves and the follower, looks back about 43 ms, and adds a few volts after the last valve. The tone stack, power amp and cab that follow are solved as before, so the knobs keep working at settings the network never saw.

### Does the circuit help the network?

Two networks of nearly the same size got the same training, 50 minutes on two processor cores and four gain settings with every tone knob at 5. One saw only the guitar and the gain setting. The other also saw inside the circuit. Both fed the solved tone stack. Waveform error, lower is better:

| Never seen in training | Circuit alone | Network alone | Both |
|---|---|---|---|
| 8 tone settings, average | 0.151 | 0.032 | **0.029** |
| Gain 4 | 0.090 | 0.021 | **0.015** |
| Gain 6 | 0.090 | 0.018 | **0.014** |
| Gain 8 | 0.093 | 0.090 | **0.033** |

The network does most of the work on this measure. The circuit helps most where the training data has a hole. The positions of the real gain pot at 4, 6 and 8 were measured first, on another clip: 16, 24 and 66% of its travel.

### The version that ships

Trained on gain 1, 2, 4, 5, 8 and 10. Gain 6 and all eight tone settings were kept back. Results of the real engine on seconds 308 to 330 of the recordings:

| | Without | With |
|---|---|---|
| 8 unseen tone settings | 0.144 | **0.032** |
| Unseen gain 6 | 0.095 | **0.014** |
| Phase, degrees | 7.0 | 3.6 |
| Spectrogram, short / long, dB | 2.7 / 2.6 | 2.1 / 1.8 |
| Roughness, dB | 0.26 | 0.15 |
| Tone, dB | 0.62 | 0.63 |
| Peaks, dB | 0.22 | 0.38 |

Tone did not improve and peaks got slightly worse.

### Three faults on the way

- **The network cheated on size.** With a free output level it learned a huge correction and scaled everything back. The level is now fixed.
- **It disturbed its own input.** Added to the driver valve, the correction changed that valve's load and so the voltages it was computed from. It now has its own copy of the tone network.
- **False notes.** On high single notes it added tones at about -20 dB that no amp makes. Riff scores did not show this at all. Clean inputs did not help, so the network itself was the source. Training on pure tones with a penalty for false notes, as in [this paper](https://arxiv.org/abs/2505.11375), brought them to between -26 and -31 dB. Running the network at 192 kHz with its look-back stretched four times brought them to between -41 and -51 dB, against -47 to -53 for the circuit alone, with no change in accuracy.

### Behaviour outside the training data

From -50 to +12 dB playing level, with and without the 808, it changes level and tone by a dB or so at normal levels, and up to 4 dB on very quiet playing. Silence stays silent. Hiss at the input comes out about 5 dB louder.

### Limits

- One amp. Every other preset would need its own recordings with a dry input.
- It fits one preamp, so it switches off when a valve in it is swapped.
- It costs a third to a half more processor time.
- No listening test.

## Version 1.8

The question: can this be tested against a real amp whose knob settings are known, and with more than frequency balance?

### The recordings

The [Marshall JVM 410H Dataset](https://zenodo.org/record/7970723) (CC BY 4.0) has 36 settings of a real amp's OD1 channel. Each has the dry input, the preamp output and the speaker output into a reactive load. Eight settings are kept apart for testing. Nothing below was fitted on those eight. The last 90 seconds of playing were also kept back from the tone stack and preamp fits. The power amp fit and the preset's Resonance knob did use short clips from that section at the middle setting, and were checked on other clips.

### Tests that hear more than frequency

`research/score.py` compares two recordings in eleven ways, after matching loudness and delay. To check that the tests work, one fault at a time was planted in a real recording:

| Planted fault | Tone, dB | Waveform, dB | Phase, degrees | Spectrogram short / long, dB | Attack, dB | Roughness, dB | Peaks, dB |
|---|---|---|---|---|---|---|---|
| Phase only | **0.00** | -2.8 | 40 | 3.4 / 0.4 | 1.2 | 0.3 | 1.5 |
| Echo-like smear | 0.08 | -8.8 | 19 | 1.5 / 0.5 | 1.2 | 1.4 | 0.2 |
| Squashed dynamics | 0.33 | -20.3 | 0.1 | 0.8 / 0.6 | 2.0 | 0.1 | 0.0 |
| Fizz at -20 dB | 0.84 | -15.9 | 0.1 | 2.3 / 1.9 | 0.3 | 1.7 | 1.2 |
| Harder clipping | 1.21 | -11.8 | 2.9 | 2.2 / 1.7 | 1.3 | 0.3 | 5.0 |

A frequency test alone cannot see a phase fault at all.

### Tone controls

At a fixed gain, two takes with different tone settings divide out to the tone stack alone. The schematic Marshall stack, untouched, was within 0.2 to 0.6 dB on most settings. The largest misses were Bass at 0 and 2.

**Cause:** ideal pots. The Treble and Mid pots measured S shaped, and Bass reached 13% at half travel instead of 9%. With those curves, the error on the eight unseen settings fell from 0.91 to 0.70 dB (1.27 for the generic Marshall values used before). Every amp now uses these curves, and the preset knobs were turned to keep each preset's sound. They come from one amp, so other brands may differ.

### Power amp

The real preamp signal went into the solved power amp, and its output was compared with the real speaker output. After fitting nine values of the feedback, transformer and load, plus the roll-off and delay of the recording chain, the waveform error was -28 dB, also on playing and gain settings that were not fitted. The power amp was running almost clean here, so this says little about how it distorts.

### Preamp

A four-valve and a three-valve circuit were fitted by search. Four valves matched clearly better. The two best searches ended on nearly the same values. Letting the constants of the valve model move as well did not help (0.664 against 0.656), so the valve model is not the weak point.

The first round ended with 5 M resistors. Those fit well but no amp has them, so the search was repeated inside sensible limits, then rounded to standard values. The gain pot measured 20% at half travel, so the real amp's Gain 5 is 6.6 here.

**Finished preset, guitar to speaker, 8 unseen settings:** tone 0.25 to 0.8 dB, phase 3 to 14 degrees, waveform -6 to -13 dB. The best published neural model of this amp reaches 0.023 (-16 dB) on its unseen settings, this one 0.14 (-8.5 dB).

### Touch

`research/jvm/feel.py` plays the same riff at seven strengths. Over 36 dB, the level of the 5150 follows its capture within 1 dB. Its harmonics are within the spread of eight real amps. The VH4 and the BE-100 are the furthest from that group.

### Still open

- The scores with captures compare amps whose knob settings are unknown.
- A pack of 101 captures of a Peavey 6505 with every knob setting in the file name exists on TONE3000. It would allow the same work on the 5150.
- Nobody has compared this blind with a real amp.

## Version 1.7

The question for this version: what would stop a working metal producer from using it on a record?

### Behaviour in a session

**Method:** `research/session_clicks.py` changes one thing while a note rings and looks at the largest jump in the waveform compared with the normal signal (1 is no click), and at the slowest audio block. A block of 128 samples at 48 kHz has 2.67 ms.

| Change while playing | 1.6 | 1.7 |
|---|---|---|
| Cab, click ratio | 8.4 | 1.0 |
| Output knob, click ratio | 6.5 | 1.0 |
| Valve, pedal or power amp, slowest block | 4.9 ms | 1.7 ms |
| Every other control, click ratio | not measured | 0.6 to 1.5 |

**Cause:** the audio thread solved the resting voltages of a new amp itself, and cabs and output gain jumped.

**Fix:** a second amp settles on its own thread and is faded in when ready. Cabs crossfade over 20 ms and gains glide.

`research/session_formats.py` covers buffer sizes, sample rates, saved state and broken input. It found one fault: NaN at the input silenced the plugin until it was reloaded. The plugin is compiled with fast maths, which allows the compiler to drop an ordinary NaN test, so the check now looks at the bits. The input is also limited to 16 times full scale.

### Palm mutes

**Finding:** against four captures of real boosted amps, the jump in the low mids on the hardest palm mutes was within their range, but on the high side, about 1 dB over the average.

**Added:** Chug control, one compressor band from about 120 to 300 Hz, as metal mixers commonly use after the amp. At the default of 6 it takes 3 to 5 dB off the hardest chugs and nothing off leads.

### A boosted 5150

The stock preset with an 808 in front was 2 to 6 dB too heavy at 80 to 125 Hz against a capture of a real boosted block letter 5150. The new preset is within about 1 dB of it in every band above 60 Hz. It was fitted on the same riffs it is compared on, so treat that as a fit and not as a prediction.

### Two microphones

Four more recordings from the same CC0 pack. Their starts were lined up so that blending any two loses less than 0.6 dB to cancellation.

### Tried and dropped

- Predicting the next solution from the last ones: 3 to 4% fewer instructions, and some blocks of the VH4 stopped converging.
- Skipping the coarse step when a fine one is certain: 10% faster, more aliasing on the Mark.
- 2x as the default quality: aliasing on the Ultimate rises to -31 dB for a 4.6 kHz note. 4x stays.
- Switching to 8x by itself for offline renders: the plugin framework does not pass on that a render is offline.

### Still open

Nobody has compared this blind with a real amp. The Windows build has never been run. Input is mono.

## Version 1.6

### The fizz

**Question:** what separates these amps from real ones, once cab and mix are the same?

**Method:** two riffs through 19 NAM captures of real high-gain amps, then through the same Vintage 30 cab. That gives a crowd of real amps with an average and a spread for 12 frequency bands, note decay, noisiness and peak level. Every Cinder amp was placed against that crowd.

**Finding:** nearly all of them had far too much energy above 4 kHz, up to 9 dB around 5 kHz and 14 dB around 8 kHz. They were also more noise-like between 1 and 5 kHz. The block letter 5150 was the closest, 2 to 3 dB too bright against its own capture. The SLO-100 was already inside the crowd.

**Cause:** not enough treble loss after the last valve. The clipping was creating harmonics that a real amp would have shed.

**Fix:** a treble bleed capacitor across the last plate load (`hf` in a preset, in pF), and new settings for the tone controls. Real amps lose treble in several places, so this one part stands in for all of them. It is a voicing, not a schematic value.

**Check:** the settings were chosen on the chug and thrash riffs. The table uses groove and doom, which the search never saw. Distance is in standard deviations of the crowd, the rest in dB against its average.

| Amp | Distance before | after | 5 kHz before | after | 8 kHz before | after |
|---|---|---|---|---|---|---|
| Cinder Ultimate | 1.60 | 0.62 | +5.4 | +0.1 | +7.5 | -0.3 |
| Cinder Tar | 1.84 | 1.21 | +3.4 | +1.6 | +5.1 | +2.7 |
| Cinder Flare | 1.92 | 0.69 | -0.9 | 0.0 | -0.4 | +1.0 |
| Mesa Dual Rectifier | 1.54 | 1.02 | +3.3 | +0.8 | +6.2 | +2.9 |
| Peavey 5150 | 1.49 | 1.18 | +3.3 | +1.0 | +5.1 | +1.5 |
| Mesa Mark IIC+ | 2.53 | 1.49 | +7.8 | +1.9 | +12.9 | +3.2 |
| Diezel VH4 | 1.56 | 0.99 | +1.9 | +1.3 | +2.7 | +2.2 |
| ENGL Powerball | 2.44 | 1.61 | +6.1 | -0.3 | +8.2 | -0.5 |
| Bogner Uberschall | 2.49 | 1.20 | +8.4 | +0.8 | +12.9 | +2.1 |
| Bogner Ecstasy | 1.05 | 0.81 | +2.1 | +0.5 | +3.1 | +0.5 |
| Friedman BE-100 | 1.41 | 0.45 | +5.6 | +0.5 | +9.1 | +1.3 |
| Marshall JCM2000 DSL | 1.70 | 1.12 | +5.8 | -2.7 | +9.2 | -2.9 |
| Soldano SLO-100 (unchanged) | 0.76 | 0.76 | +0.3 | +0.3 | +0.8 | +0.8 |

The DSL looks slightly dark because it was matched to two captures of a real JCM2000, not to the crowd. The Tar is allowed to stay heavier in the lows. The clean and vintage amps, the JCM800, the Rockerverb and the Model T were left alone.

### A more accurate solver

**Question:** LiveSPICE steps through time with a second-order method. This engine used a first-order one. Does it matter?

**Method:** render at 2x and 4x, compare with the same engine at 16x, through a cab. Lower is better, in dB.

**First answer, wrong:** 3 to 6 dB better. A delay of about a third of a sample between the settings was hiding the rest. With that removed:

| Amp | Old 2x | New 2x | Old 4x | New 4x |
|---|---|---|---|---|
| Cinder Ultimate | -25 | -48 | -31 | -55 |
| Cinder Tar | -36 | -57 | -43 | -64 |
| Cinder Flare | -33 | -48 | -40 | -53 |
| Fender Tweed Deluxe 5E3 | -38 | -64 | -40 | -72 |
| Fender Deluxe Reverb | -35 | -36 | -37 | -39 |
| Fender Twin Reverb | -50 | -54 | -57 | -55 |
| Vox AC30 Top Boost | -32 | -44 | -35 | -54 |
| Marshall JTM45 | -45 | -53 | -56 | -57 |
| Marshall 1959 Super Lead | -43 | -55 | -50 | -65 |
| Marshall JCM800 2203 | -45 | -60 | -51 | -66 |
| Soldano SLO-100 | -35 | -53 | -41 | -62 |
| Mesa Dual Rectifier | -31 | -50 | -37 | -60 |
| Peavey 5150 | -34 | -58 | -41 | -64 |
| Mesa Mark IIC+ | -30 | -38 | -36 | -48 |
| Diezel VH4 | -32 | -46 | -38 | -49 |
| ENGL Powerball | -41 | -61 | -47 | -69 |
| Bogner Uberschall | -36 | -47 | -40 | -56 |
| Bogner Ecstasy | -37 | -53 | -43 | -59 |
| Friedman BE-100 | -29 | -37 | -34 | -42 |
| Marshall JCM2000 DSL | -32 | -40 | -37 | -45 |
| Orange Rockerverb | -37 | -47 | -43 | -52 |
| Sunn Model T | -50 | -68 | -57 | -74 |

**What changed:**

- Every capacitor and inductor uses a trapezoidal rule with slight damping (0.9 instead of 1), so hard clipping can't make it ring.
- The averaging filter that fights aliasing dulled the top end a little. The final filter now undoes that.
- The 808 pedal and the power amp got the same treatment.
- Tighter convergence limits in the power amp. This fixed the AC30 and the Tweed, which had been stopping too early.

The Deluxe Reverb gained least. The reason hasn't been found.

### Aliasing

Highest level of notes that shouldn't be there, 1237 Hz test tone at 4x: 5150 from -46 to about -73 dB, Ultimate from -47 to about -68 dB.

One trap on the way: with its new treble bleed the Ultimate went *up* to -41 dB. The engine was switching between coarse and fine steps in a pattern that made its own tones. Refining earlier (when a plate moves 2.5 V instead of 5 V) removed them.

### Tried and dropped

| Idea | Result |
|---|---|
| Dempwolf triode model, three measured parameter sets | One set brought the 5150 0.7 dB closer to its capture. No real gain on the 6505+, JCM2000 or Mark IV |
| Output transformer saturation | No benefit at any setting tried |
| Solving the whole preamp twice per sample, so valves see each other's grid current without delay | No change at all |
| 16 fine steps on the hardest edges | Same result as 8 with the new solver, and slower |

### How close is the 5150?

Share of a real block letter 5150 that remains unexplained after removing EQ differences, in dB. Lower is closer.

| Amp | Left over |
|---|---|
| Cinder's 5150, stock knobs | -10.3 |
| Real JCM2000 | -8.1 to -8.4 |
| Real 6534+ | -4.4 |
| Real 6505+ | -4.0 |

With knobs and input level adjusted to suit that capture it reaches -12.7, on riffs used for the adjustment and on others. Two captures of the same real JCM2000 at different gain settings are also about 12.7 dB apart. Caveats: the capture had already been used while building the amp, its knob settings are unknown, and the riffs are short.

### Artwork

New procedural surfaces in `render/surf.py`, all at one scale so grain, scratches and chips match from part to part:

- **Paint:** metal flake, orange peel, chips with a ring of primer around bare steel, hairline scratches, drip stains, wear that follows rounded edges
- **Plated metal:** haze from hands, rust pits in clusters with a stained halo, scratches, brighter edges, grime in corners
- **Faceplate:** brushed grain at three sizes, nicks, stains, rubbed edges
- **Chassis and knobs:** rolled steel with rust creeping in from the corners, scuffed Bakelite

First attempts that looked wrong: scratches as wide as cables, perfectly round chips, and edge wear as an even line.

## Version 1.5.1

The Ultimate had about 19 dB less gain than the 5150. An automatic search had been rewarded for note clarity, and had quietly traded gain for it. A fifth preamp valve fixed it. **Lesson:** a search improves what it is scored on and nothing else.

## Earlier

- **Mud cut** at 5 removed body along with mud. It now starts at 1.5.
- **Test riffs** were once stitched together from single notes. Replacing them with a real double-tracked performance changed most decisions.
- **Noise gate** reached only down to about -60 dB. It now goes much lower and closes more slowly.
- **Power amp** began as a curve with filters, and became a solved circuit in 1.2.
- **Feedback loop** could fail to settle and spike. Its solution is now kept between two bounds.
