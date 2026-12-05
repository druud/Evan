# Starter set: drops under focused ultrasound

A bench set for steps 0, 1 and 2 of the test programme in [wiper_paper.pdf](wiper_paper.pdf) (B115, B118, B130). It first tests the force law of the paper, then answers the two largest unknowns of the windscreen system: how fast a drop on glass moves at a given level of focused 40 kHz sound, and whether a camera sees where the sound acts.

## Safety first
The focus and its surroundings are far above the 100 dB guideline for the public at 40 kHz (IRPA 1984; ICNIRP 2024). Keep head and hands out of the beams, wear ear protection, keep pets away (dogs hear up to about 45 kHz, cats up to about 79 kHz; Wikipedia, "Hearing range"), and switch the array off before reaching in.

## Parts
| Part | What |
|---|---|
| Glass | One pane of laminated glass (a used windscreen or an offcut of at least 30 by 30 cm), half of it coated with a commercial water repellent; a wooden frame that holds it at its edges and tilts it to about 30 degrees. |
| Array | 16 by 16 transducers of 10 mm at 40 kHz on about 17 by 17 cm (pitch 10.5 mm); a driver per element with phase steps of 1/64 period or finer and burst gating, for example an FPGA board with transistor drivers; a stand that holds the array 20-40 cm from the glass at a grazing angle. |
| Power | A laboratory power supply that logs voltage and current. |
| Level | A measurement microphone that reaches beyond 40 kHz, small enough to serve as a probe at the glass, with a calibrator. |
| Water | A hand spray bottle with a fine and a coarse setting; a syringe or pipette for single drops of 1 to 3 mm (0.5 to 14 mg, checked on a milligram scale); tap and distilled water. |
| Camera | A camera of at least 1000 frames per second (can be hired), fixed behind the glass; steady, flicker-free LED light and a dark background; a second camera from the side as the reference; a trigger line from the drive to the camera, so that frames and bursts share one clock. |
| Beads | Beads of about water density (for example polyethylene or polypropylene, 0.9-1.0 g/cm3) of 1, 2 and 3 mm, a thin thread of about 10 cm, a protractor or a side camera. |
| Analysis | A computer that reads, per frame, the change of the image at the focus and correlates it with the burst sequence. |

## Drive table
[data/starter_phases.csv](data/starter_phases.csv) gives, per element, its position and the delay of its drive in 1/64 period for a focus 30 cm away with the array axis 30 degrees above the pane (B132). For another set-up:

```bash
STARTER_DIST=0.2 STARTER_ELEV=45 python3 tools/make_starter.py
```

The table assumes 343 m/s (20 degrees C); a few kelvin off shifts the focus by millimetres, so check the spot with the probe.

## Step 0: the force law
The paper's push on a drop comes from the scattering series of a rigid sphere, plus the sound absorbed in the boundary layer on the drop; earlier drafts used a mirror law that is 5 to 20 dB stronger for beads of 3 to 1 mm. A bead on a thread decides between them.
1. Hang a bead in the free focus, away from the pane and any reflector (a standing wave pulls far harder). Measure the level and the spectrum at the bead's place with the probe, without the bead: at 160 dB the wave is distorted, and its harmonics push a small bead further.
2. Read the deflection from the side, for 1, 2 and 3 mm beads, at a few levels, also at 140 to 150 dB, where the wave is clean.
3. Compare with the table (mirror law / series / series with absorption, fundamental alone):

| Bead | 150 dB | 160 dB |
|---|---|---|
| 1 mm | 40.9 / 0.5 / 1.3 degrees | 83.4 / 4.8 / 12.6 degrees |
| 2 mm | 23.4 / 2.6 / 3.0 degrees | 77.0 / 24.8 / 28.0 degrees |
| 3 mm | 16.1 / 4.6 / 4.9 degrees | 70.9 / 39.1 / 40.7 degrees |

4. What counts as a pass (force within 1.5 dB of the series with absorption): 2 mm at 150 dB 2.1 to 4.2 degrees; 3 mm at 150 dB 3.5 to 6.9 degrees; 1 mm at 150 dB 0.9 to 1.8 degrees (0.4 to 0.7 degrees would be the series without absorption); 1 mm at 160 dB above 9 degrees (above 17 degrees with a distorted wave: the harmonics push). Raising the level in steps of 3 dB should double the tangent of the angle per step from 140 to 155 dB; a faster rise at the top points to harmonics or an air stream.
5. Measure the air speed at the focus with the bead away (hot wire or a strand of smoke): the model has no stream; under 0.5 m/s at 150 dB passes. If there is more, short bursts at a low duty and the same peak level show the push without the stream.
6. Measure the advancing and receding contact angles of the coated half with a few drops on a tilting plate: the hysteresis sets the need almost as much as the force does.

## Step 1: drops under focused ultrasound
1. Focus on a dry point of the pane. Map the level with the probe against drive and distance; find the -3 dB spot by moving the probe across and along the beam.
2. Step 0b of the paper: place single drops of 0.5, 1, 1.5, 2 and 3 mm on the coated and the uncoated half. Step the drive up until the drop moves; note the level at which it unpins and its speed above that, and record the spectrum and the air speed at the drop's place. A threshold inside the band of the table below supports the model (with strong harmonics, at its lower edge); below the band points to an air stream or a drop that changes shape, above it to more loss, more pinning or a weaker reflection. A 0.5 mm drop is not expected to move at all.
3. Repeat with waveforms: continuous; square bursts; Gaussian bursts at 25 % duty with the burst rate swept from 50 Hz to 2 kHz (the drop model expects the least level near its resonance: about 300 Hz for 1 mm, 160 Hz for 1.5 mm, 105 Hz for 2 mm).
4. Repeat with sprayed glass: how many drops a spot moves, and whether they merge.

## Step 2: the camera sees the sound
1. Spray the glass, drive one focus at a fixed level with a known burst sequence, and record.
2. Correlate the image change per frame with the sequence: the drops that respond mark the focus. Compare with the side camera.
3. Repeat the same reading a few hundred times; report its spread in percent of its mean against frames per reading and the number and size of drops in the focus. The target is about 1 % in 10 frames (10 ms); a noisier reading costs its square in time.
4. Drive two foci with different sequences and check that they separate.

## What the field model predicts
Linear acoustics at rated drive, reflection from the pane included (script `make_starter.py`); the non-linear loss takes about 8 dB off.

| Distance | Focus level | Spot facing the pane | Spot at 30 degrees |
|---|---|---|---|
| 20 cm | 176 dB | 10 by 10 mm | 19 by 10 mm |
| 30 cm | 173 dB | 14 by 14 mm | 28 by 14 mm |
| 40 cm | 171 dB | 19 by 19 mm | 37 by 19 mm |

That leaves roughly 168, 165 and 163 dB. What a drop on the coated half needs (steady sound / mean level with bursts at its resonance; scripts `make_force.py` and `make_drop.py`, 20 degrees of hysteresis assumed), as a band: from the harmonics of the distorted wave pushing in full, to the fundamental alone:

| Drop | Steady | Bursts |
|---|---|---|
| 1 mm | 167 to 173 dB | 159 to 165 dB |
| 1.5 mm | 163 to 167 dB | 156 to 160 dB |
| 2 mm | 160 to 163 dB | 153 to 156 dB |
| 3 mm | 157 to 159 dB | 150 to 152 dB |

Bursts of 25 % duty at rated drive have a mean level 6 dB below steady sound, so with one focus they gain only 1 to 2 dB. The set should then move drops of 2 mm and more at all three distances, 1.5 mm drops from 20 cm, and from further off only if the harmonics push, and 1 mm drops only from 20 cm and only if the harmonics push. With 6 dB of short overdrive, if the elements take it, bursts reach 1.5 mm drops from all three distances and 1 mm drops from 20 cm with the fundamental alone. Stepping the drive down finds the threshold per size. Spot sizes are -3 dB widths, along the beam by across it.

## Results
Every result on a real wet screen helps, also a negative one. Please report as an issue in this repository: set-up (array, distance, angle, glass, coating), probe levels, thresholds per drop size and waveform, camera readings, and photos or video.
