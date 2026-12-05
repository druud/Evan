# SmartCue bench prototype (B184) and headset prototype (B194)

Off-the-shelf boards on a cheap 3/4-jointed cue and a headband, to record real strokes and to test the risks the design rests on. Prices from [prices.md](prices.md) (search excerpts, December 2026; check before ordering).

## Parts

| Part | For | Count | About |
|---|---|---|---|
| Seeed XIAO ESP32S3 (21 x 17.8 mm) | Cue: MCU, BLE, flash for stroke windows | 1 | $7.49 |
| Adafruit LSM6DSO32 breakout (4692) | Cue: IMU, on SPI | 1 | $12.50 |
| Adafruit DRV2605L breakout (2305) | Cue: one per LRA | 2 | $7.95 each |
| Vybronics VG1040003D coin LRA, 10 mm | Cue: rear and front | 2 | $7.39 each |
| Vybronics VLV101040A wideband LRA, 10 x 10 mm | Cue: stand-in for the axial LRA (B191); an X-axis part to be found | 1 | $6.32 |
| Interlink FSR 408 strip | Cue: grip pressure under a 1 mm silicone strip | 2 | $4.99 each |
| LiPo 400 mAh with JST | Cue and headset | 2 | estimate $6 each |
| Seeed XIAO ESP32S3 Sense (camera OV2640/OV3660, microphone, microSD) | Headset | 1 | $13.90 |
| LSM6DSO32 breakout | Headset: head motion | 1 | $12.50 |
| Headband, 3D-printed clamps for the cue butt, hook-and-loop strips | Mounting | 1 set | estimate $15 |
| Cheap 3/4-jointed cue, ash shaft | Carrier | 1 | estimate $40 |

About $160 for both, without tools.

## Wiring (cue)
- IMU on SPI (the XIAO's SPI pins), sampling at 3.33 kHz into the IMU's FIFO; the MCU reads the FIFO in blocks. I2C at 400 kHz is too slow for 3.3 kHz of 12-byte samples with overhead.
- The two DRV2605L share the fixed I2C address 0x5A: one on each of the ESP32-S3's two I2C controllers.
- FSR strips as voltage dividers to two ADC pins.
- Boards and LRAs in a 3D-printed sleeve clamped to the butt; the LRAs pressed against the wood through a thin elastomer pad, at 90 and 192 mm from the butt end, as in the design.

## Firmware
- Phase detector of `tools/make_stroke.py` (offsets at address, impact over 10 g, pause, zero-velocity update in mid-pause, follow-through backwards from rest); thresholds from a settings file.
- Each stroke window (address to rest, about 4-6 s) kept in PSRAM and sent to the phone over BLE after the shot (about 160 kB per stroke at 3.33 kHz).
- Haptic patterns from `data/haptic_two_coin.csv`, `data/haptic_axial.csv` and `data/haptic_basic.csv`, played in the driver's real-time playback mode at 5 ms steps.
- Phone side: a minimal logging app or a laptop with a BLE script; one file per stroke with the coach's note (good, fault, pot or miss).

## Headset (B194)
- XIAO ESP32S3 Sense on a headband at the bridge of the nose, camera level with the eyes, nothing below the chin.
- Video to microSD (MJPEG, 640 x 480 at 15-30 fps), IMU at 104-416 Hz, audio from the board's microphone.
- Sync with the cue: the impact click in the microphone against the impact spike of the cue's IMU; a tap of cue on headband at the start of a session as a check.
- Off-line first: detection of balls, cue and table on a laptop from the recorded video. Live streaming to the phone only after that works.

## Tests
| Test | What | Pass |
|---|---|---|
| T1 Strokes | 20 novices and 5 good players, 50 strokes each, coached notes | Natural yaw, pause, acceleration and follow-through per group; thresholds of the detector set from them |
| T2 Front or rear | Blind: random front or rear pulses through the ebony butt, 40 per player | 90 % right, or the two-sided signals go (rhythm only) |
| T3 Axial pull | Asymmetric drive of the wideband LRA, forward or back, 40 per player | 80 % right, or B191 is dropped |
| T4 Grip pressure | FSR strips under 1 mm silicone: relaxed and tight hold, 10 players | Hold bands apart by twice their spread |
| T5 Shot geometry | Headset video of set-ups at 0.5-2 m and cuts of 0, 30, 60 deg, measured with a tape | Distance within 5 %, cut within 5 deg (make_geometry.py predicts 2.3 % per pixel at 1 m) |
| T6 Sync | Impact click against the IMU spike | Within 5 ms |
| T7 Currents | Cue and headset, per mode, with a logging supply | Against make_budget.py |
