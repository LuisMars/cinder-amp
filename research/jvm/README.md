# Matching a real JVM410H

Scripts behind version 1.8 in the [lab notes](../../docs/NOTES.md). They are kept as a record and need setting up: put `MarshallJVM410H.zip` from https://zenodo.org/record/7970723 in `data/jvm`, and build a copy of `engine/engine.c` with `test_taps.patch` as the test library.

| File | What it does |
|---|---|
| `ts.py`, `ts2.py`, `held.py` | Tone stack and pot curves, then the unseen settings |
| `pw3.py`, `pw4.py`, `pw6.py` | Power amp alone |
| `pre.py`, `prefit3.py` | Preamp search |
| `jvmtest.py` | Finished preset against the real amp |
| `feel.py`, `yard2.py` | Touch, and the scorecard on captures |

The search ran before the pot curves were in the engine, so `srv2.js` expects the 1.7 `parts.js`.
