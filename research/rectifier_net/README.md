# The Dual Rectifier's network

Order: `rgen.py` and `more_material.py` make the study material, `pot_travel.py` reads the Gain pot, `power_standin.py` learns to imitate the solved power amp, `train.py` trains the correction through it, `exam_engine.py` marks it inside the real engine, `false_notes.py` and `stress.py` try to break it, `export.py` writes `engine/rect_net.h`.

`fast/wn.c` does the forward and backward pass by hand with AVX-512, one register per time step. Build it with `gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC wn.c -o wn.so`. `fast/check.py` compares it with PyTorch.

These are the scripts as they were used, with the paths changed. They need the captures, which are not included, and an engine build with extra probes, so they do not run as they are.
