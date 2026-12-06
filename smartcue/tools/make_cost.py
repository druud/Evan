# SmartCue parts cost per design: one unit at single-unit prices and per unit at about 1000.
# Prices in USD from prices.md (distributor listings found by web search, 2026-12-05); "est" marks
# an estimate without a source, per column ("src,est": listed for one, estimated at 1000).
# EUR at 1.08 USD, GBP at 1.27 USD. The cue blank and one-off costs are listed apart.
PRICE = {   # item: (qty 1, qty 1000, source of the qty 1 and qty 1000 price)
    "nRF52832":              (2.78, 2.36, "src"),
    "ESP32-C3FH4":           (2.24, 1.45, "src"),
    "ESP32-S3":              (3.00, 2.14, "src"),
    "STM32L031K6":           (1.54, 1.00, "src"),   # 1000 column: LCSC tier 250
    "LSM6DSO32X":            (3.81, 3.46, "src"),
    "LSM6DSO32":             (3.31, 1.95, "src"),
    "DRV2605L":              (2.78, 1.39, "src"),   # 1000 column: DigiKey tier 5000
    "coin LRA VG1040003D":   (7.39, 2.80, "src"),
    "wideband LRA VLV101040A": (6.32, 3.83, "src"),  # price stand-in for the axial actuator
    "class-D amplifier MAX98357A": (2.00, 0.90, "est"),   # waveform drive of the axial actuator
    "14500 cell":            (4.29, 1.46, "src"),   # 800 mAh: 1 PKCELL; 1000 NKON EUR 1.35
    "charger BQ25180":       (1.99, 0.89, "src"),
    "fuel gauge MAX17048":   (2.48, 1.36, "src"),
    "USB-C receptacle":      (0.19, 0.10, "src"),   # top-mount: the insole pods
    "USB-C receptacle, vertical": (0.60, 0.30, "est"),   # end-on, in the butt cap
    "LED WS2812B-2020":      (0.09, 0.044, "src"),
    "FSR 408 strip":         (8.60, 6.00, "src"),   # DigiKey UK X-408 200 mm: GBP 6.77, 4.72
    "laser rangefinder module": (62.50, 40.00, "src,est"),  # 1: JRT 100 m at Alibaba
    "XIAO ESP32S3 Sense":    (13.90, 13.90, "src"),
    "Grove Vision AI V2":    (15.99, 15.99, "src"),
    "PCB, passives, assembly": (25.00, 4.00, "est"),
    "grip flex circuit":     (25.00, 3.00, "est"),
    "silicone sleeve":       (15.00, 2.00, "est"),  # mould not counted
    "cap, brass slug, machining": (20.00, 3.00, "est"),
    "potting, wiring":       (5.00, 0.50, "est"),
    "rangefinder housing":   (15.00, 5.00, "est"),
    "camera sensor and lens": (8.00, 5.00, "est"),
    "flash and PSRAM for ESP32-S3": (3.00, 1.80, "est"),
    "LiPo 400 mAh":          (6.00, 3.00, "est"),
    "headset frame":         (10.00, 5.00, "est"),
    "cue blank, 3/4 jointed": (60.00, 30.00, "est"),
    "insole flex, 4 pressure zones": (20.00, 3.00, "est"),
    "LiPo 150 mAh":          (5.00, 2.00, "est"),
    "pod housing and clip":  (8.00, 1.50, "est"),
    "coin ERM JYC1030":      (1.50, 0.85, "est,src"),   # 10 mm; 1000 at DigiKey
    "analog switch TMUX1108": (2.99, 1.94, "src"),       # 8:1, 4 Ohm; one LRA at a time
    "ERM drivers, 5 MOSFETs": (0.50, 0.15, "est"),
    "inlay sole, 5 cut-outs, flat cable": (10.00, 1.50, "est"),
    "heel shell, rigid, in the inlay sole": (8.00, 1.20, "est"),
    "piezo driver DRV2667":  (2.37, 1.46, "src"),       # 105 V boost and amplifier, one per patch
    "piezo disc 7BB-15-6":   (0.21, 0.19, "src"),       # 15 mm, brass-backed; NZD 0.35, SGD 0.252
    "patch carriers and insulation": (4.00, 0.60, "est"),
    "insole flex, 7 pressure zones": (24.00, 3.60, "est"),
    "LiPo 300 mAh, flat (402535)": (6.00, 2.50, "est"),
}
CUE = ["cap, brass slug, machining", "silicone sleeve", "potting, wiring",
       "USB-C receptacle, vertical",
       ("LED WS2812B-2020", 8), "LSM6DSO32X", "14500 cell", "charger BQ25180",
       "fuel gauge MAX17048", "PCB, passives, assembly"]
BOM = {
    "SmartCue": CUE + ["nRF52832", ("DRV2605L", 2), ("coin LRA VG1040003D", 2),
                       "grip flex circuit", ("FSR 408 strip", 2)],
    "SmartCue, ESP32-C3": CUE + ["ESP32-C3FH4", ("DRV2605L", 2), ("coin LRA VG1040003D", 2),
                                 "grip flex circuit", ("FSR 408 strip", 2)],
    "SmartCue, axial LRA": CUE + ["nRF52832", "class-D amplifier MAX98357A",
                                  "wideband LRA VLV101040A",
                                  "grip flex circuit", ("FSR 408 strip", 2)],
    "SmartCue, no buzzer": CUE + ["nRF52832", "grip flex circuit", ("FSR 408 strip", 2)],
    "SmartCue, places (B204)": CUE + ["nRF52832", ("DRV2605L", 2), ("coin LRA VG1040003D", 2),
                                      ("piezo driver DRV2667", 4), ("piezo disc 7BB-15-6", 4),
                                      "patch carriers and insulation",
                                      "grip flex circuit", ("FSR 408 strip", 2)],
    "Basic": CUE + ["STM32L031K6", "DRV2605L", "coin LRA VG1040003D"],
    "Basic + rangefinder": CUE + ["STM32L031K6", "DRV2605L", "coin LRA VG1040003D",
                                  "laser rangefinder module", "rangefinder housing"],
    "Insole helper, pair": [("nRF52832", 2), ("DRV2605L", 2), ("coin LRA VG1040003D", 2),
                            ("insole flex, 4 pressure zones", 2), ("LiPo 150 mAh", 2),
                            ("charger BQ25180", 2), ("USB-C receptacle", 2),
                            ("PCB, passives, assembly", 2), ("pod housing and clip", 2)],
    "Insole helper, places, pair (B204)": [("nRF52832", 2), ("DRV2605L", 2),
                                           ("analog switch TMUX1108", 2),
                                           ("coin LRA VG1040003D", 10),
                                           ("insole flex, 7 pressure zones", 2), ("LiPo 150 mAh", 2),
                                           ("charger BQ25180", 2), ("USB-C receptacle", 2),
                                           ("PCB, passives, assembly", 2),
                                           ("pod housing and clip", 2)],
    "Inlay sole, LRA, pair": [("nRF52832", 2), ("DRV2605L", 2), ("analog switch TMUX1108", 2),
                              ("coin LRA VG1040003D", 10),
                              ("inlay sole, 5 cut-outs, flat cable", 2), ("LiPo 300 mAh, flat (402535)", 2),
                              ("charger BQ25180", 2), ("USB-C receptacle", 2),
                              ("PCB, passives, assembly", 2), ("heel shell, rigid, in the inlay sole", 2)],
    "Inlay sole, ERM, pair": [("nRF52832", 2), ("ERM drivers, 5 MOSFETs", 2),
                              ("coin ERM JYC1030", 10),
                              ("inlay sole, 5 cut-outs, flat cable", 2), ("LiPo 300 mAh, flat (402535)", 2),
                              ("charger BQ25180", 2), ("USB-C receptacle", 2),
                              ("PCB, passives, assembly", 2), ("heel shell, rigid, in the inlay sole", 2)],
    "Headset, streaming": ["ESP32-S3", "flash and PSRAM for ESP32-S3", "camera sensor and lens",
                           "LSM6DSO32", "LiPo 400 mAh",
                           "charger BQ25180", "USB-C receptacle", "PCB, passives, assembly",
                           "headset frame"],
    "Headset prototype": ["XIAO ESP32S3 Sense", "LSM6DSO32", "LiPo 400 mAh", "headset frame"],
    "Headset, on-device detection": ["Grove Vision AI V2", "camera sensor and lens", "ESP32-S3",
                                     "flash and PSRAM for ESP32-S3", "LSM6DSO32",
                                     "LiPo 400 mAh", "charger BQ25180", "USB-C receptacle",
                                     "PCB, passives, assembly", "headset frame"],
}

ONE_OFF = {  # design: (item, USD), estimates, before the first unit sells
    "radio": [("radio certification, own antenna design (FCC 15C, EU RED)", 25000.0),
              ("EMC", 5000.0), ("battery IEC 62133-2, UN 38.3", 8000.0)],
    "no radio": [("EMC", 5000.0), ("battery IEC 62133-2, UN 38.3", 8000.0)],
    "laser": [("laser product: IEC 60825-1 class 2, FDA/CDRH report", 4000.0)],
}
ONE_OFF_DESIGN = {"SmartCue": ["radio"], "SmartCue, ESP32-C3": ["radio"],
                  "SmartCue, axial LRA": ["radio"], "SmartCue, no buzzer": ["radio"], "SmartCue, places (B204)": ["radio"],
                  "Insole helper, places, pair (B204)": ["radio"], "Basic": ["no radio"],
                  "Basic + rangefinder": ["no radio", "laser"], "Insole helper, pair": ["radio"],
                  "Inlay sole, LRA, pair": ["radio"], "Inlay sole, ERM, pair": ["radio"],
                  "Headset, streaming": ["radio"], "Headset, on-device detection": ["radio"]}
UNITS = 1000

def total(items, col):              # (sum, share of estimates)
    s = 0.0
    est = 0.0
    for it in items:
        name, n = it if isinstance(it, tuple) else (it, 1)
        p = PRICE[name][col] * n
        s += p
        tags = PRICE[name][2].split(",")
        if "est" == tags[min(col, len(tags) - 1)]:
            est += p
    return s, est / s

def main():
    print("%-30s %10s %10s  %s" % ("design", "1 unit $", "1000 $/u", "estimated share at 1000"))
    for name, items in BOM.items():
        one, _ = total(items, 0)
        many, est = total(items, 1)
        print("%-30s %10.0f %10.0f  %3.0f %%" % (name, one, many, 100 * est))
    print("Cue blank (3/4 jointed), estimate: $%.0f for one, $%.0f each at 1000"
          % PRICE["cue blank, 3/4 jointed"][:2])
    print("One-off certification, estimates, over the first %d units:" % UNITS)
    for name, groups in ONE_OFF_DESIGN.items():
        cost = sum(c for g in groups for _, c in ONE_OFF[g])
        print("  %-30s $%6.0f, $%.0f per unit" % (name, cost, cost / UNITS))

if "__main__" == __name__:
    main()
