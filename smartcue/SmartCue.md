# SmartCue: a snooker training cue with haptic feedback

New project [B167], fully open: spec, paper, scripts, prices and prototype notes are all public (B195). A snooker cue for novices that senses its own motion and, through a buzz in the grip, tells the player what to do next. Through the hand it also teaches how to hold the cue and how hard to hit. It looks, weighs and balances like a normal cue; the electronics sit in the butt where a normal cue carries its lead weight. Concept sketch; numbers from [make_budget.py](tools/make_budget.py).

Background on the cue itself: Wikipedia, "Cue stick" (https://en.wikipedia.org/wiki/Cue_stick).

Three designs share the butt, the stroke detector and the haptic patterns; the paper [smartcue_paper.pdf](smartcue_paper.pdf) covers all three:

| Design | Cue | Beside the cue |
|---|---|---|
| SmartCue | IMU, two LRAs (or one axial LRA), grip pressure and touch, BLE | Phone app; headset at eye level for novices; in clubs a device per table, cue racks and a club server |
| SmartCue Basic | IMU, one LRA, no radio; pace set by rolling the cue or by taps | Nothing; optional screw-on laser rangefinder |
| Headset | | Camera and IMU at eye level, worn with a SmartCue |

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
| Cue rolled | Front and rear in turn, a wobble | The top line is up |

The pressure band is taught once in the app: a relaxed hold and a tight hold, the band set between them.

### Pace B180
The target comes from the app: a level 1-5 picked by the player, or suggested from the overhead camera (distance to the pocket or the position wanted). Levels by the travel of a centre-hit cue ball on the cloth, without cushions:

| Level | Cue ball travels | Cue ball | Cue at impact | Backswing |
|---|---|---|---|---|
| 1 | 0.5 m | 0.44 m/s | 0.33 m/s | 57 mm |
| 2 | 1.8 m (half the table) | 0.83 m/s | 0.62 m/s | 108 mm |
| 3 | 3.6 m (one length) | 1.18 m/s | 0.87 m/s | 153 mm |
| 4 | 7.2 m (two lengths) | 1.66 m/s | 1.24 m/s | 216 mm |
| 5 | Power | 5.4 m/s | 4.0 m/s | 300 mm |

Assumed: rolling resistance 0.010, tip-ball restitution 0.75, cue ball 142 g, so the cue ball leaves at 1.35 times the cue speed; a smooth delivery of 0.35 s from the pause, so the backswing grows with the pace up to 300 mm. To be set from recorded strokes.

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
At 90 shots per hour, 6 s of fast sampling per shot, 80 mA for one LRA at full drive, 85 % of the cell usable; buzz per shot counted as full-drive seconds of one LRA:

| Mode | Buzz per shot | Average current | Practice per charge |
|---|---|---|---|
| Learn (ticks, after-shot, pace rhythm, grip guidance) | 1.45 s | 4.7 mA | about 165 h |
| Practice (after-shot, pace result) | 0.5 s | 2.8 mA | about 275 h |
| Silent | 0 | 1.8 mA | about 430 h |

Asleep it draws about 6 uA, less than the cell's own self-discharge. A charge lasts months of normal practice; a smaller cell could save weight.

Per variant (Learn / Practice / Silent, hours per charge; currents assumed): SmartCue 163 / 275 / 430; with ESP32-C3 (B186; 5 mA idle, 25 mA in a stroke) 70 / 85 / 96; axial LRA as SmartCue; Basic 325 / 565 / 1378; Basic + rangefinder (two readings of about 1 s at 120 mA per shot) 92 / 104 / 117.

### Microcontroller: nRF52832 or ESP32-C3 B186
Both are cheap (bare chips $2.36 and $1.45 at 1000, prices.md). The ESP32-C3 has Wi-Fi besides BLE, which a club rack can use for logs and updates while the cue charges (B187); in play it draws more, so Learn drops from about 165 h to about 70 h per charge, still weeks of practice. Its 13.2 x 16.6 mm module is too wide for the 16 mm bore: the bare chip with a chip antenna on the cue's own PCB. In clubs the ESP32-C3, at home either.

### One axial LRA B191
One wideband LRA lengthwise in the bore, moving along the cue's axis, replaces the two coin LRAs: driven asymmetrically (a fast stroke one way, a slow return) it gives a felt pull forward or back, for pace ("push on", "hold back") and hand position. It avoids the open question whether a hand tells a front from a rear buzz through stiff ebony, and saves a driver. The pull is a known haptic effect not checked here; no X-axis LRA was found priced (the 10 x 10 mm VLV101040A is the stand-in). Bench test T3 in [prototype.md](prototype.md) decides.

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
[make_geometry.py](tools/make_geometry.py): how precisely the cue must be aimed to pot (object-ball centre within 20 mm of the pocket line, assumed), and the cue speed a shot needs (object ball rolling 0.3 m past the pocket).

| Cue ball to object ball | Object ball to pocket | Cut 0 deg | Cut 30 deg | Cut 60 deg |
|---|---|---|---|---|
| 0.5 m | 0.5 m | 0.24 deg, level 2 | 0.21 deg, 2 | 0.12 deg, 3 |
| 1.0 m | 1.0 m | 0.06 deg, 2 | 0.05 deg, 2 | 0.03 deg, 4 |
| 2.0 m | 2.0 m | 0.02 deg, 3 | 0.01 deg, 3 | 0.01 deg, 4 |

A check of the aim needs better than these: the rangefinder's 1-5 deg is far off, the headset's 0.22 deg (ball centres to 1 px of a 70 deg, 1000 px camera, cue line to 0.2 deg, assumed) only catches gross errors on short shots. Aim stays the player's; the cue makes the delivery follow the aim (sideways threshold 0.1 deg).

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
| SmartCue | $140 | $43 | 29 % |
| SmartCue, ESP32-C3 | $140 | $42 | 30 % |
| SmartCue, axial LRA | $129 | $40 | 32 % |
| Basic | $94 | $22 | 43 % |
| Basic + rangefinder | $171 | $67 | 22 % |
| Headset, streaming | $57 | $22 | 77 % |
| Headset, on-device detection | $65 | $33 | 36 % |

The LRAs cost more than guessed: $2.80-3.83 each at 1000. The rangefinder module is priced only as a 100 m part ($62.50); no 40 m price was found.

## Prototypes [B184] [B194]
[prototype.md](prototype.md): a bench prototype on a cheap cue (XIAO ESP32S3, LSM6DSO32 on SPI, two DRV2605L on the two I2C buses, two coin LRAs and a wideband LRA, FSR strips) and a headset prototype (XIAO ESP32S3 Sense on a headband, synced by the impact click), about $160 together, with tests T1-T7: real strokes, front or rear, axial pull, grip pressure, shot geometry, sync, currents.

## Open
- Camera stand and the app's ball and cue detection; which phones and frame rates.
- One-piece version, or 3/4 jointed only.
- Grip pressure band and hand zone per player: taught in the app or fixed.
- Thresholds from the prototype's tests (T1-T7); natural yaw of good players against the 0.1 deg threshold.
- Firmware: thresholds of each phase from recorded strokes of novices and good players; the stroke model's faults are well clear of its thresholds, the sweep (B182) gives the borderline on synthetic strokes.
- The app: drills and how the five patterns are taught.

## Stroke model B174
[make_stroke.py](tools/make_stroke.py) makes synthetic strokes from the phases above, at 3.3 kHz, with sensor noise and bias, and runs them through the phase detector the firmware is to use.

Synthetic strokes, built as accelerations phase by phase: address, three feathering strokes, backswing to the length for the pace, pause, delivery at constant acceleration to the pace's cue speed, impact (1 ms half-sine, cue speed drop from the restitution), follow-through, rest. Accelerometer noise 0.03 m/s^2 and gyro noise 0.15 deg/s per sample; random biases up to 0.2 m/s^2 and 1 deg/s; range clipped at 32 g. Faults as injected: yaw 0.3 deg at impact (good 0.03), no pause, peak speed 1.3 times the impact speed at 70 % of the delivery, butt raised 15 deg (good 5), follow-through 0.3 of good, pace 0.75 and 1.3 of the target.

Detector:

| Step | How |
|---|---|
| Offsets | Mean of the first 0.4 s of address: removes gravity along the cue and the biases; pitch from the gravity direction |
| Impact | First sample over 10 g |
| Pause | Speed (integrated from address) within 0.03 m/s just before the delivery; under 0.25 s is "no pause" |
| Speed at impact | Integrated from the middle of the pause, with the bias taken again from the middle half of the pause (zero-velocity update); without a pause, from address |
| Slowing down | Impact speed under 0.9 of the peak speed of the delivery |
| Sideways | Yaw from the gyro over the delivery over 0.1 deg |
| Follow-through | Integrated backwards from rest at the end, past the clipped impact spike; under 0.6 of the expected length for the speed |
| Pace | Impact speed against the level's speed: under 0.85 soft, over 1.15 hard |

Results, 50 strokes per fault and level (8 cases, 5 levels): every fault and every pace named right, 0 failures; speed at impact within 2.4 %. At levels 2-5 the impact spike exceeds the 32 g range and is clipped; speed is read before the spike and the follow-through after it, so the clipping does no harm.

### Sweep of each fault's size [B182]
`STROKE_SWEEP=1`: 50 strokes per size (10 per level), detection rate against the size of the fault:

| Fault | Threshold | Named by half the strokes at | Named by 10-90 % over | False alarm at the good size |
|---|---|---|---|---|
| Sideways (yaw at impact) | 0.1 deg | 0.097 deg | 0.083-0.115 deg | 0 % at 0.03 deg |
| No pause | 0.25 s | 0.22 s | 0.16-0.24 s | 0 % at 0.4 s |
| Slowing down (peak over impact speed) | 1.11 | 1.11 | 1.10-1.12 | 0 % at 1.0 |
| Cue raised | 10 deg | 10.1 deg | 9.1-11.0 deg | 0 % at 5 deg |
| Short follow-through (of good) | 0.6 | 0.62 | 0.57-0.64 | 0 % at 1.0 |
| Soft (of target speed) | 0.85 | 0.85 | 0.83-0.87 | 0 % at 1.0 |
| Hard (of target speed) | 1.15 | 1.15 | 1.13-1.17 | 0 % at 1.0 |

Findings:
- Every fault is named sharply around its threshold and never on a good stroke.
- The sideways threshold was 0.8 deg until make_geometry.py showed that a pot allows only 0.01-0.24 deg of cue heading; at 0.1 deg the gyro still resolves it (0 % at 0.04 deg, 100 % at 0.12 deg). Whether a good player's natural yaw stays under 0.1 deg is for bench test T1.
- The measured pause is longer than the real one, by about 0.08 s at level 1 and 0.01 s at level 5: the slow start of a soft delivery stays under the 0.03 m/s "still" speed. A 0.2 s pause counts as "no pause" at levels 3-5 but as a pause at level 1. To be set per level, or the still speed scaled with the level, once recorded strokes show how real pauses look.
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

Checks, against assumed limits of touch (pulse at least 20 ms, gap on one LRA at least 60 ms, amplitude at least 0.1): no problems. The patterns within each group (after-shot stroke, pace result, hold) differ in pulse count, side or shape. Buzz per shot, in full-drive seconds of one LRA: Learn 1.30 s (budget 1.45 in make_budget.py: ticks 0.06, after-shot 0.46, pace rhythm at level 3 0.19, grip 0.50 assumed as 1 s at 0.25 on both LRAs, hand, roll and in-zone 0.09); Practice 0.46 s (budget 0.50). Control: short pulses and gaps, a too weak pattern and two alike after-shot patterns, put in on purpose, were all reported.

Basic (one LRA): pace hard one heavy buzz of 300 ms; pace soft four taps of 20 ms, 80 ms apart; pace right one tick of 30 ms; roll one smooth swell of 600 ms; level 1-5 set: that many ticks of 30 ms, 120 ms apart; contact thickness 1-5 (rangefinder): that many pulses of 120 ms, 200 ms apart. Learn 0.43 s (budget 0.9), Practice 0.28 s (0.4). Axial: Learn 0.75 s, Practice 0.30 s. All three layouts pass the checks; a control with a short pulse, a short gap, alike pace results and alike level and thickness signals reported all 11 planted problems.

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
```
