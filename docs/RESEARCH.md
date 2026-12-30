# Research

What Cinder is built on: how valve amps make their sound, how other people simulate them, and which choices this project made and why. Test results are in [NOTES.md](NOTES.md).

## 1. How a metal amp makes its sound

### A valve stage clips in two different ways

A triode gain stage has a resting point set by its cathode resistor. Push the grid down and the valve cuts off. Push it up and the grid starts to draw current, which flattens the top of the wave. The two ends don't match, and that mismatch is most of a preamp's character.

- **Warm stages** (820 ohm to 2.7k at the cathode) sit near the middle and round off gently.
- **Cold stages** (10k in a Marshall 2203, 39k in a Soldano) sit close to cut-off and slice one side of the wave off early.

[The Valve Wizard](https://valvewizard.co.uk/gainstage.html) is a good free introduction to the common gain stage. Merlin Blencowe's book, [Designing Tube Preamps for Guitar and Bass](https://valvewizard.co.uk/Book1.html), covers the rest.

### Blocking distortion

When a grid conducts, it charges the coupling capacitor in front of it. That charge takes time to leak away, and until it does the stage stays biased off. On palm mutes this is heard as a note that chokes and then blooms. Large series resistors at the grid and small coupling capacitors keep it under control. That is why Cinder solves grid current for every valve instead of using a fixed curve.

### Why the high-gain amps look alike

The SLO-100, the Dual Rectifier and the 5150 share a 39k cold stage and a similar order of stages. Builders on [Rig-Talk](https://rig-talk.com/forum/threads/origin-of-the-peavey-5150-6505-vtm-or-slo.269629) trace that part to the Soldano. The 5150 then adds more stages and throws away more signal between them.

Rob Robinette's [SLO-100 walkthrough](https://robrobinette.com/How_the_Saldano_SLO-100_Works.htm) is a useful check. The values it gives for the overdrive channel, next to the ones in `engine/parts.js`:

| Part | SLO-100 page | Cinder |
|---|---|---|
| First stage | 220k plate, 1.8k cathode with 1 uF | same (`hot`) |
| First divider | 470k with a 2 nF treble bypass, 500k Gain pot | same (`gslo`) |
| Cold clipper | 39k, no bypass, 1 nF on the plate | same (`cold39`) |
| Main distortion stage | 220k plate, 1.8k with 1 uF | same (`hot`) |
| Tone stack slope resistor | 47k | same (`slo`) |
| Feedback resistor | 39k | same (`slo` power amp) |

### Where the treble goes

High gain creates harmonics far above anything the guitar played. A real amp sheds them at every step: grid resistors working against Miller capacitance, small capacitors across plate loads, the output transformer, and finally the speaker. The SLO page makes the point directly: the capacitor on the cold clipper and the large grid resistors are there to tame the highs.

A simulation that leaves out one of those losses sounds fizzy. Cinder did, until version 1.6. See [the fizz](NOTES.md#the-fizz).

### The power amp and the speaker push back

A guitar speaker is not a plain resistor. Its impedance peaks at the cone resonance and climbs again in the treble. How much of that shape reaches the sound depends on negative feedback:

- **Little or no feedback** (Rectifier in Modern mode, AC30): the output follows the speaker's impedance, so bass and treble swell.
- **More feedback** (SLO, 5150): flatter and tighter, until Presence and Resonance take feedback away at the two ends.

Cinder solves the phase inverter, output valves, transformer, speaker load, feedback loop and supply sag together, because each of them changes the others.

## 2. Ways to simulate an amp

| Approach | Idea | Good at | Weak at |
|---|---|---|---|
| Fixed curve and filters | One distortion function between EQs | Very cheap | Doesn't react to playing |
| Circuit simulation (Cinder, LiveSPICE) | Solve the schematic for every sample | Parts can be swapped, every knob is real | Needs the schematic, and CPU |
| Wave digital filters | Rewrite the circuit as travelling waves | Efficient and stable | Awkward circuits need special handling |
| Capture (NAM and similar) | Fit a neural network to recordings of an amp | Very close to that one amp at that one setting | Nothing inside can be changed |

Pakarinen and Yeh wrote a widely cited survey, [A Review of Digital Techniques for Modeling Vacuum-Tube Guitar Amplifiers](https://muse.jhu.edu/article/266412) (Computer Music Journal, 2009).

### Circuit methods

- David Yeh, Jonathan Abel and Julius Smith, [Automated Physical Modeling of Nonlinear Audio Circuits](https://ccrma.stanford.edu/~dtyeh/papers/yeh10_taslp.pdf) (2010): a step-by-step way to turn a schematic into a real-time filter. Yeh's [thesis](https://ccrma.stanford.edu/~dtyeh/papers/DavidYehThesisdoublesided.pdf) has the detail.
- Jaromir Macak's [thesis](https://ccrma.stanford.edu/~jingjiez/portfolio/gtr-amp-sim/pdfs/Real-time%20Digital%20Simulation%20of%20Guitar%20Amplifiers%20as%20Audio%20Effects.pdf) covers push-pull stages and transformers. His shorter paper with Jiri Schimmel on [push-pull power amps](https://dafx.de/paper-archive/details/IV9AdFRgtfFewuNXM7JAfA) (2011) includes the transformer and the loudspeaker.
- Cohen and Helie, [Real-Time Simulation of a Guitar Power Amplifier](https://dafx.de/paper-archive/details/yZNxN3FPA2HJUN5vKmCG0A) (2010).

### Valve models

- **Koren**, [Improved vacuum tube models for SPICE simulations](https://www.normankoren.com/Audio/Tubemodspice_article.html): equations with a handful of numbers, matched to plate curves. Cinder uses this form for every plate current.
- **Dempwolf and Zolzer**, [A Physically-motivated Triode Model for Circuit Simulations](https://dafx.de/paper-archive/details/MGMeIyM6_9oAzOgKCuzEqw) (2011): fitted to measured 12AX7s, with care taken over grid current. LiveSPICE uses it for its 12AX7. Tested here, mixed result.
- **[Measures and models of real triodes](https://hal.archives-ouvertes.fr/hal-00811215)**: measured both new and worn valves, and reports a better fit than Koren.
- **D'Angelo, Pakarinen and Valimaki**, [New Family of Wave-Digital Triode Models](https://aaltodoc.aalto.fi/server/api/core/bitstreams/c94fca6e-463e-4f8e-a25d-9dce4aa4e8c8/content): suggests Koren is popular more out of habit than accuracy.

### Aliasing

Distortion makes harmonics above what a digital signal can hold, and they fold back down as notes that don't belong. The usual cures:

- **Oversampling:** run faster, then filter. Simple, and costly.
- **Antiderivative antialiasing:** use the average of the curve between two samples instead of its value at one. Introduced by Parker, Zavalishin and Le Bivic in 2016, with a practical write-up by [Jatin Chowdhury](https://ccrma.stanford.edu/~jatin/Notebooks/adaa.html). Holters [extended it](https://dafx.de/paper-archive/details/lp5GcJOo79OBkfcMfN3N_g) to circuits with memory.
- **What Cinder does:** solve the sample once. If a plate moved too far, rewind and solve the same instant in 4 or 8 finer steps, then take a weighted mean. The extra work is only spent on the edges that need it.

### Neural captures

Wright, Damskagg, Juvela and Valimaki, [Real-Time Guitar Amplifier Emulation with Deep Learning](https://research.aalto.fi/en/publications/real-time-guitar-amplifier-emulation-with-deep-learning/) (2020), found that three minutes of audio is enough to train on, and that for one of the amps many listeners couldn't tell the two largest models from the real thing. Cinder trains two small networks, one for the JVM410H and one for the 5150, and only for what the circuit misses. Elsewhere it uses captures from the [NAM community collection](https://github.com/pelennor2170/NAM_models) as measuring sticks.

## 3. Other projects

| Project | What it is | How it models valves |
|---|---|---|
| [LiveSPICE](https://github.com/dsharlet/LiveSPICE) | Draw a schematic and play through it | Solves the circuit. Choice of three triode models, second-order time stepping |
| [guitarix](https://github.com/brummer10/guitarix) | Full rig for Linux | Precomputed valve tables with filters around them. Also loads NAM captures |
| [Swanky Amp](https://github.com/resonantdsp/SwankyAmp) | Free amp with controls per stage | Fitted curves with grid conduction and sag |
| [BYOD](https://github.com/Chowdhury-DSP/BYOD) | Build a distortion from modules | Mixed. Its Junior B stage is a wave digital filter with a small neural network as the triode |
| [ReValver](https://www.kvraudio.com/product/revalver-by-headrush) | Commercial | Closed. Lets you swap valves, tone stacks and transformers |
| [BIAS Amp 2](https://www.soundonsound.com/reviews/positive-grid-bias-mini-guitar-bias-amp-2-pro) | Commercial | Closed. One to five preamp stages, tone stack, power amp, transformer |

The open ones were read in source form in December 2026. No code was copied from them. The idea taken from LiveSPICE is its more accurate time stepping.

## 4. Recordings to check against

| Source | What it has | Licence | Used for |
|---|---|---|---|
| [Marshall JVM 410H Dataset](https://zenodo.org/record/7970723) | One amp, 36 settings, preamp and speaker outputs | CC BY 4.0 | Matching, training, tests |
| 6505 pack by OutmodedElectronics on [TONE3000](https://www.tone3000.com) | One amp, 101 captures with the knobs written down | TONE3000 licence | Matching, training, tests |
| Captures and reamps by vossen, linked from [TONE3000](https://www.tone3000.com/tones/marshall-jcm800-2203-boostplain-5749) | JCM800 with preamp and power amp alone, Dual Rectifier across the Gain knob | TONE3000 licence | Matching, tests |
| [TS808HW dataset](https://zenodo.org/records/24165365) | One pedal, 121 settings | CC BY 4.0 | Test of the 808 |
| [GuitarML ToneLibrary](https://github.com/GuitarML/ToneLibrary) | Small neural models, some with a gain knob | GPL v3 | Rough test of the Mark IIC+ |
| [NAM_models](https://github.com/pelennor2170/NAM_models) | Many amps, knobs mostly unknown | GPL v3 | Comparing sounds |

Amps recorded at known knob settings are rare, and they are what decides whether a circuit is right.

## 5. What a producer does after the amp

Published interviews and session breakdowns of modern metal records agree on a short recipe:

- **An overdrive in front, with its drive low.** It cuts lows before the distortion. The pairing that keeps coming up is a 5150 and a Tube Screamer, an SM57 and a Vintage 30 ([Nail The Mix on Andy Sneap](https://www.nailthemix.com/andy-sneap)).
- **Less gain than you expect,** and every rhythm part played twice and panned apart.
- **A high-pass filter,** then one compressor band on the low mids that only moves on palm mutes ([Waves, metal mixing tips](https://www.waves.com/metal-mixing-tips-andy-sneap)).
- **Two microphones,** lined up in time, balanced by ear.
- **Calibrated input.** An amp model only clips as the real one does if it gets the real voltage. That needs the interface's maximum input level in dBu ([NAM on calibration](https://neural-amp-modeler.readthedocs.io/en/stable/tutorials/calibration.html)).

Cinder's boosted 5150, Chug control, Low cut, two microphones and Interface level come from this list. The people quoted have no part in this project.

## 6. Open questions

- **Output transformer.** Saturation made no measurable difference with these riffs. Lower tunings or a cranked power amp might change that. A starting point: de Paiva and others, *Real-Time Audio Transformer Emulation for Virtual Tube Amplifiers* (2011).
- **Valve spread.** Real 12AX7s differ from one another. The Dempwolf parameters for one valve suited the 5150 and no other amp tested.
- **6505+.** Cinder's 5150 matches the block letter 5150 much better than the 6505+ red channel, which deserves its own preset.
- **Schematics.** The Mark IIC+, Ecstasy, Friedman and DSL are only partly documented here.
- **Listening.** Every number in this repository is a measurement. Blind listening tests are missing.
