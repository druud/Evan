# A05 — Thermal check of the friction brake (first-order)

Model: `a05_drum_thermal.py` (lumped mass, one front wheel, 2.6 t car).

## Load cases
| Case | Value |
|---|---|
| Fade test R13-H Type-I (from memory, check text): 15 stops 120 → 60 km/h, 3 m/s², every 45 s | 1.08 MJ per stop, 0.35 MJ per front wheel, braking 5.6 s |
| Average heat to remove per front wheel during the test | ~7.8 kW |
| Single emergency stop 130 → 0 km/h at 0.8 g, motors carry 0.37 g | ~0.27 MJ friction energy per front wheel |

## Results (friction alone, no regen)
| Concept | Assumptions | Peak temperature |
|---|---|---|
| Internal drum, 4 kg, enclosed in stator bore | 90 % of heat into drum; convection 60 W/m²K + radiation (ε 0.8) over 0.06 m² to 67 °C surroundings | ~915 °C |
| Internal drum, 8 kg | same | ~800 °C |
| Static water-cooled friction face, 3 kg steel | 90 % of heat into the static face; coolant 3000 W/m²K over 0.06 m² | ~230 °C |

- An enclosed drum cannot get rid of ~8 kW: it only sheds ~1–2 kW, so the fade test heats it far beyond usable limits (and next to the windings and magnets). More drum mass does not solve it.
- A single emergency stop is fine for any concept (4 kg drum: ~+120 K).
- If regen may count in the fade test (0.31 g < 0.37 g motor limit), the friction brake hardly heats at all and the internal drum works.

## Options
- [A09] Keep the internal drum. Viable only if RDW lets regen count in the fade test (RDW agenda, A02).
- [A10] Replace the drum by an enclosed, water-cooled disc brake in the same bore: one or two rotating lined discs (splined to the rotor cover) clamped between static steel plates that sit on the stator coolant loop, by an annular hydraulic piston; spring-applied for parking. The heat goes into the static, cooled plates instead of a rotating mass. Peak ~230 °C even without regen. Clamp force at 85 mm friction radius, μ 0.4: ~32 kN with one disc, ~16 kN with two.
- [A11] Larger drum mass only: insufficient (still ~800 °C at 8 kg).

Recommendation: A10, because it passes the fade test whatever RDW decides; A09 stays the fallback if A10 does not package.

Caveats: lumped model, no flash temperatures, heat partition assumed 90/10, convection and coolant coefficients estimated. To be replaced by FEA in the feasibility phase.
