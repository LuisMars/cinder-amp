# Cinder

A modular heavy metal guitar amp. Every stage can be swapped: input booster, preamp valves, tone stack, power amp and speaker cab. One circuit engine in C runs in two places:

- `web/`: the page, with the engine compiled to WebAssembly
- `plugins/Cinder/`: the VST3 and CLAP plugin, built with [DPF](https://github.com/DISTRHO/DPF)

`MANUAL.txt` explains the controls and how to install the plugin.

## Layout

| Folder | What it holds |
|---|---|
| `engine/` | `engine.c` (circuit solver), `parts.js` (every part and preset), generators and tests |
| `web/` | The page. Open it through a local server |
| `plugins/Cinder/` | Plugin source. `Engine.hpp`, `Tables.h` and `Cabs.h` are generated, don't edit them |
| `render/` | Blender scripts for the amp, cab, valve and pedal artwork |
| `research/` | Measurement scripts kept for reference. They need amp captures that are not included |

## Run the page

    cd web && python3 -m http.server 8123

Then open http://localhost:8123.

## Change a part or preset

Needs gcc, clang with the wasm32 target, Node, and Python with numpy, scipy and soundfile.

    cd engine
    bash mk.sh                                  # engine for the page and the tests
    node -e 'const P=require("./parts.js");require("fs").writeFileSync("cabs.json",JSON.stringify(Object.fromEntries(P.PRESETS.map(p=>[p.name,p.cab]))))'
    python3 cal.py                              # level match the presets
    node gen_tables.js ../plugins/Cinder        # plugin tables
    python3 gen_engine.py ../plugins/Cinder     # plugin engine and cabs
    g++ -O2 -I../plugins/Cinder ../plugins/Cinder/test.cpp -o /tmp/tst && /tmp/tst vectors.txt

The last line compares the plugin's circuit tables with the page's. It should report 0 differences.

## Build the plugin

    git clone --recursive https://github.com/DISTRHO/DPF dpf
    git -C dpf checkout b2db699be0a10fb06690313ac5e097bfb4fe5d66
    cp -R plugins/Cinder dpf/plugins/ 2>/dev/null || (mkdir -p dpf/plugins && cp -R plugins/Cinder dpf/plugins/)
    make -C dpf/plugins/Cinder

The plugins appear in `dpf/bin`. `BUILD.txt` covers the Mac. The `mac` workflow builds it on GitHub, started by hand from the Actions tab.

Status: the Linux build passes pluginval at level 10. The Windows build has never been run, and the Mac build has never been tried.

## Licences

Third-party material in this repository:

| Files | Source | Licence |
|---|---|---|
| `web/di_chug.wav`, `di_doom.wav`, `di_groove.wav`, `di_thrash.wav` | [Automated-GuitarAmpModelling](https://github.com/GuitarML/Automated-GuitarAmpModelling), cut, aligned and double-tracked | GPL v3, text in `licences/GPL-3.0.txt` |
| `web/ref_5150.wav` | The chug riff through a Helga B capture from [NAM_models](https://github.com/pelennor2170/NAM_models) | GPL v3, same text |
| `web/di_chords.wav`, `di_rhythm.wav`, `di_lead.wav`, `render/measuring_riff.wav` | [Guitar-TECHS](https://zenodo.org/records/14963133) by Pedroza, Taheri, Abreu, Corey and Roman, edited | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `web/c412.wav`, `v30.wav`, `v30r.wav` | Emerald Pack and Brutal IR Pack by Bastian Karschewski, [Jester Dyne Productions](https://jester-dyne-productions.com), resampled and trimmed | CC0 |
| `render/fonts/`, `plugins/Cinder/Font.h` | Sofia Sans Semi Condensed, UnifrakturCook | SIL OFL 1.1, text in `LICENSES.txt` |

The GPL recordings are used by the page only. The plugin contains none of them. DPF (ISC) and CLAP (MIT) texts are in `LICENSES.txt`.

Cinder's own code has no licence yet, so all rights are reserved until one is added.

Amp names identify the circuits the presets are based on. Their makers have no part in this.
