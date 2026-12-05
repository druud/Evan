# wiper: clear windscreens with less wiping

Keeping a car windscreen clear with less wiping (A76, A79). A car with no wiper at all was the first goal; in the most promising design the car's own wiper stays.

## Contents
- [Plan.md](Plan.md): the plan of the study; [History.md](History.md): technical decisions, newest last.
- [wiper_paper.pdf](wiper_paper.pdf): "Clear glass by focused sound: ultrasound from the edges of a car windscreen": the most feasible system first, then the journey to it and a test-rig design, in the journey style of the ecar paper. Alongside: the LaTeX source; in [tools/](tools/) the Python scripts that compute every number and figure (`make_*.py`, with shared constants in `common.py`; they need NumPy 2.0 or later and Matplotlib) and a C++ core for the field model (`fieldcore.cpp`, optional); the starter-set build sheet [starter_set.md](starter_set.md) and, in [data/](data/), its delay table. The 7 by 7 layout runs with `MODEL_PANEL=7x7 MODEL_STEP=0.075`; `MODEL_F`, `MODEL_ALPHA`, `MODEL_PISTON`, `MODEL_P1` and `MODEL_PITCH` set frequency, air absorption, element radius, element pressure at 1 m and pitch (80 kHz: `MODEL_F=80e3 MODEL_ALPHA=2.6 MODEL_PISTON=2.25e-3 MODEL_PITCH=5e-3 MODEL_PANEL=14x14`).

## Experiments wanted
Two experiments need no special equipment beyond a workbench, and the results are useful data (B119):
- **Ram-air jet** (B98): two funnels at the front of the car, a hose from each to a slot along the base of the windscreen, a spray bottle or real rain, and a phone filming the glass at a few steady speeds on a quiet road, with and without the jet. How far up and out the drops go, and from which speed on, is what we would like to know.
- **Starter set** (B115, B118): a laminated pane in a tilting frame, one 256-element 40 kHz phased array, a probe microphone, a spray bottle and a high-speed camera, to test the force law with a bead on a thread, then measure how drops of each size respond to focused ultrasound and how well a camera reads it. The field model predicts the level and spot size to check against. Build sheet: [starter_set.md](starter_set.md) (B130). Mind the safety notes: the focus is far above exposure guidelines.

Both are described in [wiper_paper.pdf](wiper_paper.pdf) (sections on airflow and on the test rig). Results are welcome as an issue in this repository.

## Use of this work
For this windscreen system (B57): anyone may build, fit and sell it, as a retrofit kit or fitted in the factory, without licence fees. We hold no patents on it, will not seek any, and will not assert any patent against anyone who builds, fits, sells or uses such a system. We ask only that the design be mentioned, for example by citing the paper.
