# SmartCue bench prototype (B184) and headset prototype (B194)

Off-the-shelf boards on a cheap 3/4-jointed cue and a headband, to record real strokes and to test the risks the design rests on. Prices from [prices.md](prices.md) (search excerpts, December 2026; check before ordering).

## Parts

| Part | For | Count | About |
|---|---|---|---|
| Seeed XIAO ESP32S3 (21 x 17.8 mm) | Cue: MCU, BLE, flash for stroke windows | 1 | $7.49 |
| Adafruit LSM6DSO32 breakout (4692) | Cue: IMU, on SPI | 1 | $12.50 |
| Adafruit DRV2605L breakout (2305) | Cue: one per LRA | 2 | $7.95 each |
| Vybronics VG1040003D coin LRA, 10 mm | Cue: rear and front | 2 | $7.39 each |
| Vybronics VLV101040A wideband LRA, 10 x 10 mm | Cue: stand-in for the axial actuator (B191); an X-axis part to be found | 1 | $6.32 |
| MAX98357A I2S class-D amplifier breakout | Cue: waveform drive of the wideband LRA (T3) | 1 | estimate $6 |
| Interlink FSR 408 strip | Cue: grip pressure under a 1 mm silicone strip | 2 | $4.99 each |
| LiPo 400 mAh with JST | Cue and headset | 2 | estimate $6 each |
| Seeed XIAO ESP32S3 Sense (camera OV2640/OV3660, microphone, microSD) | Headset | 1 | $13.90 |
| LSM6DSO32 breakout | Headset: head motion | 1 | $12.50 |
| Headband, 3D-printed clamps for the cue butt, hook-and-loop strips | Mounting | 1 set | estimate $15 |
| Cheap 3/4-jointed cue, ash shaft | Carrier | 1 | estimate $40 |
| DRV2667 piezo driver board and 15 mm piezo discs (Murata 7BB-15-6) | Cue patches (B204, T10) | 4 each | estimate $10 per driver board, $0.35 per disc |
| Coin LRAs, TMUX1108 on a small board, cut inlay soles | Feet places (B204, B205, T10) | 10 LRAs, 2 switches | estimate $80 |
| Per foot: XIAO nRF52840 board, four round FSRs (Interlink 402) on a cut insole, DRV2605L breakout, coin LRA, LiPo 150 mAh | Insoles (B202, test T8) | 2 sets | estimate $45 per set |

About $160 for the cue and the headset, about $90 more for the insoles, about $125 more for the places of B204 and B205, without tools.

## Wiring (cue)
- IMU on SPI (the XIAO's SPI pins), sampling at 3.33 kHz into the IMU's FIFO; the MCU reads the FIFO in blocks. I2C at 400 kHz is too slow for 3.3 kHz of 12-byte samples with overhead.
- The two DRV2605L share the fixed I2C address 0x5A: one on each of the ESP32-S3's two I2C controllers.
- FSR strips as voltage dividers to two ADC pins.
- Boards and LRAs in a 3D-printed sleeve clamped to the butt; the LRAs pressed against the wood through a thin elastomer pad, at 90 and 192 mm from the butt end, as in the design.

## Firmware
Written (B196): [firmware/](firmware/README.md), checked on the host against make_stroke.py; not yet built for the board. Logger (B197): [app/logger.html](app/logger.html).
- Phase detector of `tools/make_stroke.py` (offsets at address, gravity taken out with the gyro's pitch, impact over 10 g with the cue moving forward, pause, zero-velocity update in mid-pause, heading against the feathering line, follow-through backwards from rest); thresholds from a settings file.
- Each stroke window (address to rest, about 4-6 s) kept in PSRAM and sent to the phone over BLE after the shot (12 bytes per sample, 160-240 kB per stroke at 3.33 kHz).
- Haptic patterns from `data/haptic_two_coin.csv`, `data/haptic_axial.csv` and `data/haptic_basic.csv`, played in the driver's real-time playback mode at 5 ms steps; the axial patterns need a waveform through the I2S amplifier instead (not yet written).
- Phone side: a Web Bluetooth page in Chrome or Edge; one CSV per stroke with the coach's note (good, fault, pot or miss), settings, and the T2 blind test.

## Headset (B194)
- XIAO ESP32S3 Sense on a headband at the bridge of the nose, camera level with the eyes, nothing below the chin.
- Video to microSD (MJPEG, 640 x 480 at 15-30 fps), IMU at 104-416 Hz, audio from the board's microphone.
- Sync with the cue: the impact click in the microphone against the impact spike of the cue's IMU; a tap of cue on headband at the start of a session as a check.
- Off-line first: detection of balls, cue and table on a laptop from the recorded video. Live streaming to the phone only after that works.

## Tests
| Test | What | Pass |
|---|---|---|
| T1 Strokes | 20 novices and 5 good players, 50 strokes each, coached notes; palm taps; the cue's pitch about the bridge | Natural heading, pause, pitch change, acceleration and follow-through per group; thresholds of the detector, the impact threshold and the tap rule set from them |
| T2 Front or rear | Blind: random front or rear pulses through the ebony butt, 40 per player | 90 % right, or the two-sided signals go (rhythm only) |
| T3 Axial pull | Asymmetric waveform on the wideband LRA through the I2S amplifier, forward or back, 40 per player | 80 % right, or B191 is dropped |
| T4 Grip pressure | FSR strips under 1 mm silicone: relaxed and tight hold, 10 players | Hold bands apart by twice their spread |
| T5 Shot geometry | Headset video of set-ups at 0.5-2 m and cuts of 0, 30, 60 deg, measured with a tape | Distance within 5 %, cut within 5 deg (make_geometry.py predicts 2.3 % per pixel at 1 m) |
| T6 Sync | Impact click against the IMU spike, corrected for the sound's travel | Within 5 ms, for the headset and for the phone at the far end |
| T7 Currents | Cue (with and without the insole pods), headset and insole pods, per mode, with a logging supply | Against make_budget.py and make_insole.py |
| T8 Insole | First, standing in shoes: the arch buzz felt, and left told from right, 40 per player. Then stance band, got up early, moved on the shot, against video and a force plate; 20 strokes each with and without the "stay down" buzz, 10 players | 90 % felt and told apart; faults named against video in 80 % of strokes; zone load against the force plate as modelled; no change in cue line or pace with the buzz on |
| T9 Magnets | Field of a coin LRA, the wideband LRA and a coin motor at 20-50 mm, with a phone held still and swept | A find at 50 mm, or make_scan.py's reach is corrected |
| T10 Places | Blind: which place on the cue (four patches, two LRAs), which of five places per foot standing in shoes, three strengths, direction of a roll around the butt; 40 trials per player, 10 players; soft and hard buzzer mounts | 80 % right per place, or confused places are merged; strengths and directions likewise |
