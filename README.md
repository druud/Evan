# Evan

Electrifying existing combustion-engined passenger cars using in-wheel motors and e-axles: an electric drive axle at the front and a direct-drive motor inside each rear wheel.

The engine, gearbox, fuel system and exhaust come out. A front e-axle drives the car's own driveshafts, the car's front brakes stay, two wheel units bolt to the rear hub carriers, and the battery takes the freed space. The conversion is meant as a kit that an ordinary garage can install, reusing as much of the donor car as possible.

Status: concept study. The first concept had four in-wheel motors; it was replaced by the current layout after a viability study (A44, A46). First car: Renault Grand Espace IV (2002–2015); second: Audi A6 Avant C7 quattro (2011–2018). First market: the Netherlands.

## Contents
One folder per project: [ecar/](ecar/) (the car conversion), [wiper/](wiper/) (windscreens without wipers), [smartcue/](smartcue/) (snooker training cue). Each holds its plan or spec, its history (technical decisions, newest last) and its paper at the top, with `fig/` for figures, `tools/` for the scripts and `data/` for generated tables.
- [ecar/Plan.md](ecar/Plan.md), [ecar/History.md](ecar/History.md); [wiper/Plan.md](wiper/Plan.md), [wiper/History.md](wiper/History.md); [smartcue/SmartCue.md](smartcue/SmartCue.md), [smartcue/History.md](smartcue/History.md).
- [ecar/evan_paper.pdf](ecar/evan_paper.pdf): concept paper "Evan: electrifying passenger cars using in-wheel motors and e-axles" (LaTeX source alongside, scripts in `ecar/tools/`). Written as a journey shared by inventor, AI tool and reader: it retraces the path from the first concept with four in-wheel motors to the current layout, keeps the failed and dropped ideas, and compares both layouts wherever there are numbers.
- [wiper/wiper_paper.pdf](wiper/wiper_paper.pdf): side study "Clear glass by focused sound: ultrasound from the edges of a car windscreen" (A76, A79): the most feasible system first, then the journey to it and a test-rig design, in the same journey style. Alongside: the LaTeX source; in `wiper/tools/` the Python scripts that compute every number and figure (`make_*.py`, with shared constants in `common.py`; they need NumPy 2.0 or later and Matplotlib), a C++ core for the field model (`fieldcore.cpp`, optional), the starter-set build sheet and, in `wiper/data/`, its delay table. The 7 by 7 layout runs with `MODEL_PANEL=7x7 MODEL_STEP=0.075`; `MODEL_F`, `MODEL_ALPHA`, `MODEL_PISTON`, `MODEL_P1` and `MODEL_PITCH` set frequency, air absorption, element radius, element pressure at 1 m and pitch (80 kHz: `MODEL_F=80e3 MODEL_ALPHA=2.6 MODEL_PISTON=2.25e-3 MODEL_PITCH=5e-3 MODEL_PANEL=14x14`).
- [smartcue/smartcue_paper.pdf](smartcue/smartcue_paper.pdf): side project "SmartCue: a snooker training cue that tells the hand what to do next": three designs (SmartCue with a phone app and a club setup, SmartCue Basic without radio, a headset at eye level), the stroke detector, haptic patterns, shot geometry, cost, prototypes and tests. Alongside: the spec [SmartCue.md](smartcue/SmartCue.md), the price list, the prototype notes, the LaTeX source; in `smartcue/tools/` the Python scripts that compute every number and figure (`make_*.py`; NumPy and Matplotlib, `rsvg-convert` for the butt sections); in `smartcue/data/` the haptic pattern files.
- [ecar/fig/wheel-motor.svg](ecar/fig/wheel-motor.svg): cutaway of the rear wheel unit; sources in [ecar/tools/cutaway/](ecar/tools/cutaway/).
- [ecar/analysis/](ecar/analysis/): brake heat check (A05), reuse of donor parts (A22), conversion kit (A29), viability levers (A44).

Labels like A10 mark options and decisions; `[A10]` marks where a label is introduced. Some labels are introduced in project documents that are not published.

## Experiments wanted
Two experiments for the windscreen study need no special equipment beyond a workbench, and the results are useful data (B119):
- **Ram-air jet** (B98): two funnels at the front of the car, a hose from each to a slot along the base of the windscreen, a spray bottle or real rain, and a phone filming the glass at a few steady speeds on a quiet road, with and without the jet. How far up and out the drops go, and from which speed on, is what we would like to know.
- **Starter set** (B115, B118): a laminated pane in a tilting frame, one 256-element 40 kHz phased array, a probe microphone, a spray bottle and a high-speed camera, to test the force law with a bead on a thread, then measure how drops of each size respond to focused ultrasound and how well a camera reads it. The field model predicts the level and spot size to check against. Build sheet: [wiper/starter_set.md](wiper/starter_set.md) (B130). Mind the safety notes: the focus is far above exposure guidelines.

Both are described in [wiper/wiper_paper.pdf](wiper/wiper_paper.pdf) (sections on airflow and on the test rig). Results are welcome as an issue in this repository.

## Openness
Evan does not patent its work. Everything here is published so it can be used, improved, and cannot be claimed by others later. See [LICENSE](LICENSE): CC BY 4.0 for documents and drawings, CERN-OHL-P v2 for hardware designs, MIT for code.

For the windscreen system of wiper (B57): anyone may build, fit and sell it, as a retrofit kit or fitted in the factory, without licence fees. We hold no patents on it, will not seek any, and will not assert any patent against anyone who builds, fits, sells or uses such a system. We ask only that the design be mentioned, for example by citing the paper.

All figures are estimates from simple models or secondary sources, and the designs are concept sketches, not engineering designs.
