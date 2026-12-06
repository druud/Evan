# SmartCue: a snooker training cue with haptic feedback

New project [B167], fully open: spec, paper, scripts, prices and prototype notes are all public (B195). A snooker cue for novices that senses its own motion and, through a buzz in the grip, tells the player what to do next. Through the hand it also teaches how to hold the cue and how hard to hit. It looks, weighs and balances like a normal cue; the electronics sit in the butt where a normal cue carries its lead weight. Concept sketch; numbers from [make_budget.py](tools/make_budget.py).

Background on the cue itself: Wikipedia, "Cue stick" (https://en.wikipedia.org/wiki/Cue_stick).

Three designs share the butt, the stroke detector and the haptic patterns; the paper [smartcue_paper.pdf](smartcue_paper.pdf) covers all three:

| Design | Cue | Beside the cue |
|---|---|---|
| SmartCue | IMU, two LRAs (or one axial LRA), grip pressure and touch, BLE | Phone app; headset at eye level for novices; in clubs a device per table, cue racks and a club server |
| SmartCue Basic | IMU, one LRA, no radio; pace set by rolling the cue or by taps | Nothing; optional screw-on laser rangefinder |
| Headset | | Camera and IMU at eye level, worn with a SmartCue |
| Insole helper | | Pressure insoles with a buzzer under each arch and a clip-on pod per shoe, worn with a SmartCue (B202) |

## What it teaches
The cue senses only the cue, so it coaches the cue action, not aiming or head movement. Faults in order of priority for a novice:

| # | Fault | Sensed by |
|---|---|---|
| 1 | Cue moves sideways in the delivery | Gyro yaw rate and lateral acceleration, against the line held while feathering |
| 2 | No pause at the back of the backswing | Axial speed near zero, timed |
| 3 | Jerky delivery, or slowing before the ball | Axial acceleration up to the impact spike |
| 4 | Cue raised too much | Pitch from gravity in the accelerometer |
| 5 | Short follow-through | Axial travel after impact |
| 6 | Grip too tight | Pressure strips under the grip sleeve |
| 7 | Hand too far forward or back | Touch electrodes in the hand band |
| 8 | Cue rolled off the top line | Roll from gravity in the accelerometer |
| 9 | Wrong pace for the shot | Cue speed at impact: axial acceleration integrated from the pause to the impact spike (about 0.3 s, drift negligible) |

Yaw is measured only relative to the feathering line and over about 2 s, so gyro drift does not matter and no magnetometer is needed (the brass joint would disturb one).

## Stroke phases
The firmware follows each shot as a sequence of phases, from the IMU signal along the cue axis:

| Phase | Detected by |
|---|---|
| Address | Cue still, near horizontal, after being picked up |
| Feathering | Small axial oscillations (about 1-3 Hz, a few cm); the mean heading becomes the line |
| Backswing | Steady negative axial speed |
| Pause | Axial speed below a threshold; duration timed |
| Delivery | Positive axial acceleration |
| Impact | Axial acceleration spike, several g, under 1 ms |
| Follow-through | Travel after the spike until the cue stops |
| Rest | Cue still or lifted off the line; summary given |

## Haptics: the next action [B169]
Two LRAs, as in a phone, one at each end of the hand band (about 10 cm apart), so a buzz can point forward or back. A buzz during the delivery would disturb the shot, so the cue only signals before the stroke and between phases:

| Moment | Signal | Meaning |
|---|---|---|
| Address | Hold guidance until the grip is right (see "Hold") | How to hold the cue |
| Address | The pace rhythm, about 1.5 s (see "Pace") | How hard this shot is |
| Feathering | One soft tick | Line steady and cue level: start the backswing |
| Back of the backswing | One crisp tick once the backswing is long enough for the pace and the pause long enough (0.3-0.6 s, set in the app) | Deliver now |
| Delivery | None | |
| About 0.5 s after the shot | Pattern for the one largest fault, then the pace result | What to change on the next shot |

### Hold B179
| Fault | Signal | Ends when |
|---|---|---|
| Grip too tight | Soft steady buzz in both LRAs, fading as the pressure drops | The pressure is in the band set for the player |
| Hand too far back | Pulses in the front LRA: follow the buzz | The hand is in the zone; one tick |
| Hand too far forward | Pulses in the rear LRA | The hand is in the zone; one tick |
| Cue rolled | Front and rear in turn | The top line is up |

The pressure band is taught once in the app: a relaxed hold and a tight hold, the band set between them.

### Pace B180
The target comes from the app: a level 1-5 picked by the player, or suggested from the overhead camera (distance to the pocket or the position wanted). Levels by cue speed at impact, 1.5 times apart; "right" is 80-120 % of the level's speed, level 5 is open above. Travel of a centre-hit cue ball on the cloth, sliding first, then rolling, without cushions:

| Level | Cue at impact | Cue ball | Cue ball travels | Backswing |
|---|---|---|---|---|
| 1 | 0.40 m/s | 0.54 m/s | 0.8 m | 70 mm |
| 2 | 0.60 m/s | 0.81 m/s | 1.8 m (half the table) | 105 mm |
| 3 | 0.90 m/s | 1.21 m/s | 4.0 m (about a length) | 157 mm |
| 4 | 1.35 m/s | 1.82 m/s | 9.0 m | 236 mm |
| 5 | 2.02 m/s and up | 2.72 m/s | 20 m | 300 mm |

Assumed: sliding friction 0.2, rolling deceleration 0.010 g, tip-ball restitution 0.75, SmartCue 472 g, cue ball 142 g, so the cue ball leaves at 1.35 times the cue speed; a smooth delivery of 0.35 s from the pause, so the backswing grows with the pace up to 300 mm (level 5: 0.30 s at 0.70 g). To be set from recorded strokes. Five levels 1.5 times apart are coarse for position play.

| Moment | Signal |
|---|---|
| Address | A rhythm of pulses whose rate and strength rise with the level: slow and soft for 1, quick and firm for 5 |
| Backswing | The "deliver now" tick comes at the backswing length for the level |
| After the shot | Too hard: rear LRA (hold back); too soft: front LRA (push on); right pace: both once |

### After the shot
Five stroke patterns, few enough to learn in a session; the pace result follows:

| Pattern | Meaning |
|---|---|
| One long smooth pulse | Good stroke |
| Double tap | Sideways movement in the delivery |
| Triple tap | No pause, or rushed backswing |
| Fading ramp | Slowed down before the ball: follow through |
| Rising ramp | Cue raised: get the butt down |

Modes:

| Mode | Signals |
|---|---|
| Learn | All |
| Practice | After-shot pattern and pace result only |
| Silent | None; strokes logged for the app |

The app shows each stroke (line, pause, acceleration, elevation, follow-through), trends over a session and drills such as the straight cue-ball-up-the-spots stroke and the straight blue.

## Hardware: all in the butt [B170]
The shaft is a normal ash shaft with a 9.5 mm tip, so the novice learns the real feel and deflection. A 3/4-jointed cue; the joint plays no part in the electronics.

![SmartCue butt, longitudinal section to scale](fig/smartcue_butt.svg)

Cutaway B173: [smartcue_butt.svg](fig/smartcue_butt.svg), drawn by [make_cutaway.py](tools/make_cutaway.py) from the positions and masses in make_budget.py, which also draws [smartcue_axial_butt.svg](fig/smartcue_axial_butt.svg), [basic_butt.svg](fig/basic_butt.svg) and [basic_rf_butt.svg](fig/basic_rf_butt.svg). Along the bore (16 mm, 12-232 mm): cap with USB-C and LED ring 0-12, cell 12-64, rear LRA 84-96, PCB sled 100-184, front LRA 186-198, brass slug 218-232 (23 g, solved for the plain cue's balance). Under the sleeve (60-220 mm, 1 mm silicone flush in a turned recess): the grip flex, 80-200 mm. Wall 6.8 mm at the butt end, 4.1 mm at its thinnest under the sleeve, 5.0 mm at the bottom of the bore.

| Block | Part |
|---|---|
| MCU and radio | nRF52832, Bluetooth Low Energy to the phone app |
| IMU | LSM6DSO32X: accelerometer to 32 g, gyro to 2000 deg/s; 104 Hz while idle, 3.3 kHz during a stroke |
| Haptics | Two 10 mm linear resonant actuators (LRA), as in a phone, at the ends of the hand band; a DRV2605L driver each |
| Battery | Li-ion 14500, 900 mAh, about 20 g |
| Charging | USB-C in the butt-extension socket, under a screw cap |
| Wake and sleep | Wakes on motion (IMU interrupt); sleeps after 5 min still |
| Grip | Flex circuit under the sleeve: thin-film force-sensing strips (pressure), touch electrodes along the band (hand position) |
| Robustness | PCB sled potted in foam; rubber bumper on the butt |

### Mass and balance
The bore removes 49 g of ebony; the parts and the grip flex add 55 g in place of a 25 g lead weight; the flush sleeve weighs about what its recess removes. make_budget.py solves the brass slug at the bottom of the bore for the plain cue's balance:

| Variant | Mass | Balance from the butt | Slug |
|---|---|---|---|
| Plain cue (model) | 467 g (16.5 oz) | 389 mm (15.3 in) | |
| SmartCue | 472 g | 389 mm | 23 g |
| SmartCue, ESP32-C3 | 472 g | 389 mm | 22 g |
| SmartCue, axial LRA | 473 g | 389 mm | 27 g |
| Basic | 474 g | 389 mm | 36 g |
| Basic + rangefinder | 460 g | 383 mm | none: the 22 g extension behind the butt end moves the balance 6 mm back |

### Battery life
At 90 shots per hour, 6 s of fast sampling per shot, 80 mA for one LRA at full drive, 85 % of the 800 mAh cell usable; buzz per shot counted as full-drive seconds of one LRA:

| Mode | Buzz per shot | Average current | Practice per charge |
|---|---|---|---|
| Learn (ticks, after-shot, pace rhythm, grip guidance) | 1.45 s | 4.7 mA | about 145 h |
| Practice (after-shot, pace result) | 0.5 s | 2.8 mA | about 245 h |
| Silent | 0 | 1.8 mA | about 380 h |

Asleep it draws about 6 uA, less than the cell's own self-discharge. A charge lasts months of normal practice; a smaller cell could save weight.

Per variant (Learn / Practice / Silent, hours per charge; currents assumed): SmartCue 145 / 245 / 382; with the insole pods (1.5 mA more in a stroke as their central) 139 / 226 / 339; with ESP32-C3 (B186; 5 mA idle, 25 mA in a stroke) 62 / 76 / 85; axial actuator as SmartCue; Basic 289 / 502 / 1225; Basic + rangefinder (two readings of about 1 s at 120 mA per shot) 81 / 92 / 104.

### Microcontroller: nRF52832 or ESP32-C3 B186
Both are cheap (bare chips $2.36 and $1.45 at 1000, prices.md). The ESP32-C3 has Wi-Fi besides BLE, which a club rack can use for logs and updates while the cue charges (B187); in play it draws more, so Learn drops from about 145 h to about 60 h per charge, still weeks of practice. Its 13.2 x 16.6 mm module fits the bore lengthwise (a 13.2 mm chord of the 16 mm bore leaves about 9 mm of height). A certified module keeps its radio approval; a bare chip with a chip antenna on the cue's own PCB needs a full radio certification (Parts cost). The same holds for the nRF52832. In clubs the ESP32-C3, at home either.

### One axial LRA B191
One axial actuator (a wideband LRA lengthwise in the bore, moving along the cue's axis, 10 x 32 mm assumed) replaces the two coin LRAs: driven with an asymmetric waveform (a fast stroke one way, a slow return) through a class-D amplifier (MAX98357A, I2S), as the DRV2605L cannot, it gives a felt pull forward or back, for pace ("push on", "hold back") and hand position. It avoids the open question whether a hand tells a front from a rear buzz through stiff ebony, and saves a driver. The pull is a known haptic effect not checked here; no X-axis LRA was found priced (the 10 x 10 mm VLV101040A is the stand-in). Bench test T3 in [prototype.md](prototype.md) decides.

### Cue body: wood, aluminium, carbon [B206]
The design assumes a wooden cue (ash shaft, ebony butt): the traditional build, and the hardest case for the haptics, as ebony damps a buzz most. Other bodies:

| Body | Radio | Haptics | Space and mass | Scan |
|---|---|---|---|---|
| Wood (ash, ebony butt) | Passes BLE | Damped, local | 16 mm bore; brass slug as ballast | Magnetometer, NLJD and X-ray all work |
| Aluminium | Blocks BLE: antenna in the plastic cap, a window or the sleeve | Strong, little damping, spreads along the butt: front or rear (T2) harder | Thin wall, much room | Not magnetic: magnetometer works; hides the inside from NLJD, partly from X-ray |
| Carbon | Conducts, weakens BLE: antenna in a glass-fibre section or the cap | Stiff, light, little damping: strong, spreading | Hollow tube, much room; mounts and the sleeve recess moulded in; battery and slug as ballast | Not magnetic; X-ray sees through well; may partly hide a board from the NLJD |
| Carbon and aluminium | Antenna outside the aluminium | As carbon, the aluminium spreads more | Machined aluminium insert as chassis and weight | As aluminium where the insert is |

The WPBSA rules (Rulebook May 2022, Section 1.3; unchanged by the 2024 updates) ask a cue of at least 914 mm that shows no change from the traditional tapered shape and form, with a tip at the thinner end, and do not name a material. Extensions, adaptors and other devices to aid cueing need prior approval of the governing body (Section 1.4); no rule on changing cues during a frame was found. Metal and carbon cues are rare in snooker and feel different from wood, so a training cue in them trains on a different feel. For a training body: carbon with a glass-fibre window or a plastic cap for the antenna, electronics on a moulded carrier. T2 and T10 run on the body that is built.

### Spring between butt and the rest [B207]
An axial spring between the butt (hand, electronics) and the front part (shaft, tip) can damp, amplify or reveal:
- Damp: the impact shock at the sensor drops (now clipped at 32 g), and a buzz stays in the butt. Softer buzzer mounts (B204) give the second without a spring.
- Amplify: the front part swings against the spring. If it swings forward at impact, the tip is faster than the hand, as the kick of a golf shaft: a butt slowed just before impact passes its momentum to the front, a flail. Rough numbers: 1000 N/m with 300 g in front is about 9 Hz; a sudden change of 0.7 g in the acceleration leaves the tip swinging at about +-0.12 m/s, a third of the level-1 speed. The gain depends on the timing, so the pace does too, and it rewards slowing down at the end, a fault the detector names.
- Reveal (tempo trainer, as golf's very flexible shafts): with a soft spring a jerky delivery makes the front lag and bounce, felt and seen; a sensor across the spring (displacement or force) reads the force on the front part, so jerk and slowing down are measured directly.

Costs: sideways the joint must stay stiffer than 0.1 deg of play, so only an axial spring on a guide without play, which is hard to build; during the 1 ms impact a soft spring decouples the butt, so the ball sees only the front part's mass (with 300 g the cue ball leaves at about 1.2 times the cue speed instead of 1.35), and the pace levels shift. Worse, a spring in series with the tip adds compliance: the contact lasts longer than the tip's own 1 ms or so, the tip stays on the ball while the cue moves, so side push, miscues and the effect of the hand at impact grow. A spring stiff enough to keep the contact short no longer damps, amplifies or reveals. Longer contact on purpose is also a push stroke, a foul: the tip stays on the cue ball after it has started to move, other than momentarily at the first contact, or as it reaches an object ball (WPBSA Rulebook May 2022, Section 2.19). Not for the main design, which stays a stiff cue with the feel of a real one; a drill cue if T1 shows that jerky acceleration is the main novice fault.

### Screw-on butt module [B208]
No spring (B207). The electronic butt is a module of about 250 mm (battery, board, both coin LRAs, the grip sleeve) that screws into the rest of the cue, as an extension screws into a butt, with a hard silicone or rubber ring at the joint. The thread carries the hit: a steel pin under preload and a metal shoulder. Rough numbers: the tip's contact of about 1 ms gives a tip stiffness of about 5 MN/m; a hard ring 1 mm thick over the butt's face (28 mm outside, 16 mm bore) is about 6 MN/m, so a ring alone in the load path would lengthen the contact by about 30 %; the preloaded pin is about a hundred times stiffer, so the contact is unchanged and the ring only damps rattle and the ringing after impact. A ring this hard does not keep a 170 Hz buzz in the butt; that is for the soft buzzer mounts (B204). What the module gives: one electronic butt for several fronts, swapped for charging or repair, the front part plain. Open: the joint's place against the back hand and whether players feel it; bending stiffness at the joint.

### Buzzers free of the butt [B209]
The buzzers need not shake the cue: each sits on a soft carrier in a pocket under the grip sleeve, free of the wood, and touches the hand through a small contact button at the hand position. The buzz then goes into the skin, not into the ebony: it stays local (front and rear apart without passing through the butt), needs less drive (only the button and skin move, not the cue), and leaves the motion sensor quiet. The places follow the hand zone, which the touch electrodes already sense. Open: a coin LRA is 2.7-3.5 mm thick against a 1 mm sleeve, so a pocket in the butt's surface under each button; buttons felt at rest as bumps in the grip; T2 on the free mounts.

### A cue without a buzzer [B210]
The cue senses; something else buzzes: the inlay sole (B205) or the insole helper (B202) on the feet, or the phone's sound. The cue then has no LRA and no driver, no magnet, and draws as in Silent: about 382 h per charge, 339 h as central to two pods. SmartCue without a buzzer: $124 for one, $35 at 1000 (make_cost.py), $8 less than with two LRAs at 1000; with the ERM inlay sole $34 more. Costs: the hand signals (grip, hand zone, roll) lose their natural place, a buzz under the foot for the hand is a mapping to learn; the deliver tick goes over BLE, about 10-20 ms late at the 7.5 ms interval (to check, T6); the cue works only with the second device. Basic keeps its LRA: without radio it has no other output.

### Rotating off-round ring [B211]
A ring at the hand position, slightly off-round, turned by a small gear motor in the bore: the lobe rolls under the skin. It adds what a buzz lacks: direction by the sense of rotation (roll back this way, left or right), rate by its speed (a pace rhythm without pulses to count), strength by the lobe's height or the pressure, and a low rumble of a few to tens of Hz besides the LRA's 170 Hz. The motor's reaction turns the cue body under the gripping hand, which rolls the cue off its top line; two rings turning opposite ways cancel the torque and shear the hand apart or together, for forward and back. A tight grip stalls the ring, which itself tells a tight grip; the motor needs torque to spare. Inside the bore instead, an off-round ring is a large ERM: a low shake of the whole cue, seen by the motion sensor, used between phases only. Open: seals against chalk and sweat, wear, noise, a lobe that parks at a fixed place, and the motor's magnet for the scan.

Under the sleeve: the sleeve stays, the ring rolls inside it, and the lobe travels around the butt under a still skin. Energy, rough and assumed: a ring sliding against the gripping hand (5-20 N, skin friction) at 1 rev/s takes 0.5-2 W at the shaft, far more than an LRA at full drive (about 0.3 W); rolling under the sleeve loses only the hysteresis of sleeve and hand: grip 10-30 kPa on a lobe contact of 10 x 30 mm, 3-9 N, a lobe of 0.3 mm, about 20 % lost per pass, 0.4 mJ, about 2 mW at 5 rev/s. The motor dominates: a 6 mm gear motor near no load draws roughly 15-40 mA, 50-150 mW, half an LRA at full drive; signals of about 1 s make the energy per signal about that of a buzz. Only the rolling resistance reacts on the cue, so it does not roll and one ring suffices. Taken only if T7 confirms it needs no more energy than the buzzers.

## The grip: clearly a training cue [B171]
A snooker cue has a bare wooden butt, so any sleeve already marks this one out:

| Feature | What |
|---|---|
| Sleeve | High-contrast silicone, signal yellow with black markings, 60-220 mm, 1 mm thick, flush in a recess turned into the butt |
| Hand band | A "hold here" zone (80-200 mm from the butt) with finger marks, over the touch electrodes and between the two LRAs |
| Top line | A stripe along the top, aligned with the IMU axes: keeps the cue from rolling and gives the sensor its reference |
| Lettering | "SmartCue - TRAINING" along the butt |
| LED ring | At the butt cap: battery, connection, mode |

Not for competition; the marking makes that clear at a glance.

## Cameras and screen B175
The cue keeps its IMU and haptics. Sensors in the cue see little: the butt and joint are 1.0-1.2 m from the cue ball, behind the bridge hand, where the ball spans under 3 deg. Cameras beside the table see what the cue cannot: aim, ball positions, tip contact point, head, stance and the result.

| Camera | Where | Sees |
|---|---|---|
| Front (first) | A phone on a small stand at the far end of the table, on the line of the shot, facing the player | Tip contact point on the cue ball, cue line against the aim line, head still or not, sighting |
| Side (option) | A phone beside the player, level with the cue | Cue elevation, elbow, follow-through, stance |
| Overhead (option) | A camera above the table | Layout, cue line, pot or miss, cue-ball path and where it stops |

Timing: the cue sends its stroke phases over BLE with its own clock; the app lines them up with the video by the impact spike, checked by the click of the impact in the phone's microphone.

Screen: the phone or tablet app shows the diagrams, cast to a TV where there is one:

| Diagram | From |
|---|---|
| Top view of the table: shot line, cue-ball path | Overhead camera, or front camera and the pot result |
| Stroke plot: axial speed over time, sideways deviation, pause | Cue |
| Ball diagram: where the tip struck | Front camera |
| Clip of the shot with the phases marked | Cameras and cue |
| The next correction, beside its haptic pattern | Cue and cameras |
| Drills and trends over a session | All |

Video stays on the device.

## SmartCue Basic [B188]
No radio, no cameras, no app: the same butt with an IMU, one coin LRA, an STM32L0-class MCU, the LED ring and USB-C. It coaches one shot at a time, a cue ball to hit and one object ball to pot: straight delivery along the line chosen while feathering, at the pace the shot needs.

| Moment | Signal |
|---|---|
| Address | Roll warning (one swell) until the top line is up; the pace rhythm for the chosen level |
| Feathering | Soft tick: line steady, cue level |
| Back of the backswing | "Deliver now" tick at the backswing for the level, after the pause |
| After the shot | Stroke pattern, then the pace result (tick right, heavy buzz too hard, four taps too soft) |
| Two taps on the butt with the palm | Missed (nothing: potted); the cue counts pots per stroke fault |

Pace: rolling the cue at address, the top line as pointer, 30 deg per level 1-5, a tick per step and the level on the LED ring; or B189 by taps on the butt, one to five, the same ticks back. Both are in the firmware; the player uses either. Over USB-C the cue shows as a small drive with a CSV log of strokes. No radio: EMC testing only, no radio approval.

### Laser rangefinder for Basic [B190]
A narrow-beam laser rangefinder points out of the butt end before the shot: the player, over the cue ball, points the butt at the object ball, then at the pocket; the gyro gives the angle between, so the cue knows both distances and the cut angle. From them it sets the pace level itself and signals the contact thickness (1 full to 5 thin). The smallest module found is 49 x 25 x 13 mm (JRT 40 m, 635 nm, under 1 mW, class 2): too wide for the bore, so it is a screw-on extension in the butt-extension socket, 56 mm long, about 22 g, which moves the balance 6 mm back. Class 2 at waist height across a hall: point it down at the table only. The aim check is out: make_geometry.py gives 1-5 deg of error (the hand 4 cm off the cue ball, gyro drift) against the 0.01-0.24 deg a pot allows. Distances to 0.3 %: good for pace.

## Shot geometry
[make_geometry.py](tools/make_geometry.py): how precisely the cue must be aimed to pot (object-ball centre within 20 mm of the pocket line, assumed), and the cue speed a shot needs (object ball rolling 0.3 m past the pocket, both balls sliding before they roll): 0.65-2.04 m/s, mostly levels 3 and 4, long thin cuts level 5.

| Cue ball to object ball | Object ball to pocket | Cut 0 deg | Cut 30 deg | Cut 60 deg |
|---|---|---|---|---|
| 0.5 m | 0.5 m | 0.24 deg, level 2 | 0.21 deg, 3 | 0.12 deg, 4 |
| 1.0 m | 1.0 m | 0.06 deg, 3 | 0.05 deg, 3 | 0.03 deg, 4 |
| 2.0 m | 2.0 m | 0.02 deg, 4 | 0.01 deg, 4 | 0.01 deg, 5 |

A check of the aim needs better than these: the rangefinder's 1-5 deg is far off, the headset's 0.22-0.26 deg (ball centres to 1 px of a 70 deg, 1000 px camera, seen from eyes 0.35 m above the balls, so larger in depth; cue line to 0.2 deg; assumed) only catches gross errors. Aim stays the player's; the cue makes the delivery follow the aim, but its sideways threshold of 0.1 deg is within the tolerance only of short shots, about 0.5 m (7 of the 27 shots in the script).

## Headset [B193]
A camera and an IMU at the bridge of the nose, on a headband or glasses frame, worn with a SmartCue; the phone in a pocket does the image work, or the headset does it on board. It replaces the table camera for novices: it belongs to the player, not the table.

| Sees | How |
|---|---|
| Shot geometry: distances, cut angle, the pace level | Ball size: 52.5 mm spans 43 px at 1 m (2.3 % of distance per pixel); cushions and pockets fix the table |
| Gross aim errors on short shots | Cue line against the ghost-ball line in one image (0.22 deg) |
| Head still or not | Its IMU |
| Sighting | Whether the cue runs under the dominant eye |

Not seen: elbow and stance from the side (the cue's IMU covers the elbow's effect on the line). Feedback stays on the cue; a few spoken words through an open earpiece between shots at most. Power (400 mAh, assumed): streaming video over Wi-Fi to the phone about 0.7 W, 1.8 h; detecting on the headset and sending results about 0.35 W, 3.6 h. Privacy: video processed on the device, none stored, a visible "camera on" light.

## Clubs: many tables, many novices [B187]
- In play the cue stays on BLE: a few hundred bytes per shot; Wi-Fi in the cue would cost several times the battery.
- Each table has a device (a tablet, a small ESP32 box with the overhead camera, or B192 a second-hand iPhone 14 Pro, about $285-485 refurbished, whose LiDAR fixes the table's plane and height for the overhead view) and a numbered cue rack: a cue from table 3's rack connects to table 3's device, no pairing by players.
- Players log in by a QR code on the table device; the cue does not know who holds it.
- A club server: a coach's view of all tables, each player's progress, pooled cues.
- Wi-Fi in the cue only while it charges in the rack (ESP32-C3, B186): logs and firmware updates, no battery cost in play.
- Novices with a headset (B193) need no table camera; the overhead camera stays for clubs that want the layout and results.

## Parts cost [B185]
[make_cost.py](tools/make_cost.py) from [prices.md](prices.md) (search excerpts of distributor pages, 2026-12-05, not live reads; check before ordering). Electronics and fittings, without the cue blank (estimate $60 for one, $30 at 1000):

| Design | One unit | Per unit at 1000 | Estimated share at 1000 |
|---|---|---|---|
| SmartCue | $144 | $43 | 30 % |
| SmartCue, ESP32-C3 | $144 | $42 | 30 % |
| SmartCue, axial actuator | $132 | $39 | 35 % |
| SmartCue, no buzzer (B210) | $124 | $35 | 37 % |
| SmartCue, places (B204) | $159 | $50 | 27 % |
| Basic | $91 | $23 | 44 % |
| Basic + rangefinder | $168 | $68 | 81 % |
| Insole helper, pair | $146 | $36 | 58 % |
| Insole helper, places, pair (B204) | $219 | $64 | 35 % |
| Inlay sole, LRA, pair (B205) | $193 | $60 | 31 % |
| Inlay sole, ERM, pair (B205) | $124 | $34 | 55 % |
| Headset, streaming | $60 | $24 | 79 % |
| Headset prototype | $33 | $24 | 34 % |
| Headset, on-device detection | $76 | $40 | 47 % |

The LRAs cost more than guessed: $2.80-3.83 each at 1000. The rangefinder module is priced only as a 100 m part ($62.50 for one); no 40 m price was found, and its price at 1000 is an estimate.

One-off costs before the first unit sells, all estimates: radio certification for a design with its own antenna (FCC part 15C, EU RED) about $25k; EMC about $5k; the Li-ion cell's tests (IEC 62133-2, UN 38.3) about $8k; the rangefinder's laser classification (IEC 60825-1 class 2, FDA/CDRH report) about $4k. Over the first 1000 units: about $38 per unit for the radio designs, $13-17 for Basic. A certified radio module saves most of the radio part.

## Prototypes [B184] [B194]
[prototype.md](prototype.md): a bench prototype on a cheap cue (XIAO ESP32S3, LSM6DSO32 on SPI, two DRV2605L on the two I2C buses, two coin LRAs and a wideband LRA, FSR strips) and a headset prototype (XIAO ESP32S3 Sense on a headband, synced by the impact click), about $160 together, $250 with the insoles, with tests T1-T9: real strokes and taps, front or rear, axial pull, grip pressure, shot geometry, sync, currents, insole, magnets. Prototype firmware (B196): [firmware/](firmware/README.md); logger page (B197): [app/logger.html](app/logger.html).

## Insole helper [B202]
The cue must stay silent during the delivery, and it senses only itself. A pair of insoles covers both gaps: a buzz under the foot is out of the way of the stroke, and the feet carry what the cue cannot see: the stance, the weight on each foot, body movement on the shot and getting up early.

| Part | What |
|---|---|
| Insole | Thin flex sheet with four pressure zones (heel, ball inner, ball outer, toe) and a 10 mm coin LRA in a pocket under the arch, where the foot carries little load. The sole is less sensitive to vibration than the fingertips (Kennedy and Inglis 2002), and an insole may touch the arch poorly in some shoes: whether the buzz is felt, and left told from right, is the first part of T8 |
| Pod | Clipped to the outside of the shoe's heel counter, cable to the insole: nRF52832, DRV2605L, 150 mAh LiPo, USB-C, LED; signal yellow with "SmartCue - TRAINING", about 12 g |
| Link | The cue is the Bluetooth central for both pods, at the shortest interval (7.5 ms) during a shot; the phone gets everything from the cue |
| Sampling | Pressure at 10 Hz while idle, 50 Hz from address to rest |

What the insoles add ([make_insole.py](tools/make_insole.py); 80 kg player, assumptions in the script):

| Fault | Sensed by | Numbers |
|---|---|---|
| Stance out of balance | Share of load on each foot, heel against ball, at address; band taught once in the app with a coach | Load per zone to 1 % of full scale |
| Moved on the shot | Centre of pressure from the pause to 0.3 s after impact, windows of 0.2 s | Noise 4.4 mm rms per foot per sample, still-stance sway about 5 mm rms; "moved" from 20 mm: 76 % of shifts of 15-40 mm named, 1.2 % false |
| Got up early | Load on the four zones of both feet in the 0.5 s after impact: rising lifts the upper body, and the feet feel it | Head rising 0.05 m: 0.7-5.7 % of body weight, 0.15 m: 2.1-17 %; threshold 2.5 %: 76 % named, 0.6 % false |

Monte Carlo over 20000 shots. Assumed, without a source: the rise takes 0.4-0.8 s and the upper body's centre of mass follows 0.3-0.6 of the head's rise; the four zones carry 80 % of the load, the share changing 0.3 % per mm of shift; FSR creep 3 % per s, its rate measured in the pause and taken out, leaving 30 %. Slow, small rises go unnamed. A force plate in T8 settles these.

Signals, one LRA under each arch ([haptic_insole.csv](data/haptic_insole.csv)); the left and right feet give direction, as front and rear do on the cue:

| Pattern | When | Shape |
|---|---|---|
| stance set | Address, load in the band | Tick 30 ms, both feet |
| load left, load right | Address, load out of the band: follow the buzz | Three taps of 40 ms every 200 ms, one foot |
| stay down | During the follow-through, as soon as the load shows a rise | 300 ms, full drive, both feet |
| moved | After the shot | Two taps of 60 ms, 100 ms apart, both feet |
| still | After the shot, no movement | One smooth swell of 400 ms |

"Stay down" is the one signal given during the stroke, after impact. It tells the player while they are getting up, which neither the cue nor the after-shot patterns can do. Whether a buzz under the foot in the follow-through disturbs the shot is test T8 (strokes with and without, the same players). The patterns pass the checks of make_haptics.py; Learn mode drives about 0.41 s per shot over both feet; a pod lasts about 83 h per charge in Learn, 113 h in Silent; the cue as their central drops from 145 to 139 h in Learn. The insoles work with the radio versions of SmartCue; Basic has no link. A player can wear the insoles without the cue's other signals, or the cue without the insoles.

## More buzzers: places and dimensions [B204]
Two coin LRAs give one direction, front or rear. More actuators, at more places, give a signal several dimensions, so a fault can say which way to correct. One rule for all: follow the buzz (as for the hand zone in Hold): the buzz is where the cue, hand or weight should go.

| Dimension | On the cue | On the feet |
|---|---|---|
| Up-down | Top and bottom patch | Stay down: both arches |
| Left-right | Left and right patch | Left or right foot; on one foot, big toe (inside) or little toe (outside) |
| Front-back | Front and rear LRA | Toes or heel |
| Strong-weak | Amplitude: three steps, 1.5 times apart, by the size of the fault | The same |
| Rhythm | Pulse count and rate, as now | The same |

Places:
- Cue: four thin piezo patches in the grip sleeve, at the skin, at 90 deg around the butt under the back hand (top, bottom, left, right); the two coin LRAs stay in the bore for front and rear. Piezo: rise under 1 ms, no magnet, under 1 mm thick; frequency as a further dimension if T10 shows it is felt apart.
- Feet, per foot: three toe pads (big toe, toes 2-4 as one, little toe: touches on the big and little toe are mostly placed right, those on the middle three often on a neighbour, for light touch on both the sole and top of the toes; Manser-Smith, Tamè and Longo, "Tactile confusions of the fingers and toes", J. Exp. Psychol. Hum. Percept. Perform. 44 (2018) 1727-1738; for vibration under load it is T10), a heel pad, and the arch LRA of the insole helper. Pads under the toe tips and the back of the heel, where the load is lowest in the stance; whether a loaded pad is still felt is for T10. The toe zone of the insole splits into the same three, so the sensing matches the signals.

What it says:

| Signal | Now | With B204 |
|---|---|---|
| Sideways | Double tap | Double tap on the side to correct to |
| Cue raised | Rising ramp | Rising ramp on the bottom patch |
| Cue rolled | Front and rear in turn | Around the butt in the direction to roll back |
| Stance: weight forward or back | Not given | Heel or toes, both feet |
| Stance: weight inside or outside | Not given | Little toe or big toe |
| Moved on the shot | Two taps, both feet | Two taps at the place the weight should go back to; strength by the size of the shift |
| Stay down | Arches, 300 ms | The same |

Mounts: each buzzer on a soft elastomer mount, softer than the present pad, so its buzz stays local and front and rear are told apart better; the same for the coin LRAs of the present design (T2 with two pad hardnesses).

Numbers ([make_places.py](tools/make_places.py); patterns in [haptic_places_cue.csv](data/haptic_places_cue.csv) and [haptic_places_feet.csv](data/haptic_places_feet.csv)): all patterns pass the checks of make_haptics.py, with the order in which the places start counted as a feature, so a roll clockwise and one anticlockwise differ (whether a hand tells the direction of travel is for T10); three strengths 1.5 times apart pass; every pattern of the feet uses at most one place per foot at a time, so the inlay sole's switch suffices. Cue: Learn drive 1.10 s on the LRAs (grip 0.5 s and pace rhythm 0.19 s included) and 0.13 s on the patches; a patch, assumed 15 nF driven at 100 V peak to peak and 200 Hz with 60 % efficiency, draws about 14 mA, so about 169 h per charge against 155 h for two LRAs alone (the patches take over some LRA signals). Feet: Learn drive 1.04 s over both feet for the insole with places, 59 h per pod charge (150 mAh); 0.60 s for the cue's signals on the inlay sole. Cost: SmartCue with places $159 for one, $50 at 1000 (four DRV2667 drivers and four 15 mm piezo discs, 7BB-15-6); insole helper with places, pair, $219 and $64 (five LRAs and seven zones per foot).

Hardware, open: a piezo driver per patch, or one boost converter (about 100-200 V peak to peak) with a switch per patch; the patches insulated under the sleeve; a ceramic disc cracks under grip load, so a flexible piezo (macro-fibre composite) or a disc on a carrier. The insole pod drives five actuators instead of one and reads seven zones instead of four: a wider cable, a larger pod. Parts, prices, mass and current to be added to the scripts.

Test T10 (blind, standing in shoes for the feet): which place, from the four cue patches and two LRAs, 40 trials per player; which of the five places per foot; three strengths told apart. Pass at 80 %, or the places that are confused are merged.

A piezo has no magnet: a hidden piezo aid escapes the magnetometer (Integrity). SmartCue lists its patches in its manual.

### Simple inlay sole [B205]
A stock foam or cork inlay sole with five cut-outs per foot (big toe, toes 2-4, little toe, arch, heel), a buzzer in each, a flat cable to a rigid shell in the heel that holds the battery and the board: nothing outside the shoe. No pressure zones, no piezo, no high voltage. It shows on the feet what the cue senses: pace rhythm and pace result (toes: push on, heel: hold back), sideways with its side (big or little toe), raised, roll, hand zone, the deliver tick. That keeps the grip quiet, and allows a cue with no buzzer in the hand. It cannot give what the feet sense (stance, moved on the shot, stay down): that stays with the insole helper (B202).

| | LRA | ERM |
|---|---|---|
| Buzzer | 10 mm coin LRA, five per foot | 10 mm coin ERM motor, five per foot |
| Drive | One DRV2605L and an 8:1 analog switch (TMUX1108) per foot: one buzzer at a time | One MOSFET per buzzer, PWM from the MCU |
| Pair, one unit / per unit at 1000 / estimated share | $193 / $60 / 31 % | $124 / $34 / 55 % |
| Feel | Crisp, short pulses (rise about 10 ms with overdrive) | Slower start and stop (tens of ms), stronger buzz per mA |

Prices from [make_cost.py](tools/make_cost.py); certification as for the radio designs. The switch's continuous current is 150 mA per the datasheet, but TI's product page lists 30 mA: check before passing an 80 mA LRA through it. Heel shell, per foot: a flat 300 mAh LiPo (402535, 4 x 25 x 35 mm), the board and the charger, in a rigid case about 6-7 mm thick (assumed) set into the heel of the sole, so the heel buzzer moves to the back edge of the heel. The case carries the heel's load (well over body weight in walking) and keeps it off the pouch cell, which must not be pressed. Charging by USB-C at the back edge, the sole lifted out, or by contacts on the case. The heel needs a removable insole with room for 6-7 mm, or a shoe with a cavity in the heel. Under the foot the body and the floor damp the radio: the link to the cue is for T7 and T10. Per foot, assumed 0.5 mA idle and 1.5 mA in a shot, with the cue's full Learn drive (1.30 s) split over both feet: about 131 h per charge, 392 h in Silent ([make_insole.py](tools/make_insole.py)); with the ticks, after-shot and pace patterns of make_places.py (0.60 s) about 204 h. The insole helper (B202) can move its pod into the heel the same way. Whether the places are told apart is T10, as for B204.

## Integrity: scanning cues and players [B201]
A cue that senses the stroke and buzzes in the hand is a coaching aid in practice and a cheating aid in a match. Anyone can copy the design without the yellow sleeve: a plain-looking cue with the electronics of Basic has no radio, matches a plain cue in mass and balance (Mass and balance), and stays still in the rack. A scan must therefore find it without its help. A worn helper adds a second route: a buzz in a shoe or on the wrist, or a camera in glasses or behind a clothing button, fed by a phone or by an accomplice. The shoe is the classic one: Thorp and Shannon built a wearable roulette computer in 1961; in the late 1970s the Eudaemons hid one in a shoe, worked by toe switches, its signals given by solenoids against the body (Bass, "The Eudaemonic Pie", 1985). A buzz there is out of sight and away from the cue.

A cheat builds as concealed as feasible, and every worn item has haptic quality: glasses, rings, watches, clothing, shoes. The scan therefore does not look for a type of device; it looks for the parts no aid can do without, on the cue and anywhere on the body, and the rule at the table is simple: no electronics on the player, apart from declared medical devices. A hearing aid that streams Bluetooth audio is a ready covert channel: it is declared by model and paired only with the player's own phone, which stays away from the table.

What any such aid cannot hide, and what finds it:

| Part | Gives away | Found by |
|---|---|---|
| Actuator (LRA, ERM motor) | A permanent NdFeB magnet: a static field of hundreds of uT at the butt's surface | A phone magnetometer swept along the cue |
| Battery | A dense block; a steel can (14500 cell) | X-ray; weak magnetic signature of the can |
| Circuit board | Semiconductor junctions; copper and solder | Non-linear junction detector (NLJD); X-ray; metal detector at close range |
| Radio (if fitted) | Bluetooth advertising, Wi-Fi, sub-GHz bursts | Radio scan at the table during play |
| Bore | A hollow butt behind the joint, a plug at the end | X-ray; tap tone against a plain cue of the same model |
| Camera (worn) | A lens: in glasses, headwear, or a clothing button | Lens finder (a ring of red LEDs; a lens glints back); visual check; NLJD over clothing items |
| Earpiece | Bone-conduction or in-ear part | Visual check; metal detector wand |
| Any worn buzzer (ring, watch, glasses, clothing, shoe) | Actuator magnet, battery and board | Magnetometer and metal detector wand over the shoes; shoes off and NLJD at the top level |

[make_scan.py](tools/make_scan.py) puts numbers on the cheapest check. A coin LRA's magnet (6 x 1 mm, NdFeB, assumed) gives 180-350 uT at a phone held 5-10 mm off the butt, 4-7 times Earth's field; an axial actuator (8 x 3 mm assumed) 950-1900 uT; a coin vibration motor 120-240 uT. With 0.5 uT of sensor noise a change of 5 uT is a find, so the magnet shows up to 70-140 mm away: one slow sweep along the butt finds it. These are bare magnets: the steel yoke and can of a real actuator close part of the flux, so its field outside is lower (T9 measures it). Turning the phone by 6 deg in Earth's field also changes a component by 5 uT, so the sweep holds the phone square to the cue or reads the total field. A plain cue gives nothing there: ebony, ash, brass and lead are not magnetic. A steel joint pin can give a weak signal at the joint only, and a steel weight bolt at the butt end; both are known positions and are checked against a plain cue of the same model. A piezo actuator has no magnet and escapes this check; the X-ray or the NLJD finds it.

Levels of scan:

| Level | Cue | Player | Cost |
|---|---|---|---|
| 1 Club and league | Magnetometer sweep with a phone (a free compass or sensor app); mass and balance against the player's declared cue; shake and listen for rattle | Phones away from the table; visual check of glasses and ears | Nothing |
| 2 Event | Level 1, plus a handheld metal detector along the cue | Handheld metal detector wand over wrists, chest and shoes; magnetometer over the shoes; lens finder over buttons and glasses; radio scan at the table during play (Bluetooth, Wi-Fi, sub-GHz) | A wand and a radio scanner, a few hundred euros |
| 3 High stakes | Level 2, plus an NLJD and a portable X-ray of each cue, before the match and at random; sealed cue cases between sessions | Level 2, plus an NLJD over bags, cue cases, jackets and shoes taken off; no X-ray of people | NLJD and X-ray hire with a licensed X-ray operator, thousands of euros |

Limits:
- Medical devices (hearing aids, insulin pumps, pacemakers, neurostimulators) are declared before the match and checked by sight or by a medical note; no wand, NLJD or phone is held over the device itself.
- A radio scan finds only what transmits; a receiver of an accomplice's signal is passive except in a Bluetooth connection, where both sides transmit. Basic has no radio at all.
- The magnetometer check is a screen: a find leads to the X-ray, a pass does not rule out a piezo actuator, a magnet shielded with steel or mu-metal, or two opposed magnets (field falling with the fourth power of distance).
- Scanning a player's body stays with the metal detector wand, the NLJD over carried items, and a visual check: no X-ray of people.

What SmartCue itself does, so honest training aids are never mistaken for cheating (the insole pods likewise: yellow, marked, a serial, a known magnet): the yellow "SmartCue - TRAINING" sleeve, which cannot come off without damage; a serial number on the cap; the LRAs' magnetic signature at known positions (90 and 192 mm, or 152-184 mm for the axial one) listed in its manual; and, on the radio versions, Bluetooth advertising whenever it is awake. A SmartCue is never a match cue.

## Open
- Camera stand and the app's ball and cue detection; which phones and frame rates.
- One-piece version, or 3/4 jointed only.
- Grip pressure band and hand zone per player: taught in the app or fixed.
- Thresholds from the prototype's tests (T1-T9); natural heading of good players against the 0.1 deg threshold (at the assumed 0.08 deg, 1 good stroke in 125 is called sideways); pitch about the bridge.
- One-off certification, estimated at $13-38 per unit over the first 1000.
- B204: piezo driver and patch material; whether places, toes and strengths are felt apart (T10).
- Firmware: thresholds of each phase from recorded strokes of novices and good players; the stroke model's faults are well clear of its thresholds, the sweep (B182) gives the borderline on synthetic strokes.
- The app: drills and how the five patterns are taught.

## Stroke model B174
[make_stroke.py](tools/make_stroke.py) makes synthetic strokes from the phases above, at 3.3 kHz, with sensor noise, bias and drift, and runs them through the phase detector the firmware uses.

Synthetic strokes, built as accelerations phase by phase: address, three feathering strokes, backswing to the length for the pace, pause, delivery to the pace's cue speed, impact (1 ms half-sine, cue speed drop from the restitution, ringing at 1.2 kHz, half the peak, decaying in 3 ms), follow-through, rest. A good stroke varies within natural ranges, assumed: pause 0.3-0.6 s, elevation 3-8 deg, heading off the line at impact up to 0.08 deg and swaying up to 0.03 deg while feathering, backswing 0.9-1.3 of the level's, delivery acceleration rising or falling by up to half, follow-through within 20 %. The butt pitches about the bridge (1 m away) by up to 2 deg in the backswing and again in the delivery: 0.17 m/s^2 of gravity along the cue per degree. Accelerometer noise 0.03 m/s^2 and gyro noise 0.15 deg/s per sample; random biases up to 0.2 m/s^2 and 1 deg/s, drifting up to 0.002 m/s^2 and 0.002 deg/s per second; range clipped at 32 g. Faults as injected, alone and in four pairs: heading 0.3 deg off the line at impact (growing in the delivery, or "off line": left in the backswing and delivered parallel), no pause, peak speed 1.3 times the impact speed at 70 % of the delivery, butt raised 15 deg, follow-through 0.3 of good, pace 0.7 and 1.3 of the target. A palm tap (15 g, 2 ms) at address must not count as a shot.

Detector:

| Step | How |
|---|---|
| Offsets | Mean of the first 0.4 s of address: gravity along the cue, the biases, the elevation |
| Gravity | Elevation followed by the gyro's pitch rate; gravity along the cue taken out per sample |
| Impact | First sample over 10 g; a shot only if the cue moved forward at 0.1 m/s or more just before |
| Pause | Speed within 0.03 m/s just before the delivery; under 0.25 s is "no pause" |
| Speed at impact | Integrated from mid-pause with the bias from the middle half of the pause (zero-velocity update), if under 0.05 m/s^2; otherwise from address |
| Slowing down | Impact speed under 0.9 of the delivery's peak speed |
| Sideways | Heading in the delivery more than 0.1 deg off the mean heading before the backswing (the feathering line) |
| Follow-through | Integrated backwards from rest at the end, past the clipped impact spike; under 0.6 of the expected length for the speed |
| Pace | Impact speed against the level's speed: under 0.8 soft, over 1.2 hard; level 5 open above |

Results, 50 strokes per case and level (10 single cases with good and tap, 4 pairs, 5 levels: 3500 strokes): fault and pace named as injected in all but 8, all "sideways" on strokes whose natural heading came out just over 0.1 deg with the gyro noise (2 of the 250 good strokes); no tap taken for a shot. Speed at impact within 3.8 % after a pause; without one, integrated from address, within 8.7 / 4.3 / 3.2 / 2.4 / 1.5 % at levels 1-5. Without the gravity correction a pitch change of 1 deg in a 0.35 s delivery adds about 0.06 m/s, 15 % of the level-1 speed. At levels 2-5 the impact spike exceeds the 32 g range and is clipped; speed is read before the spike and the follow-through after it, so the clipping does no harm.

### Sweep of each fault's size [B182]
`STROKE_SWEEP=1`: 50 strokes per size (10 per level) on a fine grid within 25 % of each threshold, detection rate against the size of the fault:

| Fault | Threshold | Named by half the strokes at | Named by 10-90 % over |
|---|---|---|---|
| Sideways (heading off the line) | 0.1 deg | 0.099 deg | 0.079-0.116 deg |
| No pause | 0.25 s | 0.22 s | 0.17-0.24 s |
| Slowing down (peak over impact speed) | 1.111 | 1.112 | 1.110-1.113 |
| Cue raised | 10 deg | 10.0 deg | 9.1-10.8 deg |
| Short follow-through (of good) | 0.6 | 0.60 | 0.57-0.62 |
| Soft (of target speed) | 0.8 | 0.80 | 0.79-0.81 |
| Hard (of target speed, levels 1-4) | 1.2 | 1.20 | 1.19-1.21 |

Findings:
- Every fault is named by half the strokes at about its threshold; the 10-90 % band comes from the natural spread of good strokes and the sensors, widest for sideways (heading sway, gyro noise) and the raised cue (a 0.2 m/s^2 bias is 1.2 deg of elevation).
- The sideways threshold was 0.8 deg until make_geometry.py showed that a pot allows only 0.01-0.24 deg of cue heading; at 0.1 deg the gyro still resolves it. Whether a good player's natural heading stays under 0.1 deg is for bench test T1.
- The measured pause is longer than the real one, by about 0.03 s on average and most at level 1: the slow end of a soft backswing and the slow start of a soft delivery stay under the "still" speed. A pause threshold per level, or a still speed scaled with the level, waits for recorded strokes.
- An earlier version of the synthetic strokes took the acceleration as the second derivative of sampled positions; that smeared the speed step at impact and read up to 11 % fast at level 1. The strokes are now built from accelerations.

## Haptic patterns [B183]
[make_haptics.py](tools/make_haptics.py) defines every signal as amplitude steps of 5 ms per channel, for the driver's real-time playback mode, for three layouts: two coin LRAs ([haptic_two_coin.csv](data/haptic_two_coin.csv): rear, front), one axial LRA ([haptic_axial.csv](data/haptic_axial.csv): signed, + pull forward, - pull back) and one coin LRA ([haptic_basic.csv](data/haptic_basic.csv)). The table gives the two-coin layout; the axial layout has the same patterns with "rear" and "front" as pulls; Basic's differ below.

| Pattern | LRA | Shape | Length |
|---|---|---|---|
| ready | both | tick 20 ms, 0.4 | 20 ms |
| deliver | both | tick 20 ms, 1.0 | 20 ms |
| in zone | both | tick 25 ms, 0.8 | 25 ms |
| good | both | one smooth swell, 0.7 | 400 ms |
| wobble | both | two taps of 50 ms, 100 ms apart | 200 ms |
| no pause | both | three taps of 40 ms, 80 ms apart | 280 ms |
| decelerate | both | ramp down from 1.0 | 400 ms |
| raised | both | ramp up to 1.0 | 400 ms |
| pace hard | rear | 250 ms, 0.8 | 250 ms |
| pace soft | front | 250 ms, 0.8 | 250 ms |
| pace right | both | 80 ms, 0.6 | 80 ms |
| hand back (move it forward) | front | three taps of 40 ms every 200 ms, repeated | 440 ms |
| hand forward (move it back) | rear | the same | 440 ms |
| roll | front and rear in turn | six pulses of 60 ms, 120 ms apart | 660 ms |
| pace rhythm, level 1-5 | both | 40 ms pulses every 600 ms (level 1) to 200 ms (level 5), amplitude 0.3 to 0.9, for 1.5 s | 1.0-1.4 s |
| grip too tight | both | steady, 0.35 times the pressure above the relaxed hold, off below 0.1 | while tight |

After the shot: the stroke pattern, 300 ms, then the pace result: 950 ms at most.

Checks, against assumed limits of touch (pulse at least 20 ms, gap on one LRA at least 60 ms, amplitude at least 0.1): no problems. The patterns within each group (after-shot stroke, pace result, hold, pace rhythm) differ in pulse count, side or shape, or else in pulse rate by at least 1.2 times or in amplitude by at least 1.3 times. Buzz per shot, in full-drive seconds of one LRA: Learn 1.30 s (budget 1.45 in make_budget.py: ticks 0.06, after-shot 0.46, pace rhythm at level 3 0.19, grip 0.50 assumed as 1 s at 0.25 on both LRAs, hand, roll and in-zone 0.09); Practice 0.46 s (budget 0.50). Control (`HAPTIC_CONTROL=1`): a short pulse, a short gap, a weak pattern and three pairs that feel alike, put in on purpose: all six reported.

Basic (one LRA): pace hard one heavy buzz of 300 ms; pace soft four taps of 20 ms, 80 ms apart; pace right one tick of 30 ms; roll one smooth swell of 600 ms; level 1-5 set: that many ticks of 30 ms, 120 ms apart; contact thickness 1-5 (rangefinder): that many pulses of 120 ms, 200 ms apart. Learn 0.43 s (budget 0.9), Practice 0.28 s (0.4). Axial: Learn 0.75 s, Practice 0.30 s. All three layouts pass the checks.

Pace rhythm levels 1 and 2 both have three pulses in 1.5 s and differ only in rate (600 and 500 ms) and amplitude (0.3 and 0.45); whether a novice tells them apart is for a test with players.

## Running the numbers
```bash
python3 tools/make_budget.py
python3 tools/make_cutaway.py
STROKE_SEEDS=50 python3 tools/make_stroke.py
STROKE_CASE='decelerate,1,0' python3 tools/make_stroke.py
STROKE_SWEEP=1 python3 tools/make_stroke.py
python3 tools/make_haptics.py
python3 tools/make_geometry.py
python3 tools/make_cost.py
python3 tools/make_figures.py
python3 tools/make_scan.py
python3 tools/make_insole.py
python3 tools/make_places.py
HAPTIC_CONTROL=1 python3 tools/make_haptics.py
python3 tools/make_firmware.py
python3 tools/check_firmware.py
```
