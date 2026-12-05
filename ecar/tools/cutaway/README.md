# Cutaway figure sources

- `gen.py` + `template.html` → `wheel-motor.html` (the published web page).
- `export_svg.py` → `ecar/fig/wheel-motor.svg` (standalone figure).
- The paper's PDF version is converted from the SVG.

Rebuild from the repository root:

```bash
python3 ecar/tools/cutaway/gen.py
python3 ecar/tools/cutaway/export_svg.py ecar/fig/wheel-motor.svg
rsvg-convert -f pdf -o ecar/fig/wheel_motor.pdf ecar/fig/wheel-motor.svg
```
