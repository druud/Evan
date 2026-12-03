# Evan — retrofit electrification with e-axle and in-wheel motors (plan)

Technical plan. Drive layout (A44, decided 2026-11-28): front e-axle on the car's own driveshafts + 2 rear in-wheel motors. Labels like A10 mark options and decisions; `[A10]` marks where a label is introduced.

## Scope
- Full BEV conversion of existing vehicles. ICE, gearbox, fuel, exhaust removed; front driveshafts kept (front e-axle, A44).
- First and only platform for now: Renault (Grand) Espace IV (J81 / JK, 2002–2015), M1 passenger car, FWD, transverse engine.
  | | Espace | Grand Espace |
  |---|---|---|
  | Wheelbase | 2803 mm | 2868 mm |
  | Length | 4661 mm | 4859 mm (sources: 4856–4861) |
  | Width | 1859 mm | 1859–1860 mm |
  | Height | 1730 mm | 1750 mm (sources: 1746–1798) |
  - Grand Espace 3.5 V6 (2006): kerb weight 1790–1890 kg (sources differ), max. permissible mass 2600 kg, tyres 225/55 R17 [AD, AE, CF, AZ].
  - Seats: max. 5 (decided); 3rd-row seats removed. OE: max. 7 in sources.
  - Front MacPherson; rear suspension type to verify (sources conflict: trailing arm, torsion beam, multi-link).
  - Donors: poor reliability reputation (gearbox/engine) → cheap cars with sound bodies.
- Sources: [WP] Wikipedia "Renault Espace"; [AD] auto-data.net; [AE] autoevolution.com (via search; page blocks automated reading); [CF] carfolio.com; [AZ] autozine.co.uk.
- 2nd model (decided, after Espace): Audi A6 Avant C7 quattro (2011–2018). Figures from memory, to verify:
  - Longitudinal engine; quattro has front and rear driveshafts → front + rear e-axle (no in-wheel motors needed); removes engine, gearbox, propshaft → tunnel, fuel tank, exhaust, part of the engine bay for battery (~60–75 kWh, rough).
  - 5-link front, trapezoidal-link rear.
  - Saloon (Cd ~0.26, verify) as aerodynamic variant next to the Avant (A52).
  - Kerb ~1.8–1.9 t, converted ~2.2 t; CdA ~0.7.
  - 16" on base versions; OEM brakes kept with e-axles, so OE minimum rim size applies.
  - Estimates (70 kWh, 2.2 t, 160 kW): 0–100 ~8.3 s; ~460 / ~370 / ~290 km at 80 / 100 / 120 km/h; motors alone ~0.4 g (two e-axles, to recompute).
- Parked: VW Transporter T3–T6 (vans).
- Not targeted: > 3.5 t (torque), off-road.

## Drive layout (A44)
- Front: e-axle (motor, inverter, reduction gear, differential) on the front subframe, driving the car's own driveshafts and hubs; OEM front brakes, hubs and wheel bearings unchanged; ~100–150 kW. Sources: Bosch eAxle (ask small-volume availability) or units salvaged from production EVs (e.g. Renault Zoe, Nissan Leaf, Tesla).
- Rear: 2 in-wheel motors (Espace IV has no rear driveshafts) → AWD and rear torque vectoring.
- Base version: front e-axle only, FWD (replaces the 2-motor base version of A28).
- Precedent for rear in-wheel on a FWD vehicle: Bedeo RE-100 (2 Protean motors, rear).

## Wheel unit (rear)
- 2 × in-wheel motors, rear axle, per-wheel torque control.
- 16" wheels: 225/60 R16 (≈ same rolling diameter as OE 225/55 R17, taller sidewall for comfort); load index to suit raised mass. Front: OEM rims and hubs.
- Static centre (stator, cooling, HV/sensor/brake lines, no rotary joints) bolted to the rear hub carrier / axle end.
- Rotating outer: rotor carrier + magnets; the car's own rim bolts on (A24: OEM bolt pattern and centre bore on the rotor).
- Motor topologies in the motor tender: outer-rotor radial flux direct drive (baseline); geared in-wheel motor or axial flux (A51: lighter per Nm, better part-load efficiency); stator-mounted-PM (thermal option).
- Gap control: passive (bearing at magnet radius, or floating rotor ring + guide bearing + torsion-stiff/radially-soft coupling) + active gap correction (segmented multi-3-phase winding, 2 axial rows) + mechanical gap stop ring.
- Design for disassembly: rotor "can" (shell + outboard face) with bolted inboard cover (split joint). Undo the cover → static centre (spindle, stator, brake plates) slides out on a guide fixture that holds it against the magnets' pull → bearings, brake cassette and stator segments replaceable individually (at a central workshop; garages swap complete units, A32).
- Wheel-unit interface is own standard: knuckle flange, connectors, brake unit, rim flange, scrub radius/offset = OEM.

## Motor spec
Rear in-wheel motor (per wheel, targets; to confirm with a load-transfer and braking-share calculation):
| | Value |
|---|---|
| Peak torque | ~400–500 Nm / 10 s |
| Continuous torque | ~200 Nm |
| Peak power | ~40 kW per wheel |
| Added unsprung mass | ~+15–20 kg net per rear corner (target; unit incl. brake ≤ 20 kg) |
| Tender extras | short-term braking torque, idle losses at 80/100/130 km/h, kerb-strike resistance, segmented winding, geared/axial-flux alternatives (A51) |

Front e-axle: ~100–150 kW peak, ~2–2.5 kNm at the wheels (gear ratio ~9–10, verify per unit). System peak ~160 kW (battery path), 240 kW option.

## Braking
1. Regen: front e-axle + 2 rear in-wheel motors, front-biased per load transfer.
2. Brake resistor in the body (not in the wheels), on the DC link, liquid-cooled; heat out through the retained front radiator. Size ~50 kW continuous (was 15–20 kW): long descent with full battery, net braking after rolling/air drag: ~36 kW (10 %, 60 km/h, 2.6 t), ~51 kW (12 %, 70 km/h, 2.6 t), ~57 kW (12 %, 70 km/h, 2.9 t). Electrical path → needs working motors/inverters; friction stays the backup.
3. Winding short-circuit (fail-safe contactor) — speed-limiting drag without power.
4. Friction: front OEM disc brakes unchanged (approved for the 2600 kg max. permissible mass). Rear (A10 decided): enclosed water-cooled disc brake inside the stator bore (between spindle and stator, car side of the spider). Lined discs keyed to the rotor's inboard cover (rotating), clamped between static steel plates on the stator coolant loop; annular hydraulic piston for service, spring-applied for park; OEM master cylinder, vacuum booster (electric vacuum pump) and ABS/ESP unit kept (A23), rear piston displacement matched to the OEM rear caliper; regen blended from pedal travel and wheel state. Sized for R13-H / Type-I fade, not daily wear; designed for motor life.
   - Gains vs. ring on the inboard face: ~25–40 mm axial space freed (longer motor or easier OEM offset/scrub radius), enclosed (dirt, salt, corrosion), radius ≤ ~100 mm keeps it away from the magnets (≥ 167 mm), simple parking brake. Rear needs less torque than the earlier front design (~2.2 kNm at 0.8 g front, rear ~1 kNm, verify) → fewer discs or less clamping force.
   - Sealed cassette; comes out only with the static centre.
   - Thermal check A05 (docs/analysis/A05_drum_thermal.md): enclosed drum reaches ~800–900 °C in a friction-only fade test (front-wheel case: needs ~7.8 kW heat rejection, sheds ~1–2 kW) → options [A09] keep drum (only if regen counts) vs [A10] enclosed water-cooled disc brake (static cooled plates, ~230 °C) → A10 chosen. With A44 the cassette is rear-only, carrying the rear share (~30 %, verify) of the fade-test energy.
   - Risks: heat soak into windings during fade test (R13-H) → thermal FEA; plate-to-coolant heat path; drag of wet/dry discs. Shares bore with cables/coolant. Needs wear + temperature sensors.
   - Motors alone (front e-axle ~2.3 kNm at the wheels + 2 × ~450 Nm rear, r ≈ 0.34 m) give ~0.37 g at 2.6 t (estimate) → friction carries all braking above that.
   - Cleaning: electronics apply the friction brake about once a day.
- Repeated hard / sustained friction braking — when:
  1. Approval fade test R13-H Type-I (from memory, check text): 15 stops, ~80 % vmax (≤ 120 km/h) → half, every 45 s, ~3 m/s². At 2.6 t ~1.1 MJ per stop, ~0.35 MJ per front brake (OEM), ~5 MJ per front brake in ~11 min. Within motor range (0.31 g < ~0.37 g) → whether regen may count is the key question for the RDW.
  2. Long descent with full battery: covered by the ~50 kW resistor; without it ~20+ kW continuous into the friction brakes.
  3. Regen unavailable (cold battery, motor/inverter fault or derating, full battery at trip start): friction takes all braking, mostly light stops.
  4. Hard driving (several emergency stops, mountain roads): rare, short.
- Measures:
  - Front: OEM brakes as approved. Rear: brake-plate heat path into the stator coolant loop.
  - Motors as heaters on full-battery descents: torque-free current in the windings, heat to coolant/radiator (a few kW per motor, e-axle included, to verify); triggered by the battery's charge limit only.
  - Charge ceiling ~80–90 % when navigation shows a descent at trip start.
  - Resistor ~50 kW (see 2.).
- Magnet protection: distance, high-temp magnet grade; PCM (solid–solid, e.g. TRIS ~130 °C) only if soak FEA requires.

## Ride comfort (unsprung mass ~+15–20 kg per rear corner, front unchanged)
- Sprung mass rises (battery > removed ICE parts) → ratio partly restored.
- 16" rims, 60-profile tyres (taller sidewall).
- Dampers retuned to the lower wheel-hop frequency; preferably adaptive (electronically controlled).
- Hydraulic bushings, softer top mounts.
- Light rear wheel-unit parts (light rotor, brake discs).
- Research only: elastically mounted stator as dynamic absorber (Bridgestone concept; conflicts with gap control).
- Verify by ride tests on a mule.

## Energy storage
| Part | Decided | Later option |
|---|---|---|
| Energy pack | ~70 kWh gross (~63 usable): underfloor (fuel-tank/exhaust space) + engine bay behind crush zone; 3rd-row floor area as extra zone | ~95 kWh gross (~85 usable), needs max. permissible mass raised to ~2.8–2.9 t |
| Chemistry | NMC or LMFP preferred (mass-critical) | same |
| Power buffer | LIC ~0.3–0.4 kWh, ~150 kW, on DC link (260–450 V) | same |
| DC-DC (battery → DC link) | 60 kW | 100 kW |
| Inverter peak | 800 Nm | 800 Nm |
- Usable ≈ 90 % of gross.
- Battery market (Nov 2026, pack level; mostly third-party estimates): 2026 BEV average ~175 Wh/kg; LFP ~130–150, NMC ~170–210; BMW Neue Klasse Gen6 (cylindrical, cell-to-pack) ~190 Wh/kg (est., 597 kg / 108.7 kWh usable); NIO 150 kWh semi-solid (WeLion) ~260 Wh/kg, 575 kg (rental/limited). Semi-solid/solid-state ~290–500 Wh/kg are prototype/cell-level claims.
- Constraint: the lightest packs are cell-to-pack (no modules) → hard to reuse; our approval route needs modules (new R100-certified, or from a production EV) → expect ~160–180 Wh/kg for our own pack (modules + housing, BMS, cooling). Candidates: module-based NMC packs (e.g. Tesla Model S/X modules, common in conversions; figures to verify).
- Front crumple zone stays free of cells (R94/R12/R100).
- Energy sinks in order: buffer → battery → thermal battery (heated by the brake resistor) → resistor heat to radiator → friction.
- Thermal battery (cold climates): insulated PCM store, melt point ~55 °C, ~20–30 kg PCM (~150–250 kJ/kg latent) ≈ 1–1.5 kWh heat; ~+35 kg incl. insulation and heat exchanger. Store loses heat over hours to about a day, depending on insulation (vacuum insulation for longest hold).
  - Charged by: surplus regen and descents (resistor's coolant loop passes through the store before the radiator); grid while plugged in; heat from motors and brakes.
  - Used for: cabin heat and demisting right at start; warming the traction battery so it accepts regen and full power sooner; supporting the heat pump when it is weak (below about −10 °C).
  - Typical needs (estimates): cabin warm-up ~1–2 kWh in the first ~20 min; battery 70 kWh (~400 kg) from −10 to +15 °C ~2.8 kWh → store covers the cabin fully and the battery partly.
  - Loop in the cold: cold battery limits regen → regen energy goes into the store → store warms the battery → regen and range recover.

## Climate and thermal management
- OE Espace AC compressor is belt-driven by the engine → replaced by an electric compressor; system becomes a reversible heat pump (cabin heating and cooling).
- Cooling loops: (1) battery chiller on the refrigerant circuit (battery kept ~20–35 °C, also during DC fast charging); (2) motors, inverters, friction brakes, brake resistor on a water loop to the retained front radiator.
- Pre-conditioning (cool or heat cabin and battery) while plugged in, on a timer or from a phone app.
- Thermal battery for cold climates (see Energy storage); optional cold store (~5 °C) for hot climates.
- Range effect of AC (70 kWh, 2.6 t, CdA 0.95; earlier range figures assume 0.8 kW auxiliaries):

  | AC load | 80 km/h | 100 km/h |
  |---|---|---|
  | none | ~370 km | ~290 km |
  | 1.5 kW (typical hot day) | ~330 km | ~270 km |
  | 3 kW (very hot, full sun) | ~300 km | ~255 km |

- Hot-climate descent: resistor heat and AC condenser share the front airflow → radiator/fan sizing checked at ~40 °C ambient.

## Mass and range (estimates)
| | kg |
|---|---|
| Kerb weight Grand Espace (sources) | 1790–1890 |
| − engine, gearbox, fuel, exhaust (driveshafts kept) | ~−300 |
| + front e-axle | ~+80–100 |
| + 2 rear wheel units, net | ~+30–40 |
| + electronics, buffer, charger, thermal | ~+80 |
| + thermal battery (PCM store) | ~+35 |
| − 3rd-row seats | ~−40–50 |
| + pack 70 kWh / 95 kWh (160–190 Wh/kg) | ~+370–440 / ~+500–600 |
| Converted kerb weight | ~2060–2210 / ~2210–2410 |
- Need for 5 seats: ~375 kg occupants + ~75–125 kg luggage ≈ 450–500 kg.
- At 2600 kg max. permissible mass: payload ~390–540 kg (70 kWh) → fits at the light end, tight at the heavy end; ~190–390 kg (95 kWh) → short → raise to ~2.8–2.9 t (tyres, brakes, axle loads, approval).
- Viability measures (A47 aero kit, A48 tyres, A49 mass, A50 modules): see docs/analysis/A44_viability.md; ~+20 % range.
- Range (CdA 0.95, constant speed, flat; before A47–A50):

  | Mass | Pack | 80 km/h | 100 km/h |
  |---|---|---|---|
  | 2.2 t | 70 kWh | ~390 km | ~300 km |
  | 2.6 t | 70 kWh | ~370 km | ~290 km |
  | 2.6 t | 95 kWh | ~500 km | ~390 km |
  | 2.9 t | 95 kWh | ~475 km | ~375 km |

## Controls
- Torque control (open-diff behaviour), per-wheel reference speed for slip.
- Front torque via e-axle differential (L/R equal); yaw vectoring on rear axle; steering-angle feed-forward.
- Low-speed manoeuvring: optional turning-circle assist via rear wheels.
- Single-motor fault: fail-open, mirror-wheel torque cut (rear), redistribution to the other axle; ASIL D.
- Fail-safe winding short driven from its own supply.

## Performance (simulated)
A44 layout: front e-axle 2.3 kNm at the wheels / 150 kW + 2 rear × 450 Nm / 40 kW (same results as the earlier 4 × 800 Nm layout: power-limited above ~55 km/h); tyre radius 0.34 m; CdA 0.95; rolling resistance 0.009; drive efficiency 0.90; rotating mass +4 %.

| Mass | 160 kW: 0–60 / 0–100 km/h | 240 kW: 0–60 / 0–100 km/h |
|---|---|---|
| 2.2 t | ~4.2 / ~8.4 s | ~4.2 / ~7.2 s |
| 2.6 t | ~5.0 / ~10.0 s | ~4.9 / ~8.5 s |
| 2.9 t | ~5.5 / ~11.2 s | ~5.5 / ~9.5 s |

Option gains only above ~60 km/h (power, not torque).

## Buy vs build
Market (Nov 2026, company-claimed figures):
- Protean Pd18 (18"): 1500 Nm peak, 103 kW peak / 54 kW cont., 39 kg, integrated inverter; new generation in production 2026.
- Elaphe: performance cars, 19–23" (L1500 19": 1500 Nm peak / 650 Nm cont.; Sonic X: ~1800 Nm, ~27 kg per corner).
- Ziehl-Abegg ZAwheel: bus axle, 9000–17500 Nm (out of scope).
- No off-the-shelf 16" / 800 Nm unit found; rear needs only ~400–500 Nm.
- E-axles: Bosch eAxle (OEM supplier, ask), salvaged production-EV units (Zoe, Leaf, Tesla; common in conversions).
- Protean history: Dec 2013 deal with FAW-Volkswagen for 2 in-wheel motors in a RWD EV based on the Bora; motor "partitioned into sub-motors with individual power electronics" → same principle as our segmented winding. [GCR 2013]
- Precedent: Bedeo (owns Protean) RE-100 — 2 Protean motors on rear wheels of FWD diesel vans, diesel kept as range extender, 37 kWh, from ~£25k, developed with Stellantis (warranty kept). Same rear layout as Evan (A44); Evan differs: full BEV, front e-axle.

| Part | Buy | Build / commission |
|---|---|---|
| Front e-axle | Bosch or salvaged production-EV unit | Mounts, adapters, software |
| Rear wheel motor 16" / ~450 Nm | — | Commission via tender (≥3 suppliers) or build |
| Rear wheel motor 18" (mules) | Protean Pd18, torque-limited (18" rim/rear arch clearance to verify) | — |
| Inverter | Integrated (Pd18) or off-the-shelf SiC | — |
| Active gap correction | — | Build (own development, published openly, A20) |
| Battery | New R100-certified modules (working assumption) or modules from a production EV with R100.02 Sup 3 pack; supplier via tender; salvaged modules option (A26) | Pack (underfloor + engine bay) |
| LIC power buffer | Cells | Module + housing |
| DC-DC, brake resistor, OBC, charge inlet | Buy | — |
| Enclosed disc brake (rear) | Linings / friction discs, seals, piston parts | Discs, cooled plates, housing: own design |
| Electric vacuum pump, heat pump, e-compressor | Buy, salvaged where possible (A25) | — |
| Brake hydraulics (master cylinder, booster, ABS/ESP) | OEM kept (A23) | — |
| Power steering | OEM kept (A22) | — |
| Vehicle control / torque vectoring | Controller hardware | Build software (own development, published openly, A20) |
| Knuckle adapters, mounts, harness routing | — | Build |
| Homologation | Technical service / test house | Own test plan |

Approach: mules on Espace IV with a front e-axle and bought Pd18 at the rear → build only software, brake unit, adapters, packs → decide on own 16" rear motor after the tender.

## Reuse (A22, docs/analysis/A22_reuse.md)
- Decided: keep the donor car's parts wherever they still do the job (body electronics, instruments via CAN emulation, pedals, suspension, power steering, front brakes, hubs and driveshafts, HVAC except the compressor, radiator, wheel-speed sensors); buy missing parts cheaply (salvaged EV parts, mass-market parts); sell removed engine/gearbox/catalyst parts.
- Decided (A23–A28 all chosen): A23 (OEM brake hydraulics + vacuum pump), A24 (OEM rims on the rotor), A25 (salvaged non-safety EV parts), A26 (salvaged battery modules), A27 (base version without extras), A28 (2-motor base version; with A44 replaced by the front-e-axle-only base version).

## Kit for garages (A29, docs/analysis/A29_kit.md)
- Decided: conversion sold as a kit per model family; any general garage does most of the work (~33–53 h instead of 100–160 h).
- Bolt-on only, no welding; front e-axle on a bolt-on subframe bracket, sealed pre-tested rear wheel units, finished battery packs in transport state, pre-wired engine-bay power module; plug-in harness with OEM connectors; touch-safe HV connectors with interlock; preformed coolant hoses.
- Garage works de-energised only; HV commissioning and self-test by an HV-qualified technician; digital work instructions that also form the approval record.
- Decided (A30–A35 all chosen): A30 (mobile HV technician, pilot) → A31 (HV-qualified partner garages, series), A32 (exchange wheel units), A33 (packs always built by Evan), A34 (power module), A35 (kit dossier per model family).

## Approval (NL first)
Sources: EVcreate blogs, I&W document, trade press (Nov 2026) — confirm with RDW.
- Conversion of a registered car: RDW individual approval (individuele keuring) per car; requirements as on the application date.
- Battery: UN R100.02 Supplement 3. Since Jan 2026 alternative routes without destructive tests, e.g. modules from a production EV whose pack meets R100.02 Sup 3, applied correctly → prefer such modules.
- Working assumption (to confirm with RDW): new modules with their own R100 certificate also count.
- From 1 Jul 2027 R100.03 applies; reportedly not to conversion of older cars → Espace IV (2002–2015) and A6 C7 (2011–2018) stay on R100.02 Sup 3 (to confirm).
- Further: EMC (R10), HV cabling, isolation and marking, emergency disconnect, pack placement.
- Beyond a usual conversion: new rear brakes (R13-H), rear wheel units, raised rear unsprung mass; front axle as a usual conversion (e-axle, OEM brakes) → RDW pre-meeting early (feasibility phase).
- Ask RDW: may regenerative braking count in the R13-H Type-I fade test, or must friction pass it alone? (Front OEM brakes pass on their own; question now concerns the rear.)
- Pilot series (20–50 cars): individual approvals; national small-series approval later if volume grows.
- Kit route (A35): one kit dossier per model family, short inspection per car; HV commissioning by a NEN 9140-qualified person (to confirm).
- Ask RDW: do salvaged modules keep their R100 certificate in a new pack (A26)?

## Test cars (mules)
- Front e-axle from the start; rear: bought Protean Pd18 (18") until own 16" rear motor exists; 225/50 R18 XL (load index 99, 775 kg) ≈ OE 225/55 R17 rolling diameter (~682 vs ~679 mm).
- Fit checks: Pd18 axial depth (~125 mm, 2018 sheet) vs arch, strut and spring; scrub radius; steering lock; Pd18 brake arrangement (road use needs approval or closed track).
- Test cars are for software, drivetrain and energy management; not representative for ride comfort.
- Fallback if Pd18 does not fit at the rear: front e-axle only (base version), or earlier own 16" prototypes.

## Phases
| Phase | Months | Content |
|---|---|---|
| Feasibility | 0–4 | Platform teardown/scan (verify Espace IV rear suspension type: sources say multi-link or torsion beam; weigh a real car), e-axle sourcing (Bosch, salvaged units), rear motor tender (≥3 suppliers, independent dyno), battery tender, kit design, brake/thermal FEA, gap-control trade study, RDW pre-meeting, test-car fit check |
| System design | 3–10 | E-axle integration, rear wheel unit, storage, power unit, controls, AGC |
| Prototypes | 8–18 | Mules: front e-axle + rear Pd18, rigs |
| Validation & homologation | 16–30 | R13-H, R100, R10, R79, R14/R17, R94/R95 crash (M1) |
| Pilot | 24–36 | 20–50 cars |
| Scale | 36+ | More platforms, motor generations via interface |

## Viability (A44, docs/analysis/A44_viability.md)
- Decided 2026-11-28: A44 (front e-axle + 2 rear in-wheel motors); A47 aero kit, A48 low-rolling-resistance tyres, A49 mass cuts, A50 denser modules, A51 geared/axial-flux alternatives in the rear motor tender, A52 aerodynamic variants as platform criterion (A6 C7 saloon next to the Avant). A45 kept as base version; A46 dropped.
- Range: ~+20 % (100 km/h: ~294 → ~355 km), or the same range from ~58 kWh.

## Openness (A20, A37, A36)
- No patents of our own; everything published openly as prior art (A20).
- Licences (A37): documents, paper, drawings CC BY 4.0; hardware designs CERN-OHL-P v2; code MIT. See LICENSE.
- Design rules from a first screening of third-party patents (A36): slip control from slip against a vehicle reference speed; regen blended from pedal travel and wheel state, not from brake pressure; energy dump into coolant triggered by the battery's charge limit only; fail-safe winding short from its own supply; brake as a sealed cassette that leaves the wheel only with the static centre; for some markets (e.g. UK, US), inverters outside the motor casing.

## Figures
- docs/wheel-motor.svg — cutaway of the wheel unit (concept sketch, approx. to scale).
- docs/cutaway/ — sources of the cutaway (gen.py, template.html, export_svg.py; see its README).
- docs/paper/ — concept paper: evan_paper.tex, evan_paper.pdf, figures in fig/ (charts from make_figures.py; cutaway converted from the SVG). Chapter 3 retraces the four-motor concept and its dropped ideas (A57); motor spec, braking, mass, performance, ride comfort and controls compare both layouts (A58).

## Side study: windscreens without wipers (A76, A79)
- Second paper in this repository: docs/wiper/wiper_paper.pdf (Draft 1, 30 Nov 2026; now Draft 58); scope A79: concept study, now a candidate system, the journey to it and a test-rig design.
- Current state (Draft 50, B144, after an outside audit of Draft 49): the candidate is a low-hysteresis coating, the car's airflow (with a ram-air jet if fitted), 66 edge speakers of 7x7 elements at 40 kHz as one phased array (3234 elements), one camera at the mirror mount, an FPGA at 1-4 kHz, self-calibration by the drops, and the car's own wiper. The field model gives 171.7 dB at the focus at rated drive in linear acoustics, 165.0 dB after the estimated non-linear loss. The push on a drop now comes from the rigid-sphere scattering series (drop and image as one sphere), far weaker for small drops than the mirror law of earlier drafts: on the assumed coating (20 degrees hysteresis) steady sound unpins drops from about 1.8 mm up, bursts at the drop resonance from about 1.6 mm; a 1 mm drop needs 176 dB steady, 167.5 dB with bursts. Low-hysteresis or superhydrophobic coatings would lower the need. Draft 51 (B147, B148): a standing wave between the beams running up and down the glass moves small drops in the small-sphere (Gor'kov) model, 1 mm with 10 dB and 0.5 mm with 4 dB to spare on the 7x7 layout; stepping the phase of one group slides the pattern 1.35 mm per quarter period, a conveyor. 80 kHz saturates at about the 40 kHz focus level (164 dB). The sequence of four foci in time, with shared elements clipped at rated drive, costs 1.1-2.5 dB of mean level per focus at 300 Hz (corrected in Draft 56). Draft 52 (B151): drops follow the sliding pattern up to about 80 mm/s (0.5 mm) and 630 mm/s (1 mm) up the glass, at an assumed contact-line slip speed. Draft 53 (B153): with the air stream (50 km/h: 0.31-0.58 of pinning, up the glass) carrying up gets easier and down harder; at 80 km/h drops of 0.75 mm and more move up without sound, so at speed the conveyor runs up and out. Draft 54 (B157, B158, after an audit of Draft 53): the push now also counts the sound absorbed in the boundary layer on the drop and is given as a band, from the fundamental alone to the harmonics of the distorted wave pushing in full: a 1 mm drop needs 167-173 dB steady (was 176) and 159-165 dB with bursts, a 0.5 mm drop 175-180 dB; steady sound at 165 dB unpins drops from 1.2-1.7 mm up, bursts from 1.0-1.6 mm. The conveyor margins fall to +9 dB (1 mm) and +3 dB (0.5 mm) with the weaker side of the well and the size of the drop; it uses 1698 elements against 687, one of its groups alone is a travelling focus of 170.3 dB that puts a 1 mm drop at the threshold, its antinode deforms the drop (Weber number 6.5-13), and the re-aiming limits it to 10-25 mm/s for one spot. Draft 55 (B161): the air stream driven by the absorbed sound is named as an effect outside the model (3-7 m/s at a 1 mm drop would equal the push); a cap solver (make_cap.py) shows the sphere model fits the coatings and flatters untreated glass; four foci in turn stay ahead of four at once after the non-linear loss, by 2-5 dB. Every mode exceeds the 100 dB public exposure guideline around the car; nulls and an interlock are needed. Rig step 0 tests the force law with a bead on a thread, with pass ranges (Draft 56, B159); step 0b pushes single drops on the coated pane with the starter set. Draft 57 (B163, consistency pass): the starter-set predictions now take bursts at rated drive (mean level 6 dB below steady sound, so one focus gains only 1-2 dB: 1 mm drops move only from 20 cm and only if the harmonics push); the earlier wording assumed 6 dB of overdrive. Draft 58 (B164, B166): the absorption term on the drop is kept: the travelling-wave equations of Settnes and Bruus (arXiv v1) are half of their own general force expression for the same wave, and that expression and an energy balance give our terms; the ring-up of the elements costs a 1 mm drop about 0.4 dB at the same peak (make_drop.py).
- Findings from the models (estimates): water onto a 1.5 m² windscreen in 10 mm/h rain ~4 g/s at standstill, ~16 g/s at 100 km/h; evaporating it would take ~10–40 kW, so water must be moved, not evaporated. Air drag sheds 1 mm drops above ~60–90 km/h; small drops and standstill are the hard cases.
- Low-frequency shaking (drop resonances ~40 Hz–1 kHz) is too loud for continuous use; ultrasonic bending waves (20–40 kHz) are inaudible and cheap in power if the laminate's loss factor is ≤ 0.1, but their effect on drops is unproven; surface acoustic waves suit sensor windows rather than a whole windscreen. Surface waves above ~1.6 MHz stay in the 2 mm outer ply and avoid the interlayer, which a windscreen-camera study reports as highly attenuating at ultrasonic frequency (IUS 2019).
- A86 Focused ultrasound through the air: speakers along the edges of the glass aim 40 kHz beams that skim the outer surface and cross at a drop; A89 the energy peak is the result of three or more cooperating speakers, forming a phased array (each speaker itself a small phased array; the focus moves by changing the delays) (each needs 20 log N dB less; ~150 dB each for N = 3 on coated glass). No damping problem; limits are array level, clearing speed and exposure. A85 focusing the bonded actuators (time reversal) remains a remark. [A93] The same speakers steer nulls (anti-phase) towards cabin, pavement and other road users; [A94] no absorbers, everything active: leftover energy steered upwards and away, opposite-edge elements as active absorbers; curved glass: speakers raised d^2/2R (1.6-9.4 cm), on all four sides. FMVSS 104 read (A84). [A95] Field model (make_model.py): 34 edge speakers, R 5 m; A99 panels of 10x5 elements (was 10x3, 5.4 dB short): 159 dB focus at +0.2 dB over rated drive with the non-linear loss; spot 8.5x49.5 mm at -6 dB; nulls 25-45 dB deep on a head-sized patch with element errors, zone average not reducible. [B03] Finding the drops: cameras (forward camera, small infrared camera at a shallow angle) plus echoes of the array; light grid and surface-wave grid in the glass not chosen (B04, B05). B08 control chain: camera, wet map, sparse targets, one matrix product (physics), phase-only drive on an FPGA at a 1 kHz base rhythm; the sound unpins and herds, gravity and airflow remove; 4 foci at rated drive 150-156 dB. Push direction by speed: down and out at a standstill and in town, up and out at speed; concentrations thinned out from their edge. Self-learning controller (B09) kept for a later stage. B17: camera loop only, no microphones; drops shaking at the burst rate show where the focus is; feed-forward from outside temperature and speed. Each image compared with the previous one; correlation with the jittered burst sequence picks out the drops that respond, per focus. B19 wiper as partner (B59: nothing added to or changed on the wiper itself; its pivots only serve as mounting points); bottom row of speakers mounted slightly above the glass so the wiper passes under it; the wiper does dirt, snow, ice and cloudbursts and remains the legally required system. B22 as a kit for existing cars: the car keeps its own wiper in its normal park position; raised bottom strip, pillar and roof-edge panels, camera at the mirror mount, FPGA box on 12 V, coating; calibration drive after fitting; approval as an accessory per country. B34 bottom rail clamped under the fixed wiper pivot nuts, cowl clips between them and as the second anchor on single-wiper cars. B35 one wide-angle camera at the mirror mount, focused on the glass; a second camera only if the rig shows the bottom corners are not seen. B40 self-calibration: fitted pose per speaker and camera, plus per-element phase correction by dithering; washer spray gives drops for the first calibration. B41 per frame only row and column sums and a thumbnail (32x32 up to about 150x100) of the difference image go to the FPGA, as in TV content-recognition chips. B47 paper restructured: the most feasible system first (section 2, with the wiper as partner, the kit and where it could go first), then the journey, approval and the rig; new title "Clear glass by focused sound". B50 the camera also sees dirt, insects, snow, ice and smears (they do not respond to the bursts) and triggers washer and wiper, then checks the result; in a kit via the car's wiper control where possible, else a prompt to the driver. B53, B54 connections, all channels covered: own GPS and temperature sensor, OBD-II reading, OBD-II diagnostic commands and CAN/LIN wiper requests where allowed (signed firmware, only that request), wired at the intermittent relay or rain-sensor input, phone app over Bluetooth or Wi-Fi, and built-in on new cars. B57 use of this work: free to build, fit and sell, retrofit or factory-fitted, no licence fees; pledge never to seek or assert patents on it; mention of the design asked; statement in the paper and the README. B14 non-linear check per beam: shock parameter 0.9-3.5 at the focus, about 6 dB loss of the fundamental (152.9 instead of 158.8 dB); saturates with drive; B60 66 speakers of 5x5 every 7.5 cm: loss 4.3 dB instead of 5.9, so the lever is more elements at a lower drive each. B66 glass reflection (+6 dB on the glass): 164.9 dB linear at rated drive, 158.9 dB after the non-linear loss; horn per element (B65) only if needed. Sound blanket: the complex soundscape over the outer glass (foci, nulls, low level elsewhere). B62 66 speakers of 7x7 every 7.5 cm: 159 dB at -11.8 dB drive with 0.9 dB non-linear loss. B68 exposure: 100 dB public / 110 dB occupational at 40 kHz (IRPA 1984, ICNIRP 2024); around the car 97-118 dB, a serious open point. B70 EU: 1008/2010 repealed by 2019/2144 (98 % area A, blade assumed), Article 39 of 2018/858 for new technologies. B69 figures checked. B12 waveform: drop model (make_drop.py), bursts at the drop's resonance (about 300 Hz for 1 mm) unpin at 6-8 dB less mean level; four foci in turn instead of at once. B06 section "Feasibility today" and test steps ordered by the size of the unknown (drops under focused ultrasound first). B31 example cars: Kia/Hyundai "hidden" wipers (manuals), BMW X5 (partly), Jaguar XF (early years), Toyota Yaris (single wiper). B85 field shaping: foci plus quieting spots beside the beams (1 cm spots to about 90 dB for about 3 dB at the foci; no closed rings); limited by element errors, drop scattering and zero sum. B87 transfer table per panel on a 4 mm grid; B91 measured by drops alone, first with a hand spray bottle. B94 ram-air jet: caught air led by a duct to a slot at the base of the glass, flap opened when wet; B97 at speed vanes turn the jet outwards, to the pillars. B98 kit version: a funnel per side behind the grille, each with a 75 mm hose rising to its half of a slot in the bottom speaker rail (simplest form: no flap, no drain hole); also an experiment anyone can try now. B102 base rhythm 4 kHz (burst rates near the drop resonance; bursts at least about 0.5 ms because the elements ring up). B104, B106 lessons from medical ultrasound: the field view (propagation matrix, inverse filter, multiple foci, rib sparing as the precedent for quieting spots), stone propulsion and ARFI (push and watch), MR-guided adaptive focusing (Hadamard-coded, response only; precedent for B91), lithotripsy (strong, short, seldom), exposure as a stated budget, apodisation; GS-PAT computes 17K multi-point fields per second.
- Proposed combination: low-hysteresis coating, the car's airflow, focused ultrasound from cooperating edge speakers (bonded edge actuators as the alternative), an air blade or bursts at standstill, a surface-wave camera zone, and the car's own wiper and washer, unchanged, kept for dirt and approval.
- Next: bench rig steps 0–4 (force law with a bead, drops under focused ultrasound, the camera loop, clearing rate, exposure), then surfaces, air and rain; the EU originals, UN R43 and several sources still to read.
