# Learned correction

Scripts behind version 1.9 in the [lab notes](../../docs/NOTES.md), kept as a record. They need the JVM dataset (see `../jvm`) and PyTorch.

| File | What it does |
|---|---|
| `data.py`, `train.py`, `cmpx.py` | The comparison: circuit, network, both |
| `potsweep.py` | Where the real gain pot sits at each setting |
| `pdata.py`, `ptrain.py` | Training for the version in the engine |
| `sines.py`, `ptrain2.py` | Second round, against false notes |
| `export.py` | Weights to `engine/jvm_net.h` |
| `final.py`, `rate.py`, `stress.py` | Tests of the finished engine |

`weights.pt` holds the shipped weights.
