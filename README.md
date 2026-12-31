# Cinder

**A modular metal amp you can take apart.** Swap the valves, the networks between them, the tone stack, the power amp, the pedal and the cab, and hear what each one does. It runs in a browser and as a VST3 or CLAP plugin.

**[Play it in your browser](https://luismars.github.io/cinder-amp/play/)** or [read how it was made](https://luismars.github.io/cinder-amp/).

![The Cinder amp](docs/images/amp.png)

Put an Uberschall stage in front of a 5150 cold clipper and a Powerball power amp. It works because nothing here is a preset curve: each valve, coupling capacitor and tone control is solved as part of the circuit, for every sample.

## What's in it

- **3 Cinder amps** built from the best parts of the others: *Ultimate* (tight, on a measured 5150 preamp), *Tar* (doom), *Flare* (lead)
- **Amps grouped by maker,** with a filter for the job: tight, huge, lead or clean
- **20 amps based on real circuits**, from a Tweed Deluxe to the 5150, Dual Rectifier, VH4, Uberschall, Powerball and JVM410H, plus a boosted 5150 matched to a real one
- **A learned correction** for the JVM410H, the 5150 and the Dual Rectifier: a small neural network inside the preamp that adds only what the circuit misses, with every knob still a real part
- **Pedals:** 808 overdrive, treble booster, clean boost, HM-2 style chainsaw, noise gate
- **Valve types** for every socket, with Bias and Sag
- **Cabs:** six real 4x12 recordings, three approximations, or your own impulse response. Blend two microphones and flip the phase
- **Mix tools:** low and high cut, a chug control that ducks the low mids on hard palm mutes, mud cut, room
- **Interface level** in dBu, so the amp gets the voltage your guitar really makes
- **Every stage explained:** its wave, its circuit and what to listen for
- **A map of parts instead of a list:** each part sits where it sounds, tight to full and softer to hotter, with the measured change before you choose it

![The pedals](docs/images/pedals.png)

## In a session

![The plugin, open on the cold clipper of the preamp](docs/images/plugin.png)

The plugin is tested the way a session would use it:

| Test | Result |
|---|---|
| Swap a valve, pedal, power amp or cab while playing | No clicks, no gap |
| Time per 128 samples, Cinder Ultimate, slow test machine, 2.67 ms available | 1.7 ms at 2x quality, 2.3 ms at 4x, with peaks above the limit. Use a bigger buffer or 2x to play live |
| Turn any mix control while playing | No clicks |
| Save a project and open it again | Identical, to -162 dB |
| Buffers from 16 to 8192 samples | Identical, to -101 dB |
| 44.1, 88.2, 96 and 192 kHz | Within 0.03 dB of 48 kHz in every band |
| Broken audio (NaN, infinity) at the input | Recovers at once |

Not there yet: true stereo input (it reads the left channel), tuner, transpose, code signing.

## Try it

**In a browser**

```
cd web
python3 -m http.server 8123
```

Open http://localhost:8123. Plug in a guitar and press *Start live input*, or listen to the built-in riffs.

**In a DAW:** build the plugin (below), then copy `Cinder.vst3` or `Cinder.clap` to your plugin folder. [MANUAL.txt](MANUAL.txt) has the locations and explains every control.

## How it works

```
guitar > gate > pedal > valve stages and networks > tone stack > phase inverter > output valves
       > transformer > speaker load (with feedback to the inverter) > cab recording > mix
```

- **Valves** use Koren's equations plus grid current, solved with Newton's method.
- **Networks and tone stacks** are solved as real resistors and capacitors.
- **The power amp** is one coupled circuit, including the speaker's impedance, negative feedback and supply sag.
- **Aliasing** is held down by re-solving fast edges in up to 8 finer steps, on top of 2x, 4x or 8x oversampling.

- **The learned correction** (JVM410H, 5150 and Dual Rectifier, one network each) reads the guitar and the voltage at each valve, and adds a few volts after the last valve, ahead of the tone controls. It runs at 96 or 192 kHz to keep false notes down.

One file, [`engine/engine.c`](engine/engine.c), does all of it. It compiles to WebAssembly for the page and is converted to C++ for the plugin, so both sound the same.

## How good is it?

**Against a physical amp with known knob settings.** The [Marshall JVM 410H Dataset](https://zenodo.org/record/7970723) has the dry guitar, the preamp output and the speaker output of a real amp at 36 settings. The JVM410H preset was matched to some of them, then tested on others:

| Part | Result on material not used for matching |
|---|---|
| Tone, whole amp, 8 unseen tone settings | within 0.25 to 0.8 dB |
| Tone controls alone, straight from the drawing | 0.9 dB, or 0.7 dB with measured pot curves |
| **Whole amp, guitar to speaker, 7 gain settings** | **1.3%** waveform error (14.5% before 2.4) |
| **Whole amp, 8 unseen tone settings** | **2.7%** (15.1% before 2.4) |
| Power amp alone, waveform error | about -28 dB |
| Preamp, waveform error, circuit alone | 0.144 on average |
| Preamp, waveform error, with the learned correction | **0.032** on average |

For scale, the best published neural model of this amp reports 0.023 on unseen settings, trained at three tone settings. Trained at one, as here, it reports 0.048. Those figures cover the whole amp and are computed on other clips, so compare them loosely.

**Against a Dual Rectifier.** Captures of one amp by vossen (northernfox on [TONE3000](https://www.tone3000.com)), at every whole number on the Gain knob and at two tone settings. Eight of them taught the network. These seven did not. Measured in the shipped engine, on playing it never trained on:

| Waveform error | Circuit alone | With the learned correction |
|---|---|---|
| Red channel, tone at noon, Gain 3, 5, 7, 9 | 0.108 | **0.034** |
| Red channel, scooped mids, Gain 7.5 | 0.126 | **0.054** |
| Orange channel, Gain 4 and 7 | 0.084 | **0.034** |

It makes about 21 dB fewer false notes than the captures it learned from. No capture file is in this repository.

**The Rectifier against recordings, not captures.** The table above is measured against captures, which are models themselves. The same author also shares recordings of the amp with scooped mids. Against those, on 5 second pieces, the error is 2 to 7% at Gain 5, 7 to 19% at Gain 7.5 and 7 to 12% at Gain 10.

**JCM800: not there yet.** Against recordings of a real 1989 amp at Gain 8 the preamp is about 11% off and the whole amp about 26%. Its parts were fitted to two recording sessions made at different input levels, which bent the values. A network trained on it failed for the same reason and is not included.

**Against a 6505 at 41 known knob settings.** [TONE3000](https://www.tone3000.com) has a pack of captures of a Peavey 6505 lead channel by OutmodedElectronics, made through a reactive load with the knob positions written down. Half were used to fit and train, the rest only to test. No capture file is in this repository.

| Waveform error, settings not used for training | Circuit alone | With the learned correction |
|---|---|---|
| New tone settings, new gain | 0.187 | **0.031** |
| New tone settings, new gain, overdrive in front | 0.406 | **0.094** |
| The shipped engine, 10 mixed settings | 0.168 | **0.047** |

It also helps on a 5150 it never met. On another person's capture of a Block Letter 5150, the part of the sound no equaliser could explain drops from -11.2 to -14.3 dB. On the 6505+ and 6534+, which are different circuits, it makes things slightly worse.

**The overdrive pedal against a real TS808HW.** On clips from a [dataset of 121 knob settings](https://zenodo.org/records/24165365), the pedal's wave error is about 5%, with one input level set for all clips and the loudness of each clip matched.

**Weak spot.** The Mark IIC+ is only partly documented, and it differs clearly from a community model of a real one at high Drive.

**Cinder Ultimate against 19 real boosted amps.** On a riff not used for tuning, its distance from the middle of the group fell from 1.14 to about 0.5 (in spreads of the group, where the real amps themselves sit between 0.45 and 1.39).

**Against a capture of a boosted 5150, version 1.9.** The boosted 5150 was scored against a capture of a real one on two riffs it was not tuned on, next to captures of five other real amps:

| Distance from the real 5150 | Cinder | Best of five other real amps |
|---|---|---|
| Tone | 0.40 dB | 1.74 dB |
| Phase | 15 degrees | 18 degrees |
| Spectrogram, short windows | 3.5 dB | 4.1 dB |
| Pick attack | 0.5 dB | 0.9 dB |
| Roughness inside notes | 0.3 dB | 0.6 dB |

There are no listening tests yet. Several other presets use representative values where no full schematic is public. The [lab notes](docs/NOTES.md) list the method, the caveats and the ideas that failed.

## Read more

- [docs/RESEARCH.md](docs/RESEARCH.md): how high-gain amps work, how people simulate them, papers, other projects, open questions
- [docs/NOTES.md](docs/NOTES.md): every experiment and its result

## Layout

| Folder | What it holds |
|---|---|
| `engine/` | The circuit solver, every part and preset, generators and tests |
| `web/` | The page |
| `plugins/Cinder/` | Plugin source. `Engine.hpp`, `Tables.h`, `Guide.h`, `Cabs.h` and `Images.h` are generated, don't edit them |
| `render/` | Blender scripts for the artwork. `surf.py` holds the procedural metal and paint |
| `research/` | Measurement and training scripts. Many need amp recordings or captures that are not included |
| `docs/` | Research and lab notes |
| `pages/` | The website. The `gh-pages` branch holds it, with `web/` copied to `play/` |

## Build the plugin

```
git clone --recursive https://github.com/DISTRHO/DPF dpf
git -C dpf checkout b2db699be0a10fb06690313ac5e097bfb4fe5d66
mkdir -p dpf/plugins && cp -R plugins/Cinder dpf/plugins/
make -C dpf/plugins/Cinder
```

The plugins appear in `dpf/bin`. For the Mac, see [BUILD.txt](BUILD.txt) or start the `mac` workflow from the Actions tab.

| System | Status |
|---|---|
| Linux | Built, passes pluginval at level 10 |
| Windows | Cross-compiled, never run |
| Mac | Never tried |

## Change a part or preset

Edit `engine/parts.js`. You need gcc, clang with the wasm32 target, Node, and Python with numpy, scipy and soundfile.

```
cd engine
bash mk.sh                                  # engine for the page and the tests
python3 cal.py                              # match the loudness of the presets
node gen_tables.js ../plugins/Cinder        # plugin tables
python3 gen_engine.py ../plugins/Cinder     # plugin engine and cabs
g++ -O2 -I../plugins/Cinder ../plugins/Cinder/test.cpp -o /tmp/tst && /tmp/tst vectors.txt
```

The last line checks that the plugin and the page build the same circuits. It should report 0 differences.

## Licences

Third-party material in this repository:

| Files | Source | Licence |
|---|---|---|
| `web/ref_5150.wav` | The chug riff through a Helga B capture from [NAM_models](https://github.com/pelennor2170/NAM_models) | GPL v3, text in `licences/GPL-3.0.txt` |
| `web/di_chug.wav`, `di_thrash.wav`, `di_breakdown.wav`, `di_jvm.wav`, `ref_jvm.wav` | [Marshall JVM 410H Dataset](https://zenodo.org/record/7970723) by Miklánek, Wright, Välimäki and Schimmel, cut and resampled | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `engine/jvm_net.h`, `plugins/Cinder/JvmNet.h`, `research/hybrid/weights.pt` | Weights trained on the Marshall JVM 410H Dataset, as above | Trained on CC BY 4.0 material |
| `engine/p65_net.h`, `plugins/Cinder/P65Net.h`, `research/p65/weights.pt` | Weights trained on the output of 6505 captures by OutmodedElectronics, shared on [TONE3000](https://www.tone3000.com). The captures are not included | See the TONE3000 licence |
| `engine/rect_net.h`, `plugins/Cinder/RectNet.h` | Weights trained on the output of Dual Rectifier captures by vossen (northernfox), shared on [TONE3000](https://www.tone3000.com). The captures are not included | See the TONE3000 licence |
| `web/di_doom.wav`, `di_groove.wav`, `di_rhythm.wav`, `di_lead.wav`, `di_chords.wav`, `render/measuring_riff.wav` | [Guitar-TECHS](https://zenodo.org/records/14963133) by Pedroza, Taheri, Abreu, Corey and Roman, edited | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `web/c412.wav`, `v30.wav`, `v30b.wav`, `v30p.wav`, `dv77.wav`, `e606.wav` | Emerald Pack and Brutal IR Pack by Bastian Karschewski, [Jester Dyne Productions](https://jester-dyne-productions.com), resampled and trimmed | CC0 |
| `render/fonts/`, `plugins/Cinder/Font.h` | Sofia Sans Semi Condensed, UnifrakturCook | SIL OFL 1.1, text in `LICENSES.txt` |

The GPL recording is used by the page only. The plugin does not contain it. DPF (ISC) and CLAP (MIT) texts are in `LICENSES.txt`.

Cinder's own code has no licence yet, so all rights are reserved until one is added.

Amp names identify the circuits the presets are based on. Their makers have no part in this.
