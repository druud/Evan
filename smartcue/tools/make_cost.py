# SmartCue parts cost per design: one unit at single-unit prices and per unit at about 1000.
# Prices in USD from prices.md (distributor listings found by web search, 2026-12-05); items marked
# "est" are estimates without a source. The cue blank is listed apart.
PRICE = {   # item: (qty 1, qty 1000, "src" from a listing or "est")
    "nRF52832":              (2.78, 2.36, "src"),
    "ESP32-C3FH4":           (2.24, 1.45, "src"),
    "ESP32-S3":              (3.00, 2.14, "src"),
    "STM32L031K6":           (1.54, 1.00, "src"),   # 1000 column: LCSC tier 250
    "LSM6DSO32X":            (3.81, 3.46, "src"),
    "LSM6DSO32":             (3.31, 1.95, "src"),
    "DRV2605L":              (2.78, 1.39, "src"),   # 1000 column: DigiKey tier 5000
    "coin LRA VG1040003D":   (7.39, 2.80, "src"),
    "wideband LRA VLV101040A": (6.32, 3.83, "src"),  # stand-in for an axial LRA
    "14500 cell":            (7.95, 1.35, "src"),   # 1: protected retail; 1000: bulk 800 mAh
    "charger BQ25180":       (1.99, 0.89, "src"),
    "fuel gauge MAX17048":   (2.48, 1.36, "src"),
    "USB-C receptacle":      (0.19, 0.10, "src"),
    "LED WS2812B-2020":      (0.09, 0.044, "src"),
    "FSR 408 strip":         (4.99, 6.00, "src"),   # 1000: DigiKey UK 200 mm GBP 4.72 at 1.27
    "laser rangefinder module": (62.50, 40.00, "src"),  # 1: JRT 100 m at Alibaba; 1000 est
    "XIAO ESP32S3 Sense":    (13.90, 13.90, "src"),
    "Grove Vision AI V2":    (15.99, 15.99, "src"),
    "PCB, passives, assembly": (25.00, 4.00, "est"),
    "grip flex circuit":     (25.00, 3.00, "est"),
    "silicone sleeve":       (15.00, 2.00, "est"),  # mould not counted
    "cap, brass slug, machining": (20.00, 3.00, "est"),
    "potting, wiring":       (5.00, 0.50, "est"),
    "rangefinder housing":   (15.00, 5.00, "est"),
    "camera sensor and lens": (8.00, 5.00, "est"),
    "LiPo 400 mAh":          (6.00, 3.00, "est"),
    "headset frame":         (10.00, 5.00, "est"),
    "cue blank, 3/4 jointed": (60.00, 30.00, "est"),
}
CUE = ["cap, brass slug, machining", "silicone sleeve", "potting, wiring", "USB-C receptacle",
       ("LED WS2812B-2020", 8), "LSM6DSO32X", "14500 cell", "charger BQ25180",
       "fuel gauge MAX17048", "PCB, passives, assembly"]
BOM = {
    "SmartCue": CUE + ["nRF52832", ("DRV2605L", 2), ("coin LRA VG1040003D", 2),
                       "grip flex circuit", ("FSR 408 strip", 2)],
    "SmartCue, ESP32-C3": CUE + ["ESP32-C3FH4", ("DRV2605L", 2), ("coin LRA VG1040003D", 2),
                                 "grip flex circuit", ("FSR 408 strip", 2)],
    "SmartCue, axial LRA": CUE + ["nRF52832", "DRV2605L", "wideband LRA VLV101040A",
                                  "grip flex circuit", ("FSR 408 strip", 2)],
    "Basic": CUE + ["STM32L031K6", "DRV2605L", "coin LRA VG1040003D"],
    "Basic + rangefinder": CUE + ["STM32L031K6", "DRV2605L", "coin LRA VG1040003D",
                                  "laser rangefinder module", "rangefinder housing"],
    "Headset, streaming": ["ESP32-S3", "camera sensor and lens", "LSM6DSO32", "LiPo 400 mAh",
                           "charger BQ25180", "USB-C receptacle", "PCB, passives, assembly",
                           "headset frame"],
    "Headset prototype": ["XIAO ESP32S3 Sense", "LSM6DSO32", "LiPo 400 mAh", "headset frame"],
    "Headset, on-device detection": ["Grove Vision AI V2", "ESP32-S3", "LSM6DSO32",
                                     "LiPo 400 mAh", "charger BQ25180", "USB-C receptacle",
                                     "PCB, passives, assembly", "headset frame"],
}

def total(items, col):              # (sum, share of estimates)
    s = 0.0
    est = 0.0
    for it in items:
        name, n = it if isinstance(it, tuple) else (it, 1)
        p = PRICE[name][col] * n
        s += p
        if "est" == PRICE[name][2]:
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

if "__main__" == __name__:
    main()
