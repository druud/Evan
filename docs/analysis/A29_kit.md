# A29 — Conversion as a kit for ordinary garages

[A29] Decided 2026-11-28: the conversion is sold as a kit per car model, so that any general garage can do most of the work. Evan develops, builds and tests the kit; the garage installs it.

## Design rules that follow
1. **Bolt-on modules only.** Every kit part bolts to existing mounting points (subframe, tank straps, engine and gearbox mounts, crash-bar bolts) or to a kit bracket that does. No welding or cutting of the body; at most drilling with a template.
2. **Pre-assembled, tested, sealed units:**
   - Front e-axle with its subframe bracket and driveshaft adapters (A44).
   - 2 rear wheel units, each with its hub-carrier adapter, filled with coolant and closed. The garage never opens a unit and never handles loose magnets.
   - Battery as finished packs (underfloor + engine bay), delivered in transport state (service disconnect removed).
   - Engine-bay "power module" (A34): DC-DC, charger, vehicle controller, capacitor buffer, brake resistor, coolant pump, electric vacuum pump, on one frame, pre-wired, pre-filled and tested.
3. **Plug-in connections:**
   - Kit harness with OEM connectors for the instrument cluster, pedal, ESP and body CAN.
   - Touch-safe HV connectors (IP2XB) with an interlock loop (HVIL), pre-terminated in the factory. The garage makes no HV terminations.
   - Preformed coolant hoses with quick couplings; refrigerant lines with standard fittings.
4. **Standard garage equipment:** lift, engine crane, AC service machine, brake bleeder, laptop. No special tools, except the HV-commissioning step (rule 6).
5. **Software instead of adjustment:** the vehicle controller is configured from the car's VIN and checks itself at the end:
   - insulation test
   - HVIL check
   - coolant pressure and flow
   - brake pressure and ABS sensor plausibility
   - motor phase and position check
   - a test drive with logging
   The results go into the approval file automatically.
6. **HV work separated:** the garage works only on de-energised parts (battery in transport state). Making the HV system live and commissioning it is done by an HV-qualified person (in NL under NEN 9140, verify the levels required).
7. **Digital work instructions:** a step-by-step app with photos, logged torque values and checklists. This doubles as the build record for RDW and for warranty.
8. **Variant control:** one kit per model family (Espace IV phase I/II, all engines), using mounting points that are the same for all engine variants (subframe rather than engine mounts where they differ). Variant-specific brackets come as small add-on sets.

## Work split (estimate per Espace IV)
| Step | Who | Hours |
|---|---|---|
| Remove engine, gearbox, exhaust, fuel tank, starter, alternator, AC compressor | Garage | 10–14 |
| Fit brackets, power module, battery packs (de-energised), harness | Garage | 10–16 |
| Fit front e-axle, refit driveshafts; fit 2 rear wheel units with adapters, connect brake lines, bleed brakes | Garage | 6–10 |
| Coolant fill and bleed, AC refill with electric compressor | Garage | 3–5 |
| HV connection, commissioning, self-test, test drive | HV-qualified technician | 3–6 |
| Inspection preparation, documents | Garage + Evan (app) | 1–2 |
| **Total** | | **~33–53 h** (specialist workshop: 100–160 h) |

## Options (all chosen 2026-11-28)
- [A30] HV commissioning by a mobile Evan technician (or one HV-qualified partner per region). The general garage does the rest. Recommended for the pilot.
- [A31] HV-qualified partner garages do everything, including commissioning. Suits series production, once enough garages are trained.
- [A32] Wheel units as exchange units: a garage swaps a complete unit, and Evan refurbishes it centrally. The guide fixture for opening units is needed only at Evan's service centre. Supports the reuse principle (A22).
- [A33] Batteries are always finished packs from Evan, including packs from salvaged modules (A26): the modules are tested, matched and built in centrally, never at the garage.
- [A34] Engine-bay power module as one pre-tested unit (rule 2).
- [A35] Approval route as a kit dossier per model family, so each converted car needs only a short inspection. The French retrofit rules (2020) approve the conversion system per vehicle type and qualify the installer; Germany has part reports (Teilegutachten) with individual approval. NL route → question for RDW.

## Logistics
- Kit per car: front e-axle (~80–100 kg), 2 rear wheel units (~2 × 20 kg), 2 battery packs (~400–450 kg in total), power module, brackets, harness, hoses: 2–3 pallets.
- Lithium-ion batteries are dangerous goods (UN3480, class 9, ADR). They need UN 38.3-tested packs and transport packaging. Salvaged modules may need a separate status for transport.
- Removed engine, gearbox and catalytic converter stay with the garage or go back through Evan for resale (A22).

## Effect
- Main gain: scaling without Evan workshops; the car is converted near its owner.
- Training: 2–3 days per partner garage; HV technician course separately.
