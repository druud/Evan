# A22 — Reuse what the car has, buy cheaply what it lacks

[A22] Decided 2026-11-28: to cut costs, keep the donor car's parts wherever they still do the job, and buy what is missing cheaply (salvaged EV parts, mass-market parts) instead of new or special parts. Safety-relevant parts that are salvaged must pass inspection and test, and RDW must accept them.

## Keep from the donor car
| Part | Use after conversion | Note |
|---|---|---|
| Body, interior, glazing, seats, airbags, lights, body electronics | Unchanged | — |
| 12 V battery, fuse boxes, harness (body side) | Unchanged; DC-DC replaces the alternator | — |
| Instrument cluster | Fuel gauge shows charge level, rev counter shows power, via CAN emulation | Saves a new display; driver sees familiar instruments |
| Accelerator pedal (drive-by-wire), pedal box, stalks, cruise control | Unchanged; pedal signal read by the vehicle controller | — |
| Knuckles, arms, springs, dampers, subframes, anti-roll bars | Unchanged; knuckle adapter per model | Dampers retuned or replaced only if ride tests require it |
| Brake master cylinder, ABS/ESP unit, brake lines | See A23 | — |
| Power steering | Kept | Espace IV: electro-hydraulic pump (verify); A6 C7: electromechanical. Removes the EPS purchase |
| Radiator, fans, heater core, blower, HVAC box, condenser, evaporator, refrigerant lines | Unchanged; only the compressor is replaced by an electric one | — |
| Rims and tyres (16") | See A24 | — |
| Wheel-speed sensors | Kept, with a tone ring on the rotor; or motor position signals emulate the sensor signals | ESP keeps working with its own inputs |
| Fuel-tank space, exhaust tunnel, engine mounts | Battery space, cable route, battery and electronics brackets | — |
| Parking sensors, camera, infotainment | Unchanged | — |

Sale of removed parts (engine, gearbox, drive shafts, catalytic converter, starter, alternator) brings in money (the catalytic converter alone holds precious metals).

## Options (all chosen 2026-11-28)
- [A23] Keep the OEM brake hydraulics: master cylinder, vacuum booster with an electric vacuum pump (instead of an e-booster), ABS/ESP unit and lines. The annular piston of the A10 brake is sized for the same fluid volume as the OEM caliper, so the OEM master cylinder and ABS work unchanged. Regen is added on top of friction braking in proportion to pedal travel (simple parallel blending, as in early hybrids). Saves cost and much brake-approval work, because the hydraulic system stays OEM. Less smooth blending than with an e-booster.
- [A24] Bolt the OEM rims to the rotor: the rotor gets the OEM bolt pattern and centre bore (Espace IV 5×108, to verify). The OEM 16" rims and tyres stay on (cars delivered on 17" rims get 16" rims of the same model), so no new rims or tyres are needed, and nothing changes in the papers for the wheels.
- [A25] Buy non-safety electric parts salvaged from scrapped EVs: electric AC compressor, heat-pump valves, PTC heater, coolant pumps, electric vacuum pump, on-board charger, charge inlet, DC-DC. Renault Zoe and Kangoo Z.E. parts are a good fit for the Espace (same maker, similar CAN conventions). Supply depends on the scrap market. Series production may switch to new parts.
- [A26] Battery from salvaged EV modules (e.g. Zoe, Kangoo Z.E., Leaf, crashed newer EVs), tested and matched, at a fraction of the price of new modules. Capacity varies, ageing is unknown, and it is not clear whether RDW accepts the modules' original R100 certificates in a new pack → question for the RDW meeting. Mules can use them in any case.
- [A27] Base version without the optional items: thermal battery, cold store, adaptive dampers (offered as extras).
- [A28] Base version with 2 wheel motors instead of 4 (front axle), the other axle keeps its OEM brakes and hubs unchanged. Much cheaper, but halves regen and motor braking (≈0.19 g), and gives up AWD and rear torque vectoring. Precedent: Bedeo RE-100 (2 motors). 4 motors remain the main concept.
  - Superseded 2026-11-28 by A44/A45: the base version is the front e-axle only, which keeps the OEM front brakes, hubs and driveshafts (docs/analysis/A44_viability.md).
