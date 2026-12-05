# A44 — Making the design more viable

Status 2026-11-28. First-order estimates; figures from memory are marked "verify".

## Range levers (Grand Espace IV, 70 kWh, ~63 kWh usable, flat, constant speed, 0.8 kW auxiliaries)
| Step | Mass | CdA | Rolling resistance | Drive efficiency | 80 km/h | 100 km/h | 120 km/h |
|---|---|---|---|---|---|---|---|
| Current plan | 2600 kg | 0.95 m² | 0.009 | 0.90 | ~376 km | ~294 km | ~231 km |
| + aero kit (A47) | 2600 kg | 0.85 m² | 0.009 | 0.90 | ~397 km | ~315 km | ~250 km |
| + low-rolling-resistance tyres (A48) | 2600 kg | 0.85 m² | 0.007 | 0.90 | ~441 km | ~341 km | ~266 km |
| + 150 kg lighter (A49, A50) | 2450 kg | 0.85 m² | 0.007 | 0.90 | ~451 km | ~347 km | ~270 km |
| + more efficient drive (A44/A45 or A51) | 2450 kg | 0.85 m² | 0.007 | 0.92 | ~460 km | ~355 km | ~276 km |

Together about +20 % range, or the same range from a smaller, lighter, cheaper battery (~58 kWh gross for today's 100 km/h range). Tyres and aerodynamics matter most; mass matters least at constant speed (more in town, where regen recovers much of it).

## Drive: in-wheel motors versus an e-axle
An e-axle combines motor, inverter and reduction gear (with differential) in one unit on the subframe, driving the car's own driveshafts. Examples: Bosch eAxle (sold to car makers; small-volume availability to ask), and units salvaged from production EVs (e.g. Renault Zoe, Nissan Leaf, Tesla drive units, widely used in conversions). Mass class ~70–100 kg for 100–150 kW (verify per unit).

| | 4 in-wheel motors (current) | Front e-axle | Front e-axle + 2 rear in-wheel motors |
|---|---|---|---|
| Unsprung mass | +~30 kg per corner | unchanged | unchanged front, +~30 kg per rear corner |
| Front brakes | new (A10 cassette) | OEM, unchanged | OEM, unchanged |
| Approval effort | high (new brakes, wheel units) | low (usual conversion) | medium (rear only) |
| Driveshafts, front hubs | removed | kept | kept |
| AWD, torque vectoring | yes | no (FWD as OEM) | yes (rear vectoring) |
| Motor available now | no (16"/800 Nm to commission) | yes | front yes, rear to commission (lower torque: rear carries less braking and traction) |
| Front motor efficiency | direct drive at very low load when cruising | geared motor in its efficient range | geared front |
| Engine bay for battery | free | partly used by the e-axle | partly used |
| Evan's own development | wheel unit, brake, gap control | adapters, software | rear wheel unit |

Espace IV is front-wheel drive with no rear driveshafts, so rear drive can only come from in-wheel motors (or a full rear subframe swap, not considered). The A6 C7 quattro has front and rear driveshafts, so two e-axles give AWD without in-wheel motors.

## Options
- [A44] Front e-axle plus 2 rear in-wheel motors (Espace): OEM front brakes and hubs stay, unsprung mass rises only at the rear, AWD and rear torque vectoring remain; the rear wheel unit needs less torque (~400–500 Nm, verify) and less brake.
- [A45] Front e-axle only, no in-wheel motors (FWD): simplest, cheapest, available now; Evan becomes a kit conversion like others, with reuse (A22) and kit (A29) as main features.
- [A46] Keep 4 in-wheel motors (current concept).
- [A47] Aero kit: flat wheel covers on the OEM rims; underbody panels (the underfloor battery tray as flat floor); active grille shutters (the radiator is still needed for the brake resistor); ride height −20 mm (verify approval); small rear roof/side extensions. CdA 0.95 → ~0.85 (estimate).
- [A48] Low-rolling-resistance tyres (EU label A/B in 225/60 R16 with the needed load index): rolling resistance 0.009 → ~0.007.
- [A49] Further mass cuts: spare wheel → repair kit, no 3rd-row mechanisms, light battery housing (aluminium), thinner sound insulation where the engine was; ~−50–80 kg (estimate).
- [A50] Better batteries: modules with higher energy density from production EVs (e.g. BMW i3 120 Ah or VW MEB modules, verify) → pack ~170–190 Wh/kg instead of ~160–180; ~−30–60 kg at 70 kWh, or a smaller pack (~58 kWh) for today's range.
- [A51] Lighter, more efficient in-wheel motor (if A44 or A46): geared in-wheel motor (small fast motor + planetary gear) or axial-flux motor instead of direct drive; lower mass per torque, better part-load efficiency; trade-offs: gear noise, wear, packaging. Topic for the motor tender.
- [A52] Lighter, more aerodynamic donor cars as next platforms, e.g. Audi A6 C7 saloon (Cd ~0.26, verify) instead of the Avant; Mercedes E-Class W212 / BMW 5 Series F10 saloons (Cd ~0.25–0.28, verify); compact: Audi A2 (aluminium body, ~0.9–1.0 t, Cd ~0.25–0.28, verify; small, 4–5 seats).

## Decisions (2026-11-28)
- A44 chosen: front e-axle plus 2 rear in-wheel motors on the Grand Espace IV; two e-axles on the A6 quattro.
- A45 kept as base version (front e-axle only); replaces the 2-front-motor base version of A28.
- A46 dropped.
- A47, A48, A49, A50 chosen as viability measures.
- A51: geared and axial-flux motors asked as alternatives in the rear motor tender.
- A52: weight and drag become platform-selection criteria; A6 C7 saloon as variant next to the Avant.
- Consequences: rear motor ~400–500 Nm peak, unit ≤ 20 kg; front brakes, hubs and driveshafts OEM; A10 cassette rear-only; converted kerb weight ~2060–2210 kg (Espace, 70 kWh); motors alone still ~0.37 g; acceleration unchanged (power-limited).
