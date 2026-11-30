# History (technical decisions)

Newest last. Labels like A10 mark options and decisions; `[A10]` marks where a label is introduced (some labels were introduced in unpublished project documents).

## 2026
- Concept: full battery-electric conversion of existing cars; engine, gearbox, driveshafts, fuel system and exhaust removed; four identical direct-drive outer-rotor motors, one in each wheel, on the car's own knuckles.
- Vans studied first (Ford Transit Mk I, VW Transporter T3–T6); Transit dropped, Transporters parked. Cars chosen instead.
- Motor peak torque capped at 800 Nm (3 s), 780 Nm (10 s), ~350 Nm continuous, 60 kW per wheel; 16" wheels with 225/60 R16 tyres.
- Wheel unit: static centre (hollow spindle, spider, stator in 2 axial rows, segmented multi-3-phase windings, water-cooled, no rotary joints); rotating can with magnets and bolted inboard cover; static centre slides out on a guide fixture.
- Air gap kept open by three layers: passive bearing arrangement, active gap correction through the segmented windings, mechanical stop ring.
- Braking hierarchy: regeneration → 50 kW liquid-cooled brake resistor in the body → fail-safe winding short-circuit → friction brake. Friction brake moved from a ring on the inboard face into the stator bore.
- First platform: Renault Grand Espace IV (2002–2015), max. 5 seats; second: Audi A6 Avant C7 quattro (2011–2018). Grand Espace III considered and dropped.
- Battery 70 kWh gross (~63 usable); 95 kWh as later option. Working assumption: new modules with their own R100 certificate count for approval.
- Thermal battery (PCM, ~55 °C) for cold climates; electric compressor turns the AC into a heat pump.
- Test cars on bought Protean Pd18 motors with 225/50 R18 XL tyres.
- Approval route: the Netherlands first, RDW individual approval.
- Concept paper and cutaway drawing published (docs/paper, docs/wheel-motor.svg).
- From 28 Nov 2026 every option or decision gets a label (A01…ZZ99).
- A05 brake heat check: an enclosed drum inside the motor would reach ~800–900 °C in a friction-only fade test. [A10] enclosed water-cooled disc brake chosen over [A09] the drum (cooled plates ~230 °C).
- [A22] Reuse: keep the donor car's parts wherever they still do the job; buy missing parts cheaply (salvaged EV parts). Chosen: [A23] OEM brake hydraulics with an electric vacuum pump, [A24] OEM rims on the rotor, [A25] salvaged non-safety EV parts, [A26] salvaged battery modules (approval to confirm), [A27] base version without extras, [A28] 2-motor base version next to the 4-motor concept.
- [A29] Conversion as a kit per model family that any general garage can install. Chosen: [A30] mobile HV technician for commissioning (pilot) → [A31] HV-qualified partner garages (series), [A32] exchange wheel units, [A33] battery packs always built centrally, [A34] pre-tested engine-bay power module, [A35] kit dossier per model family for approval.
- [A20] No patents; everything published openly as prior art. [A36] Design rules to stay clear of third-party patents (see Plan.md, Openness). [A37] Licences: CC BY 4.0 (documents), CERN-OHL-P v2 (hardware), MIT (code).
- Paper and cutaway updated to the disc brake, reuse, kit and open publication.
- A44 viability study (range levers, e-axle versus in-wheel). Chosen: [A44] front e-axle + 2 rear in-wheel motors (Espace IV); two e-axles on the A6 quattro; [A45] front e-axle only as base version (replaces A28); [A46] four in-wheel motors dropped. Viability measures chosen: [A47] aero kit, [A48] low-rolling-resistance tyres, [A49] mass cuts, [A50] denser battery modules (~+20 % range together); [A51] geared/axial-flux alternatives in the rear motor tender; [A52] lighter, more aerodynamic donor cars as platform criterion (A6 saloon variant).
- Rear wheel unit: ~400–500 Nm peak, ~40 kW, ≤ 20 kg target; front OEM brakes kept, A10 cassette rear-only. Plan, paper, cutaway and analyses updated.
- Paper rewritten as a shared journey (inventor, AI tool, reader): new chapter on the path from four in-wheel motors to the current layout, with the failed and dropped ideas [A57]; four-motor concept and current layout compared side by side wherever there are numbers [A58].
- Paper title broadened to "Evan: electrifying passenger cars using in-wheel motors and e-axles"; README and Plan updated to the journey paper.
- A63 study of a hydrogen range extender (2nd-generation Hyundai NEXO fuel cell system). [A65] No hydrogen in Evan: few filling stations and stalled hydrogen car numbers in the Netherlands, a separate approval route (UN R134), and the battery space it would take; [A64] a later hydrogen option not chosen.
- Side study on windscreens without wipers, as a second paper in this repository [A76]. Scope [A79]: concept study with actuator layout, frequencies, plate-wave estimates and a bench test-rig design (Draft 1, docs/wiper/). Findings: rain must be moved, not evaporated; coating and the car's airflow do most of the work at speed; ultrasonic bending waves are the promising but unproven helper, limited by the damping of the laminated glass; a small wiper stays for dirt and approval.
- Wiper paper Draft 2 [A80]: sources read where reachable; the windscreen interlayer is reported to attenuate ultrasound strongly, so whole-pane bending waves sit at the hard end of the model; megahertz surface waves in the outer ply avoid the interlayer and remain the route for camera zones.
- Wiper paper Draft 3: [A86] focused ultrasound through the air from speakers along the edges of the glass, with [A89] the energy peak formed by three or more cooperating speakers, added as the main ultrasonic helper; [A85] focusing bonded actuators through the glass kept as a remark (damping still limits it).
- Wiper paper Draft 4: the cooperating edge speakers (A89) described as a phased array, each speaker itself a small phased array.
- Wiper paper Draft 5 (A93): the same edge speakers steer nulls (anti-phase) towards cabin and surroundings; absorbers at the far edge; null depth measured in rig step 6.
- Wiper paper Draft 6 (A94): no absorbers, everything active; curved glass (speaker height d^2/2R); FMVSS 104 read and summarised (A84).
- Wiper paper Draft 7 (A95): field model of the focused array on a curved windscreen (make_model.py, three figures); spot, drive, null depth; speakers on all four sides, one side per push.
- Wiper paper Draft 8 (B03): section "Finding the drops" (cameras and array echoes; light and surface-wave grids in the glass compared); detection added to rig step 5; labels in the paper no longer bracketed.
- Wiper paper Draft 9 (B08): control chain from camera image to element drive (one matrix product, phase-only), FPGA at a 1 kHz base rhythm; drops unpinned and herded, gravity and airflow remove them.
- Wiper paper Draft 10: push direction by speed (down and out at a standstill, up and out at speed, as a wiper moves water side- and downward), concentrations thinned out from their edge; self-learning controller kept as a later option.
- Wiper paper Draft 11 (B17): camera loop only, no microphones; a drop in the focus shakes at the burst rate, which a 1000 frames-per-second camera sees; feed-forward from outside temperature and speed.
- Wiper paper Draft 12: each camera image compared with the previous one; correlation of the differences with the jittered burst sequence picks out the drops that respond to the sound, per focus.
- Wiper paper Draft 13 (B19): the wiper as partner, parked under the bonnet rim, passing under the bottom row of speakers mounted slightly above the glass; it handles dirt, snow, ice and cloudbursts and remains the required system.
- Wiper paper Draft 14 (B22, B34): as a kit for existing cars, keeping the car's own wiper; the bottom speaker strip on a rail clamped under the fixed wiper pivot nuts, with cowl clips between them.
- Wiper paper Draft 15 (B35, B40, B41): one camera at the mirror mount; the system calibrates itself (fitted geometry plus learned phase corrections), so exact part positions matter less; row and column sums plus a thumbnail per frame instead of full images.
- Wiper paper Draft 16 (B47): restructured to help the reader: new title "Clear glass by focused sound: ultrasound from the edges of a car windscreen", abstract and a new section 2 present the most feasible system first; the journey follows.
- Wiper paper Draft 17 (B50): the camera also recognises dirt, insects, snow, ice and smears, which do not respond to the sound, and triggers washer and wiper, checking the result; it takes over the rain sensor's role.
- Wiper paper Draft 18 (B53, B54): new subsection "Connections" covering every channel between system and car: self-contained sensors, OBD-II reading and commanding, the car's CAN/LIN network, wired inputs, a phone app, and built-in on new cars.
- Wiper paper Draft 19 (B57): "Use of this work" statement after the abstract and in the README: free to build, fit and sell, no licence fees, a pledge never to seek or assert patents on it, a mention of the design asked.
