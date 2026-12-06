# smartcue: a snooker training cue

A snooker cue for novices that senses its own motion and tells the hand, by a buzz in the grip, what to do next (B167).

## Contents
- [SmartCue.md](SmartCue.md): the spec; [History.md](History.md): technical decisions, newest last.
- [smartcue_paper.pdf](smartcue_paper.pdf): "SmartCue: a snooker training cue that tells the hand what to do next": three designs (SmartCue with a phone app and a club setup, SmartCue Basic without radio, a headset at eye level), an insole helper, more places for the signals and other builds, the stroke detector, haptic patterns, shot geometry, cost, prototypes and tests, and how to scan cues and players for hidden aids. LaTeX source alongside.
- [prices.md](prices.md): part prices; [prototype.md](prototype.md): bench, headset and insole prototypes, tests T1-T10.
- [firmware/](firmware/README.md): prototype firmware (B196), checked on the host by `tools/check_firmware.py`; [app/logger.html](app/logger.html): Web Bluetooth logger (B197).
- [tools/](tools/): the Python scripts that compute every number and figure (`make_*.py`; NumPy and Matplotlib, `rsvg-convert` for the butt sections); [data/](data/): the haptic pattern files.
