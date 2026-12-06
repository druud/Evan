# SmartCue stroke model: synthetic IMU strokes with known faults and pace, run through the phase
# detector of the firmware; reports per fault and level how often the detector names it, the
# pace error, and the smallest failing case.
# Good strokes vary within natural ranges (pause, elevation, yaw, backswing, delivery shape,
# follow-through); the butt pitches about the bridge in the backswing and the delivery; sensor
# biases drift. Faults are injected alone and in pairs; a palm tap on the butt must not count
# as a shot.
# Env: STROKE_SEEDS (strokes per case, default 10), STROKE_CASE ("fault,level,seed": one case,
# with its phases printed), STROKE_SWEEP=1 (detection rate over the size of each fault).
import math
import os
import numpy as np
import make_budget as b

FS        = 3330.0                  # Hz, IMU rate during a stroke
DT        = 1.0 / FS
G         = 9.81
FULL_G    = 32.0                    # accelerometer range, g
ACC_NOISE = 0.03                    # m/s^2 rms per sample (about 70 ug/sqrt(Hz))
GYR_NOISE = 0.15                    # deg/s rms per sample
ACC_BIAS  = 0.20                    # m/s^2, largest bias per axis
GYR_BIAS  = 1.0                     # deg/s, largest bias
ACC_DRIFT = 0.002                   # m/s^2 per s, largest bias drift, assumed
GYR_DRIFT = 0.002                   # deg/s per s, largest bias drift, assumed
R_PIVOT   = 1.0                     # m, butt to bridge
T_CONTACT = 0.001                   # s, tip-ball contact
RING_F    = 1200.0                  # Hz, ringing of the cue after impact, assumed
RING_T    = 0.003                   # s, decay of the ringing
RING_A    = 0.5                     # ringing amplitude over the impact peak
TAP_G     = 15.0                    # g, palm tap on the butt (Basic's level taps)
TAP_T     = 0.002                   # s

# Stroke shape: (low, high) ranges of a natural good stroke; the middle is the nominal stroke
X_ADDR    = -0.015                  # m, tip behind the ball at address
T_ADDR    = 0.5
FEATHER_N = 3
FEATHER_F = 1.5                     # Hz
FEATHER_A = (0.01, 0.03)            # m, feathering stroke
FEATHER_YAW = (-0.03, 0.03)         # deg, sway of the heading while feathering
T_STILL   = 0.2
T_BACK    = (0.5, 0.8)              # s
BACK      = (0.9, 1.3)              # backswing over the level's
T_PAUSE   = (0.3, 0.6)              # s
T_REST    = 0.5
PITCH_OK  = (3.0, 8.0)              # deg, butt raised at address
PITCH_SWING = (-2.0, 2.0)           # deg of pitch change in the backswing, and in the delivery
YAW_OK    = (0.0, 0.08)             # deg off the feathering line at impact
SHAPE     = (-0.5, 0.5)             # delivery: acceleration slope, -: falling, +: rising
FOLLOW    = (0.10, 0.05)            # follow-through m = FOLLOW[0] + FOLLOW[1] * cue speed (m/s)
FOLLOW_OK = (0.8, 1.2)              # of that

# Faults as injected
YAW_BAD     = 0.3                   # deg at impact, growing in the delivery
OFF_BAD     = 0.3                   # deg, heading left in the backswing, delivered parallel
PAUSE_BAD   = 0.0
PEAK_BAD    = 1.3                   # peak speed over impact speed (slowing before the ball)
PEAK_AT     = 0.7                   # fraction of the delivery where the peak is reached
PITCH_BAD   = 15.0
FOLLOW_BAD  = 0.3                   # fraction of the good follow-through
PACE_SOFT   = 0.70
PACE_HARD   = 1.30

# Detector thresholds
T_ADDR_WIN  = 0.4                   # s of address used for offsets
IMPACT_G    = 10.0
V_STILL     = 0.03                  # m/s
V_SHOT_MIN  = 0.1                   # m/s cue speed just before impact at least: else a tap
PAUSE_MIN   = 0.25                  # s
ZUPT_MIN    = 0.1                   # s of pause for a zero-velocity update
ZUPT_A      = 0.05                  # m/s^2, mean acceleration in mid-pause at most for it
YAW_MAX     = 0.1                   # deg off the feathering line in the delivery
DECEL_MAX   = 0.90                  # impact speed over peak speed, below: slowed down
PITCH_MAX   = 10.0                  # deg, cue elevation at address
FOLLOW_MIN  = 0.6                   # fraction of the good follow-through for the measured speed
PACE_BAND   = b.PACE_BAND
SKIP_SPIKE  = 0.002                 # s after the impact crossing, clipped spike skipped

SIZE_BAD = {                        # injected size per fault
    "wobble":       YAW_BAD,
    "off line":     OFF_BAD,
    "no pause":     PAUSE_BAD,
    "decelerate":   PEAK_BAD,
    "raised":       PITCH_BAD,
    "short follow": FOLLOW_BAD,
    "soft":         PACE_SOFT,
    "hard":         PACE_HARD,
}

def grid(lo, hi, step, thr, fine):  # coarse grid plus a fine one within 25 % of the threshold
    g = np.arange(lo, hi + step / 2, step)
    f = np.arange(thr * 0.75, thr * 1.25 + fine / 2, fine)
    return np.unique(np.round(np.concatenate([g, f[(f >= lo) & (f <= hi)]]), 6))

SWEEP = {                           # fault: (sizes, unit, threshold as injected size, good size)
    "wobble":       (grid(0.0, 0.3, 0.02, YAW_MAX, 0.004), "deg yaw", YAW_MAX, np.mean(YAW_OK)),
    "no pause":     (grid(0.0, 0.5, 0.025, PAUSE_MIN, 0.01), "s pause", PAUSE_MIN,
                     np.mean(T_PAUSE)),
    "decelerate":   (grid(1.0, 1.3, 0.02, 1 / DECEL_MAX, 0.004), "peak/impact", 1 / DECEL_MAX,
                     1.0),
    "raised":       (grid(0.0, 20.0, 1.0, PITCH_MAX, 0.2), "deg pitch", PITCH_MAX,
                     np.mean(PITCH_OK)),
    "short follow": (grid(0.2, 1.0, 0.05, FOLLOW_MIN, 0.01), "of good", FOLLOW_MIN, 1.0),
    "pace":         (np.round(np.arange(0.6, 1.401, 0.01), 3), "of target", None, 1.0),
}

FAULTS = ["good", "wobble", "off line", "no pause", "decelerate", "raised", "short follow",
          "soft", "hard", "tap"]
MIXED = ["no pause+raised", "wobble+short follow", "decelerate+soft", "off line+hard"]
PRIORITY = ["wobble", "no pause", "decelerate", "raised", "short follow"]
NAMED = {"off line": "wobble"}      # injected fault: name the detector gives
LEVELS = [1, 5, 2, 3, 4]            # extremes first

def cue_speeds():
    m_s = b.smartcue()[1][0]
    levels, ratio = b.pace(m_s)
    return {k: v[2] for k, v in levels.items()}, {k: v[3] for k, v in levels.items()}, m_s

V_LEVEL, L_LEVEL, M_CUE = cue_speeds()

def smooth(n):                      # 0 to 1 over n samples, zero slope at both ends
    x = (np.arange(n) + 0.5) / max(1, n)
    return x * x * (3 - 2 * x)

def synth(fault, level, rng, size=None):
    # specific force (axial, up, lateral, m/s^2), yaw and pitch rate (deg/s), truth
    faults = fault.split("+")
    sz = {f: (SIZE_BAD.get(f) if size is None else size) for f in faults}
    u = lambda r: rng.uniform(*r)
    v = V_LEVEL[level]
    for f in ("soft", "hard", "pace"):
        if f in sz:
            v *= sz[f]
    back = L_LEVEL[level] * 1e-3 * u(BACK)
    t_back = u(T_BACK)
    pitch0 = sz.get("raised", u(PITCH_OK))
    pause = sz.get("no pause", u(T_PAUSE))
    d = back - X_ADDR               # delivery distance to the ball
    w = 2 * np.pi * FEATHER_F
    tf = np.arange(int(FEATHER_N / FEATHER_F * FS)) * DT
    n_b = int(t_back * FS)
    tb = np.arange(n_b) * DT
    acc = [np.zeros(int(T_ADDR * FS)),
           -u(FEATHER_A) * w ** 2 * np.cos(w * tf) / 2,
           np.zeros(int(T_STILL * FS))]
    i_back0 = sum(len(x) for x in acc)
    tap = "tap" in sz
    if not tap:
        acc += [-back * (np.pi / t_back) ** 2 * np.cos(np.pi * tb / t_back) / 2,
                np.zeros(int(pause * FS))]
    n_pre = sum(len(x) for x in acc)
    if tap:
        n_del = 0
    elif "decelerate" in sz and 1.0 + 1e-9 < sz["decelerate"]:
        vp = sz["decelerate"] * v
        d1 = PEAK_AT * d
        n1 = max(1, round(2 * d1 / vp * FS))
        n2 = max(1, round(2 * (d - d1) / (v + vp) * FS))
        acc += [np.full(n1, vp / (n1 * DT)), np.full(n2, (v - vp) / (n2 * DT))]
        n_del = n1 + n2
    else:
        k = u(SHAPE)
        n_del = max(1, round(d / (v * (0.5 - k / 6)) * FS))
        x = (np.arange(n_del) + 0.5) / n_del
        acc.append(v / (n_del * DT) * (1 + k * (2 * x - 1)))
    i_imp = n_pre + n_del
    if tap:
        n_c = int(TAP_T * FS) + 1
        shape = np.sin(np.pi * np.arange(n_c) / (n_c - 1))
        acc += [TAP_G * G * shape, np.zeros(int(T_REST * FS) * 2)]
        follow = 0.0
        v_after = 0.0
        spike = shape
    else:
        dv = v * (1 + b.E_TIP) * b.M_BALL / (M_CUE + b.M_BALL)
        v_after = v - dv
        n_c = int(T_CONTACT * FS) + 1
        shape = np.sin(np.pi * np.arange(n_c) / (n_c - 1))
        spike = -dv / DT * shape / shape.sum()
        follow = (FOLLOW[0] + FOLLOW[1] * v) * sz.get("short follow", u(FOLLOW_OK))
        n_f = max(1, round(2 * follow / v_after * FS))
        brake = np.full(n_f, -v_after / (n_f * DT))
        tr = np.arange(n_f) * DT
        brake += RING_A * spike.min() * np.sin(2 * np.pi * RING_F * tr) * np.exp(-tr / RING_T)
        acc += [spike, brake, np.zeros(int(T_REST * FS))]
    acc = np.concatenate(acc)
    n = len(acc)
    # Heading: sway while feathering; off line from the backswing on; wobble in the delivery
    yaw = np.zeros(n)
    i_f0, i_f1 = int(T_ADDR * FS), int(T_ADDR * FS) + len(tf)
    yaw[i_f0:i_f1] = u(FEATHER_YAW) * np.sin(w * tf)
    if "off line" in sz:
        yaw[i_back0:i_back0 + n_b] = sz["off line"] * smooth(n_b)
        yaw[i_back0 + n_b:] = sz["off line"]
    if not tap:
        yaw_end = sz.get("wobble", u(YAW_OK) * (1 if rng.uniform(-1, 1) >= 0 else -1))
        yaw[n_pre:i_imp] += yaw_end * np.linspace(0.0, 1.0, n_del) ** 2
        yaw[i_imp:] += yaw_end
    yaw_rate = np.gradient(yaw, DT)
    lat = R_PIVOT * np.gradient(np.gradient(np.radians(yaw), DT), DT)
    # Pitch about the bridge: changes in the backswing, and again in the delivery
    theta = np.full(n, pitch0)
    if not tap:
        p1, p2 = u(PITCH_SWING), u(PITCH_SWING)
        theta[i_back0:i_back0 + n_b] += p1 * smooth(n_b)
        theta[i_back0 + n_b:] += p1
        theta[n_pre:i_imp] += (p2 - p1) * smooth(n_del)
        theta[i_imp:] += p2 - p1
    th = np.radians(theta)
    om = np.gradient(th, DT)
    t = np.arange(n) * DT
    drift = lambda r: rng.uniform(-r, r) * t
    f_ax = (acc - G * np.sin(th) + R_PIVOT * om ** 2 + rng.uniform(-ACC_BIAS, ACC_BIAS)
            + drift(ACC_DRIFT) + rng.normal(0, ACC_NOISE, n))
    f_up = (G * np.cos(th) + R_PIVOT * np.gradient(om, DT) + rng.uniform(-ACC_BIAS, ACC_BIAS)
            + drift(ACC_DRIFT) + rng.normal(0, ACC_NOISE, n))
    f_lat = lat + rng.uniform(-ACC_BIAS, ACC_BIAS) + drift(ACC_DRIFT) + rng.normal(0, ACC_NOISE, n)
    g_yaw = (yaw_rate + rng.uniform(-GYR_BIAS, GYR_BIAS) + drift(GYR_DRIFT)
             + rng.normal(0, GYR_NOISE, n))
    g_pitch = (np.degrees(om) + rng.uniform(-GYR_BIAS, GYR_BIAS) + drift(GYR_DRIFT)
               + rng.normal(0, GYR_NOISE, n))
    clip = FULL_G * G
    f_ax = np.clip(f_ax, -clip, clip)
    truth = {"v": 0.0 if tap else v, "pause": pause, "follow": follow, "pitch": pitch0,
             "clipped": bool(np.abs(acc).max() > clip), "acc": acc, "yaw": yaw}
    return f_ax, f_up, f_lat, g_yaw, g_pitch, truth

def detect(f_ax, f_up, f_lat, g_yaw, g_pitch, level):   # the firmware's phase detector
    n0 = int(T_ADDR_WIN * FS)
    ax0 = f_ax[:n0].mean()
    th0 = math.atan2(-ax0, f_up[:n0].mean())
    pitch = math.degrees(th0)
    th = th0 + np.radians(np.cumsum(g_pitch - g_pitch[:n0].mean()) * DT)
    a = f_ax - ax0 + G * (np.sin(th) - math.sin(th0))       # gravity follows the pitch
    hits = np.nonzero(np.abs(f_ax - ax0) > IMPACT_G * G)[0]
    if 0 == len(hits):
        return None
    i_imp = hits[0]
    if i_imp < 2:
        return None
    v = np.cumsum(a[:i_imp]) * DT
    if v[-1] < V_SHOT_MIN:          # cue at rest before the spike: a tap, not a shot
        return None
    i_back = int(np.argmin(v))
    j = i_back
    while j > n0 and v[j] < -V_STILL:
        j -= 1
    b0 = max(j, n0)                 # start of the backswing
    j = i_imp - 1
    while j > i_back and v[j] > V_STILL:
        j -= 1
    d0 = j
    while j > i_back and abs(v[j]) <= V_STILL:
        j -= 1
    pause = (d0 - j) * DT
    p0 = j + 1
    q = (d0 - p0) // 4
    c = (p0 + d0) // 2
    bias = a[p0 + q:d0 - q].mean() if pause >= ZUPT_MIN else math.inf
    if abs(bias) <= ZUPT_A:         # zero-velocity update: middle half of the pause
        v_del = np.cumsum(a[c:i_imp] - bias) * DT
        v_del = v_del[d0 - c:]
    else:
        v_del = v[d0:]
    v_imp = v_del[-1]
    v_peak = v_del.max()
    psi = np.cumsum(g_yaw[:i_imp] - g_yaw[:n0].mean()) * DT
    line = psi[:b0].mean()          # heading held at address and while feathering
    yaw_max = float(np.abs(psi[d0:i_imp] - line).max())
    k0 = i_imp + int(SKIP_SPIKE * FS)
    v_back = -np.cumsum(a[k0:][::-1])[::-1] * DT    # from rest at the end, backwards
    follow = float(np.sum(np.clip(v_back, 0.0, None)) * DT)
    faults = []
    if yaw_max > YAW_MAX:
        faults.append("wobble")
    if pause < PAUSE_MIN:
        faults.append("no pause")
    if v_imp < DECEL_MAX * v_peak:
        faults.append("decelerate")
    if pitch > PITCH_MAX:
        faults.append("raised")
    if follow < FOLLOW_MIN * (FOLLOW[0] + FOLLOW[1] * v_imp):
        faults.append("short follow")
    r = v_imp / V_LEVEL[level]
    pace = "soft" if r < PACE_BAND[0] else \
        "hard" if r > PACE_BAND[1] and level < b.N_LEVELS else "right"
    top = next((f for f in PRIORITY if f in faults), "good")
    return {"top": top, "faults": faults, "pace": pace, "v": float(v_imp), "pause": pause,
            "follow": follow, "pitch": pitch, "yaw": yaw_max}

def expected(fault, level):         # (top fault, pace) the detector should report; None: no shot
    parts = fault.split("+")
    if "tap" in parts:
        return None
    named = [NAMED.get(f, f) for f in parts]
    top = next((f for f in PRIORITY if f in named), "good")
    pace = "soft" if "soft" in parts else "hard" if "hard" in parts else "right"
    if "hard" == pace and b.N_LEVELS == level:
        pace = "right"              # the top level is open above
    return top, pace

def run_case(fault, level, seed, size=None):
    cases = FAULTS + MIXED
    k = cases.index(fault) if fault in cases else len(cases)
    rng = np.random.default_rng(1000003 * seed + 101 * level + k)
    *sig, truth = synth(fault, level, rng, size)
    return detect(*sig, level), truth

def crossing(sizes, rates, level=0.5):   # first size where the rate crosses level, interpolated
    for i in range(1, len(sizes)):
        r0, r1 = rates[i - 1], rates[i]
        if (r0 - level) * (r1 - level) <= 0 and r0 != r1:
            return sizes[i - 1] + (level - r0) * (sizes[i] - sizes[i - 1]) / (r1 - r0)
    return float("nan")

def band(sizes, rates):             # sizes where the rate crosses 10 % and 90 %, low to high
    lo, hi = crossing(sizes, rates, 0.1), crossing(sizes, rates, 0.9)
    return min(lo, hi), max(lo, hi)

def sweep_rates(fault, sizes, seeds, levels=LEVELS):   # size: detections over levels and seeds
    rows = {}
    for size in sizes:
        got = []
        for level in levels:
            for seed in range(seeds):
                r, _ = run_case(fault, level, seed, float(size))
                if "pace" == fault:
                    got.append(r["pace"] if b.N_LEVELS != level else
                               ("soft" if "soft" == r["pace"] else "-"))
                else:
                    got.append(fault in r["faults"])
        rows[float(size)] = got
    return rows

def sweep(seeds):                   # detection rate per size, over all levels
    print("Sweep: %d strokes per size (%d per level); pace hard over levels 1-%d (the top "
          "level is open above)" % (seeds * len(LEVELS), seeds, b.N_LEVELS - 1))
    for fault, (sizes, unit, thr, good) in SWEEP.items():
        rows = sweep_rates(fault, sizes, seeds)
        zs = list(rows)
        print("%s (%s):" % (fault, unit))
        if "pace" == fault:
            for name in ("soft", "hard"):
                rates = [np.mean([name == g for g in rows[z] if "-" != g]) for z in zs]
                line_rates(zs, rates)
                gi = min(range(len(zs)), key=lambda i: abs(zs[i] - good))
                print("  %s: 50 %% at %.3f, 10-90 %% over %.3f-%.3f; named at the target: %.0f %%"
                      % ((name, crossing(zs, rates)) + band(zs, rates) + (100 * rates[gi],)))
        else:
            rates = [np.mean(rows[z]) for z in zs]
            line_rates(zs, rates)
            print("  50 %% at %.3f (threshold %.3f), 10-90 %% over %.3f-%.3f"
                  % ((crossing(zs, rates), thr) + band(zs, rates)))

def line_rates(sizes, rates):       # sizes and rates in rows of 11
    for i in range(0, len(sizes), 11):
        print("  size " + " ".join("%6.3f" % z for z in sizes[i:i + 11]))
        print("  %    " + " ".join("%6.0f" % (100 * r) for r in rates[i:i + 11]))

def main():
    one = os.environ.get("STROKE_CASE")
    if one:
        fault, level, seed = one.split(",")
        r, truth = run_case(fault, int(level), int(seed))
        print("truth:", {k: v for k, v in truth.items() if k not in ("acc", "yaw")})
        print("detected:", r)
        return
    seeds = int(os.environ.get("STROKE_SEEDS", "10"))
    if os.environ.get("STROKE_SWEEP"):
        sweep(seeds)
        return
    print("Cue %.0f g; %d strokes per case; levels in order %s" % (M_CUE * 1e3, seeds, LEVELS))
    print("%-20s %5s %6s %6s %9s %9s  %s" % ("fault", "level", "top ok", "pace ok", "v err %",
                                              "max err %", "clipped"))
    fails = []
    worst = {}
    for fault in FAULTS + MIXED:
        for level in LEVELS:
            want = expected(fault, level)
            ok_top = ok_pace = 0
            errs = []
            clipped = False
            for seed in range(seeds):
                r, truth = run_case(fault, level, seed)
                clipped = clipped or truth["clipped"]
                if want is None:
                    ok_top += r is None
                    ok_pace += r is None
                    if r is not None:
                        fails.append((fault, level, seed, "shot from a tap", r))
                    continue
                if r is None:
                    fails.append((fault, level, seed, "no shot found", None))
                    continue
                e = 100 * (r["v"] / truth["v"] - 1)
                errs.append(e)
                ok_top += want[0] == r["top"]
                ok_pace += want[1] == r["pace"]
                if (want[0], want[1]) != (r["top"], r["pace"]):
                    fails.append((fault, level, seed, "%s/%s" % (r["top"], r["pace"]), r))
            e = np.array(errs) if errs else np.array([np.nan])
            if errs:
                worst[level] = max(worst.get(level, 0.0), float(np.abs(e).max()))
            print("%-20s %5d %3d/%-2d %3d/%-2d %9.1f %9.1f  %s"
                  % (fault, level, ok_top, seeds, ok_pace, seeds, e.mean(), np.abs(e).max(),
                     "yes" if clipped else "no"))
    print("Largest speed error per level: " + ", ".join("%d: %.1f %%" % (k, worst[k])
                                                        for k in sorted(worst)))
    print("Failures: %d of %d" % (len(fails), seeds * len(LEVELS) * len(FAULTS + MIXED)))
    for fault, level, seed, got, r in sorted(fails, key=lambda f: (f[0], f[1], f[2]))[:20]:
        msg = "  %s, level %d, seed %d -> %s" % (fault, level, seed, got)
        if r:
            msg += " (v %.3f, pause %.2f s, follow %.3f m, pitch %.1f, yaw %.3f)" % (
                r["v"], r["pause"], r["follow"], r["pitch"], r["yaw"])
        print(msg)
    if fails:
        fault, level, seed = fails[0][:3]
        print("  rerun: STROKE_CASE='%s,%d,%d' python3 make_stroke.py" % (fault, level, seed))

if "__main__" == __name__:
    main()
