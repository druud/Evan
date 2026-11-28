# Cutaway figure sources

- `gen.py` + `template.html` → `wheel-motor.html` (the published web page).
- `export_svg.py` → `docs/wheel-motor.svg` (standalone figure).
- The paper's PDF version is converted from the SVG.

Rebuild from the repository root:

```bash
python3 docs/cutaway/gen.py
python3 docs/cutaway/export_svg.py docs/wheel-motor.svg
rsvg-convert -f pdf -o docs/paper/fig/wheel_motor.pdf docs/wheel-motor.svg
```
