# SmartCue budgets per design variant: mass and balance against a plain cue (brass slug solved
# for the balance), battery life per mode, the headset's battery life, and cue speed and
# backswing per pace level.
import math

# Cue geometry (3/4 jointed snooker cue), lengths in mm, positions from the butt end
L_CUE     = 1448.0                  # 57 in
D_BUTT    = 29.5                    # diameter at the butt end
D_JOINT   = 24.0                    # diameter at the joint
D_PRO     = 13.0                    # diameter at the start of the parallel taper
D_TIP     = 9.5                     # diameter at the tip
L_PRO     = 300.0                   # parallel (pro) taper length behind the tip
X_JOINT   = 362.0                   # 3/4 joint: butt section is the rear quarter
L_EBONY   = 400.0                   # ebony-spliced length of the butt, one averaged density
RHO_ASH   = 690.0                   # kg/m^3
RHO_EBONY = 1100.0                  # kg/m^3
RHO_BRASS = 8500.0                  # kg/m^3
M_JOINT   = 0.030                   # brass joint pin and collars, kg
M_BUMPER  = 0.010                   # rubber bumper and extension insert, kg
X_BUMPER  = 5.0
M_WEIGHT  = 0.025                   # lead weight in the butt of the plain cue, kg
X_WEIGHT  = 80.0
N_SLICES  = 4000
KG_PER_OZ = 0.0283495
MM_PER_IN = 25.4

# Butt: bore, grip sleeve
BORE_D    = 16.0
BORE_L    = 220.0
BORE_X0   = 12.0                    # bore start behind the cap
BORE_END  = BORE_X0 + BORE_L
HAND_BAND = (80.0, 200.0)           # hand zone on the grip
SLEEVE    = (60.0, 220.0)           # silicone sleeve, flush in a recess turned into the butt
T_SLEEVE  = 1.0                     # mm
RHO_SIL   = 1150.0                  # kg/m^3

# Use
CAP_MAH   = 800.0 * 0.85            # 14500 cell (the priced 800 mAh), usable fraction
I_SLEEP   = 0.006                   # mA, MCU off, IMU wake-up interrupt on
I_LRA     = 80.0                    # mA, one LRA and driver at full drive
T_STROKE  = 6.0                     # s of stroke-mode sampling per shot
SHOTS_H   = 90                      # shots per hour of practice
S_PER_H   = 3600.0
I_INSOLE  = 1.5                     # mA more in stroke mode as BLE central to two insole pods
                                    # at 7.5 ms, assumed

# Parts: (name, mass kg, start mm, end mm); masses and currents are estimates.
# Each variant: parts without the slug, sleeve, currents (mA) idle and stroke,
# buzz per shot (full-drive s of one LRA) per mode, extra mA s per shot.
CAP   = ("cap: USB-C, LED ring",                 0.008,   0.0,  12.0)
CELL  = ("Li-ion 14500 cell",                    0.020,  12.0,  64.0)
FLEX  = ("grip flex: pressure, touch",           0.004,  80.0, 200.0)
VARIANTS = {
    "SmartCue": {
        "parts": [CAP, CELL,
                  ("rear LRA",                   0.004,  84.0,  96.0),
                  ("PCB: nRF52832, IMU, charger, 2 drivers", 0.015, 100.0, 184.0),
                  ("front LRA",                  0.004, 186.0, 198.0),
                  FLEX],
        "sleeve": True, "i_idle": 1.3, "i_stroke": 4.5,
        "buzz": {"Learn": 1.45, "Practice": 0.5, "Silent": 0.0}, "extra": 0.0,
    },
    "SmartCue, ESP32-C3": {
        "parts": [CAP, CELL,
                  ("rear LRA",                   0.004,  84.0,  96.0),
                  ("PCB: ESP32-C3, IMU, charger, 2 drivers", 0.016, 100.0, 184.0),
                  ("front LRA",                  0.004, 186.0, 198.0),
                  FLEX],
        "sleeve": True, "i_idle": 5.0, "i_stroke": 25.0,
        "buzz": {"Learn": 1.45, "Practice": 0.5, "Silent": 0.0}, "extra": 0.0,
    },
    "SmartCue, axial LRA": {
        "parts": [CAP, CELL,
                  ("PCB: nRF52832, IMU, charger, amplifier", 0.013, 72.0, 148.0),
                  ("axial actuator, 10 x 32 mm, assumed", 0.006, 152.0, 184.0),
                  FLEX],
        "sleeve": True, "i_idle": 1.3, "i_stroke": 4.5,
        "buzz": {"Learn": 1.45, "Practice": 0.5, "Silent": 0.0}, "extra": 0.0,
    },
    "Basic": {
        "parts": [CAP, CELL,
                  ("PCB: STM32L0, IMU, charger, driver", 0.012, 70.0, 130.0),
                  ("LRA",                        0.004, 134.0, 146.0)],
        "sleeve": True, "i_idle": 0.3, "i_stroke": 2.0,
        "buzz": {"Learn": 0.9, "Practice": 0.4, "Silent": 0.0}, "extra": 0.0,
    },
    "Basic + rangefinder": {
        "parts": [("rangefinder extension, screwed on", 0.022, -56.0, 0.0),
                  CAP, CELL,
                  ("PCB: STM32L0, IMU, charger, driver", 0.012, 70.0, 130.0),
                  ("LRA",                        0.004, 134.0, 146.0)],
        "sleeve": True, "i_idle": 0.3, "i_stroke": 2.0,
        "buzz": {"Learn": 0.9, "Practice": 0.4, "Silent": 0.0},
        "extra": 2 * 1.0 * 120.0,       # two readings of about 1 s at 120 mA per shot, assumed
    },
}
PARTS = VARIANTS["SmartCue"]["parts"]

# Headset (B193): camera and IMU at eye level; power in W, battery in mAh at 3.7 V
HEADSET_MAH = 400.0 * 0.85
HEADSET_V   = 3.7
HEADSET = {
    "stream video over Wi-Fi to the phone": 0.70,
    "detect on the headset, send results": 0.35,
}

# Pace: levels by cue speed at impact, spaced so that the pace bands of neighbours touch; ball
# speed and travel on the cloth (no cushions) per level, backswing
G_ACC     = 9.81
MU_ROLL   = 0.010                   # rolling: deceleration MU_ROLL * g, assumed
MU_SLIDE  = 0.20                    # sliding ball-cloth friction, assumed
F_ROLL    = 5 / 7                   # speed left when a centre-hit ball starts to roll
M_BALL    = 0.142                   # kg
E_TIP     = 0.75                    # tip-ball restitution, assumed
T_DELIV   = 0.35                    # s from the pause to impact at constant acceleration
L_BACK_MAX = 300.0                  # mm, longest backswing
PACE_BAND = (0.8, 1.2)              # measured over target speed counted "right"
PACE_V1   = 0.40                    # m/s cue speed at level 1
PACE_STEP = PACE_BAND[1] / PACE_BAND[0]   # speed ratio of neighbouring levels
N_LEVELS  = 5                       # level 5 is open above: power shots
BUZZ = VARIANTS["SmartCue"]["buzz"]

def diameter(x):                    # mm: butt to joint, joint to pro taper, pro taper to tip
    x_pro = L_CUE - L_PRO
    if X_JOINT >= x:
        return D_BUTT + (D_JOINT - D_BUTT) * x / X_JOINT
    if x_pro >= x:
        return D_JOINT + (D_PRO - D_JOINT) * (x - X_JOINT) / (x_pro - X_JOINT)
    return D_PRO + (D_TIP - D_PRO) * (x - x_pro) / L_PRO

def wood():                         # mass (kg) and first moment (kg mm) of the solid wooden cue
    m = 0.0
    mx = 0.0
    dx = L_CUE / N_SLICES
    for i in range(N_SLICES):
        x = (i + 0.5) * dx
        rho = RHO_EBONY if L_EBONY > x else RHO_ASH
        dm = rho * math.pi / 4 * (diameter(x) * 1e-3) ** 2 * dx * 1e-3
        m += dm
        mx += dm * x
    return m, mx

def sleeve():                       # mass (kg) and first moment (kg mm) of sleeve minus recess
    m = 0.0
    mx = 0.0
    x0, x1 = SLEEVE
    dx = (x1 - x0) / N_SLICES
    for i in range(N_SLICES):
        x = x0 + (i + 0.5) * dx
        d = diameter(x)
        dv = math.pi / 4 * (d ** 2 - (d - 2 * T_SLEEVE) ** 2) * dx * 1e-9
        m += (RHO_SIL - RHO_EBONY) * dv
        mx += (RHO_SIL - RHO_EBONY) * dv * x
    return m, mx

def plain():                        # plain cue: (mass kg, first moment kg mm)
    m_w, mx_w = wood()
    return (m_w + M_JOINT + M_BUMPER + M_WEIGHT,
            mx_w + M_JOINT * X_JOINT + M_BUMPER * X_BUMPER + M_WEIGHT * X_WEIGHT)

def slug_part(m):                   # brass slug of mass m at the bottom of the bore
    length = m / (RHO_BRASS * math.pi / 4 * (BORE_D * 1e-3) ** 2) * 1e3
    return ("brass tuning slug", m, BORE_END - length, BORE_END)

def build(name):                    # parts with the slug, (mass, first moment), bore mass
    v = VARIANTS[name]
    m_p, mx_p = plain()
    bore_m = RHO_EBONY * math.pi / 4 * (BORE_D * 1e-3) ** 2 * BORE_L * 1e-3
    bore_x = BORE_X0 + BORE_L / 2
    sl_m, sl_mx = sleeve() if v["sleeve"] else (0.0, 0.0)
    m0 = m_p - M_WEIGHT - bore_m + sl_m + sum(p[1] for p in v["parts"])
    mx0 = (mx_p - M_WEIGHT * X_WEIGHT - bore_m * bore_x + sl_mx
           + sum(p[1] * (p[2] + p[3]) / 2 for p in v["parts"]))
    target = mx_p / m_p
    m_slug = 0.0
    for _ in range(20):             # slug length moves its centre: iterate
        xc = (slug_part(m_slug)[2] + BORE_END) / 2 if m_slug else BORE_END
        m_slug = max(0.0, (target * m0 - mx0) / (xc - target))
    s = slug_part(m_slug)
    parts = v["parts"] + ([s] if m_slug > 0 else [])
    return parts, (m0 + s[1], mx0 + s[1] * (s[2] + s[3]) / 2), bore_m

def smartcue(name="SmartCue"):      # compatible: plain, variant, bore mass, parts mass, sleeve
    parts, (m, mx), bore_m = build(name)
    sl_m = sleeve()[0] if VARIANTS[name]["sleeve"] else 0.0
    return plain(), (m, mx), bore_m, sum(p[1] for p in parts), sl_m

def battery(name="SmartCue", insoles=False):   # mode: (average mA, hours of practice)
    v = VARIANTS[name]
    f_stroke = SHOTS_H * T_STROKE / S_PER_H
    out = {}
    for mode, t_buzz in v["buzz"].items():
        i = (v["i_idle"] * (1 - f_stroke) + (v["i_stroke"] + insoles * I_INSOLE) * f_stroke
             + (I_LRA * t_buzz + v["extra"]) * SHOTS_H / S_PER_H)
        out[mode] = (i, CAP_MAH / i)
    return out

def headset():                      # mode: (mA, hours)
    return {k: (w / HEADSET_V * 1e3, HEADSET_MAH / (w / HEADSET_V * 1e3))
            for k, w in HEADSET.items()}

def slide(v0):                      # m a centre-hit ball slides before it rolls
    return (1 - F_ROLL ** 2) * v0 ** 2 / (2 * MU_SLIDE * G_ACC)

def v_start(d, v_end=0.0):          # m/s a centre-hit ball needs to have v_end after d m
    v0 = math.sqrt((v_end ** 2 + 2 * MU_ROLL * G_ACC * d)
                   / (F_ROLL ** 2 + 2 * MU_ROLL * G_ACC * slide(1.0)))
    if d >= slide(v0):
        return v0
    return math.sqrt(v_end ** 2 + 2 * MU_SLIDE * G_ACC * d)   # still sliding at d

def travel(v0):                     # m a centre-hit ball travels from v0 to rest
    return slide(v0) + (F_ROLL * v0) ** 2 / (2 * MU_ROLL * G_ACC)

def ratio(m_cue):                   # cue-ball speed over cue speed, centre hit
    return (1 + E_TIP) * m_cue / (m_cue + M_BALL)

def pace(m_cue):                    # level: (travel m, cue-ball m/s, cue m/s, backswing mm, s)
    r = ratio(m_cue)
    out = {}
    for level in range(1, N_LEVELS + 1):
        v_cue = PACE_V1 * PACE_STEP ** (level - 1)
        l_back = min(L_BACK_MAX, v_cue * T_DELIV / 2 * 1e3)
        out[level] = (travel(v_cue * r), v_cue * r, v_cue, l_back, 2 * l_back * 1e-3 / v_cue)
    return out, r

def main():
    m_p, mx_p = plain()
    print("Plain cue: %.0f g (%.1f oz), balance %.0f mm (%.1f in) from the butt"
          % (m_p * 1e3, m_p / KG_PER_OZ, mx_p / m_p, mx_p / m_p / MM_PER_IN))
    d_end = diameter(BORE_END)
    print("Bore %d mm, %d-%d mm: wall %.1f mm at the butt end, %.1f mm at the bottom, "
          "%.1f mm under the sleeve" % (BORE_D, BORE_X0, BORE_END, (D_BUTT - BORE_D) / 2,
                                        (d_end - BORE_D) / 2,
                                        (diameter(SLEEVE[1]) - 2 * T_SLEEVE - BORE_D) / 2))
    print("%-22s %7s %8s %6s  %s" % ("variant", "mass g", "balance", "slug g",
                                     "hours per charge (Learn / Practice / Silent)"))
    for name in VARIANTS:
        parts, (m, mx), _ = build(name)
        hours = " / ".join("%.0f" % h for _, h in battery(name).values())
        slug = sum(p[1] for p in parts if "slug" in p[0])
        print("%-22s %7.0f %8.0f %6.1f  %s" % (name, m * 1e3, mx / m, slug * 1e3, hours))
    for name in VARIANTS:
        parts, _, _ = build(name)
        print("%s: %s" % (name, "; ".join("%s %.0f g %.0f-%.0f" % (p[0], p[1] * 1e3, p[2], p[3])
                                          for p in parts)))
    print("SmartCue with insole pods: %s h" % " / ".join("%.0f" % h for _, h in
                                                        battery("SmartCue", True).values()))
    print("Sleep: %.0f uA" % (I_SLEEP * 1e3))
    print("Headset (%.0f mAh usable):" % HEADSET_MAH)
    for k, (i, h) in headset().items():
        print("  %-38s %4.0f mA, %.1f h" % (k, i, h))
    levels, r = pace(smartcue()[1][0])
    print("Pace (SmartCue; cue-ball speed = %.2f x cue speed; levels %.2f x apart, \"right\" "
          "%.0f-%.0f %% of the target):" % (r, PACE_STEP, 100 * PACE_BAND[0], 100 * PACE_BAND[1]))
    for level, (d, v_ball, v_cue, l_back, t) in levels.items():
        print("  %d  %5.1f m on the cloth, cue ball %.2f m/s, cue %.2f m/s, backswing %3.0f mm, "
              "delivery %.2f s at %.2f g" % (level, d, v_ball, v_cue, l_back, t,
                                            v_cue / t / G_ACC))

if "__main__" == __name__:
    main()
