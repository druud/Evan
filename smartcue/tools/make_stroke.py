# SmartCue stroke model: synthetic IMU strokes with known faults and pace, run through the phase
# detector of the firmware; reports per fault and level how often the detector names it, the
# pace error, and the smallest failing case.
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
R_PIVOT   = 1.0                     # m, butt to bridge: lateral motion of the butt per radian yaw
T_CONTACT = 0.001                   # s, tip-ball contact

# Stroke shape
X_ADDR    = -0.015                  # m, tip behind the ball at address
T_ADDR    = 0.5
FEATHER_N = 3
FEATHER_F = 1.5                     # Hz
FEATHER_A = 0.02                    # m, feathering stroke
T_STILL   = 0.2
T_BACK    = 0.6
T_PAUSE   = 0.4
T_REST    = 0.5
PITCH_OK  = 5.0                     # deg, butt raised
YAW_OK    = 0.03                    # deg, natural yaw in a good delivery, assumed
FOLLOW    = (0.10, 0.05)            # follow-through m = FOLLOW[0] + FOLLOW[1] * cue speed (m/s)

# Faults as injected
YAW_BAD     = 0.3                   # deg at impact
PAUSE_BAD   = 0.0
PEAK_BAD    = 1.3                   # peak speed over impact speed (slowing before the ball)
PEAK_AT     = 0.7                   # fraction of the delivery where the peak is reached
PITCH_BAD   = 15.0
FOLLOW_BAD  = 0.3                   # fraction of the good follow-through
PACE_SOFT   = 0.75
PACE_HARD   = 1.30

# Detector thresholds
T_ADDR_WIN  = 0.4                   # s of address used for offsets
IMPACT_G    = 10.0
V_STILL     = 0.03                  # m/s
PAUSE_MIN   = 0.25                  # s
ZUPT_MIN    = 0.1                   # s of pause for a zero-velocity update
YAW_MAX     = 0.1                   # deg: a pot allows 0.01-0.24 deg (make_geometry.py)
DECEL_MAX   = 0.90                  # impact speed over peak speed, below: slowed down
PITCH_MAX   = 10.0
FOLLOW_MIN  = 0.6                   # fraction of the good follow-through for the measured speed
PACE_BAND   = (0.85, 1.15)
SKIP_SPIKE  = 0.002                 # s after the impact crossing, clipped spike skipped

SIZE_BAD = {                        # injected size per fault
    "wobble":       YAW_BAD,
    "no pause":     PAUSE_BAD,
    "decelerate":   PEAK_BAD,
    "raised":       PITCH_BAD,
    "short follow": FOLLOW_BAD,
    "soft":         PACE_SOFT,
    "hard":         PACE_HARD,
}
SWEEP = {                           # fault: (sizes, unit, threshold as injected size, good size)
    "wobble":       (np.arange(0.0, 0.401, 0.02),  "deg yaw",       YAW_MAX,       YAW_OK),
    "no pause":     (np.arange(0.0, 0.501, 0.025), "s pause",       PAUSE_MIN,     T_PAUSE),
    "decelerate":   (np.arange(1.0, 1.301, 0.02),  "peak/impact",   1 / DECEL_MAX, 1.0),
    "raised":       (np.arange(0.0, 20.01, 1.0),   "deg pitch",     PITCH_MAX,     PITCH_OK),
    "short follow": (np.arange(0.2, 1.001, 0.05),  "of good",       FOLLOW_MIN,    1.0),
    "pace":         (np.arange(0.7, 1.301, 0.025), "of target",     None,          1.0),
}

FAULTS = ["good", "wobble", "no pause", "decelerate", "raised", "short follow", "soft", "hard"]
PRIORITY = ["wobble", "no pause", "decelerate", "raised", "short follow"]
LEVELS = [1, 5, 2, 3, 4]            # extremes first

def cue_speeds():
    m_s = b.smartcue()[1][0]
    levels, ratio = b.pace(m_s)
    return {k: v[2] for k, v in levels.items()}, {k: v[3] for k, v in levels.items()}, m_s

V_LEVEL, L_LEVEL, M_CUE = cue_speeds()

def synth(fault, level, rng, size=None):   # specific force (axial, up, lateral), yaw rate, truth
    sz = SIZE_BAD.get(fault) if size is None else size
    v = V_LEVEL[level] * (sz if fault in ("soft", "hard", "pace") else 1.0)
    back = L_LEVEL[level] * 1e-3
    pitch = sz if "raised" == fault else PITCH_OK
    pause = sz if "no pause" == fault else T_PAUSE
    d = back - X_ADDR               # delivery distance to the ball
    w = 2 * np.pi * FEATHER_F
    tf = np.arange(int(FEATHER_N / FEATHER_F * FS)) * DT
    n_b = int(T_BACK * FS)
    tb = np.arange(n_b) * DT
    acc = [np.zeros(int(T_ADDR * FS)),
           -FEATHER_A * w ** 2 * np.cos(w * tf) / 2,
           np.zeros(int(T_STILL * FS)),
           -back * (np.pi / T_BACK) ** 2 * np.cos(np.pi * tb / T_BACK) / 2,
           np.zeros(int(pause * FS))]
    n_pre = sum(len(x) for x in acc)
    if "decelerate" == fault and 1.0 + 1e-9 < sz:
        vp = sz * v
        d1 = PEAK_AT * d
        n1 = max(1, round(2 * d1 / vp * FS))
        n2 = max(1, round(2 * (d - d1) / (v + vp) * FS))
        acc += [np.full(n1, vp / (n1 * DT)), np.full(n2, (v - vp) / (n2 * DT))]
        n_del = n1 + n2
    else:
        n_del = max(1, round(2 * d / v * FS))
        acc.append(np.full(n_del, v / (n_del * DT)))
    dv = v * (1 + b.E_TIP) * b.M_BALL / (M_CUE + b.M_BALL)
    v_after = v - dv
    n_c = int(T_CONTACT * FS) + 1
    shape = np.sin(np.pi * np.arange(n_c) / (n_c - 1))
    spike = -dv / DT * shape / shape.sum()
    follow = (FOLLOW[0] + FOLLOW[1] * v) * (sz if "short follow" == fault else 1.0)
    n_f = max(1, round(2 * follow / v_after * FS))
    acc += [spike, np.full(n_f, -v_after / (n_f * DT)), np.zeros(int(T_REST * FS))]
    acc = np.concatenate(acc)
    i_imp = n_pre + n_del
    yaw_end = sz if "wobble" == fault else YAW_OK
    yaw = np.zeros_like(acc)
    yaw[n_pre:i_imp] = yaw_end * np.linspace(0.0, 1.0, n_del) ** 2
    yaw[i_imp:] = yaw_end
    yaw_rate = np.gradient(yaw, DT)
    lat = R_PIVOT * np.gradient(np.gradient(np.radians(yaw), DT), DT)
    th = math.radians(pitch)
    n = len(acc)
    f_ax = acc - G * math.sin(th) + rng.uniform(-ACC_BIAS, ACC_BIAS) + rng.normal(0, ACC_NOISE, n)
    f_up = np.full(n, G * math.cos(th)) + rng.uniform(-ACC_BIAS, ACC_BIAS) \
        + rng.normal(0, ACC_NOISE, n)
    f_lat = lat + rng.uniform(-ACC_BIAS, ACC_BIAS) + rng.normal(0, ACC_NOISE, n)
    g_yaw = yaw_rate + rng.uniform(-GYR_BIAS, GYR_BIAS) + rng.normal(0, GYR_NOISE, n)
    clip = FULL_G * G
    f_ax = np.clip(f_ax, -clip, clip)
    truth = {"v": v, "pause": pause, "follow": follow, "pitch": pitch,
             "clipped": bool(np.abs(spike).max() > clip)}
    return f_ax, f_up, f_lat, g_yaw, truth

def detect(f_ax, f_up, f_lat, g_yaw, level):   # the firmware's phase detector
    n0 = int(T_ADDR_WIN * FS)
    ax0 = f_ax[:n0].mean()
    pitch = math.degrees(math.atan2(-ax0, f_up[:n0].mean()))
    a = f_ax - ax0
    hits = np.nonzero(np.abs(a) > IMPACT_G * G)[0]
    if 0 == len(hits):
        return None
    i_imp = hits[0]
    v = np.cumsum(a[:i_imp]) * DT
    i_back = int(np.argmin(v))
    j = i_imp - 1
    while j > i_back and v[j] > V_STILL:
        j -= 1
    d0 = j
    while j > i_back and abs(v[j]) <= V_STILL:
        j -= 1
    pause = (d0 - j) * DT
    p0 = j + 1
    if pause >= ZUPT_MIN:           # zero-velocity update: middle half of the pause
        q = (d0 - p0) // 4
        c = (p0 + d0) // 2
        v_del = np.cumsum(a[c:i_imp] - a[p0 + q:d0 - q].mean()) * DT
        v_del = v_del[d0 - c:]
    else:
        v_del = v[d0:]
    v_imp = v_del[-1]
    v_peak = v_del.max()
    yaw = np.cumsum(g_yaw[d0:i_imp] - g_yaw[:n0].mean()) * DT
    yaw_max = float(np.abs(yaw).max())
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
    pace = "soft" if r < PACE_BAND[0] else "hard" if r > PACE_BAND[1] else "right"
    top = next((f for f in PRIORITY if f in faults), "good")
    return {"top": top, "faults": faults, "pace": pace, "v": float(v_imp), "pause": pause,
            "follow": follow, "pitch": pitch, "yaw": yaw_max}

def expected(fault):                # (top fault, pace) the detector should report
    if fault in ("soft", "hard"):
        return "good", fault
    return fault, "right"

def run_case(fault, level, seed, size=None):
    k = FAULTS.index(fault) if fault in FAULTS else len(FAULTS)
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

def sweep(seeds):                   # detection rate per size, over all levels
    print("Sweep: %d strokes per size (%d per level)" % (seeds * len(LEVELS), seeds))
    for fault, (sizes, unit, thr, good) in SWEEP.items():
        rows = {}
        for size in sizes:
            got = []
            for level in LEVELS:
                for seed in range(seeds):
                    r, _ = run_case(fault, level, seed, float(size))
                    got.append(r["pace"] if "pace" == fault else fault in r["faults"])
            rows[float(size)] = got
        print("%s (%s):" % (fault, unit))
        if "pace" == fault:
            for name in ("soft", "hard"):
                rates = [np.mean([name == g for g in rows[z]]) for z in rows]
                line_rates(list(rows), rates)
                gi = min(range(len(rows)), key=lambda i: abs(list(rows)[i] - good))
                print("  %s: 50 %% at %.3f, 10-90 %% over %.3f-%.3f; named at the target: %.0f %%"
                      % ((name, crossing(list(rows), rates)) + band(list(rows), rates)
                         + (100 * rates[gi],)))
        else:
            rates = [np.mean(rows[z]) for z in rows]
            line_rates(list(rows), rates)
            gi = min(range(len(rows)), key=lambda i: abs(list(rows)[i] - good))
            print("  50 %% at %.3f (threshold %.3f), 10-90 %% over %.3f-%.3f; false alarm at the "
                  "good size %.2f: %.0f %%" % ((crossing(list(rows), rates), thr)
                                              + band(list(rows), rates)
                                              + (good, 100 * rates[gi])))

def line_rates(sizes, rates):       # sizes and rates in rows of 11
    for i in range(0, len(sizes), 11):
        print("  size " + " ".join("%6.3f" % z for z in sizes[i:i + 11]))
        print("  %    " + " ".join("%6.0f" % (100 * r) for r in rates[i:i + 11]))

def main():
    one = os.environ.get("STROKE_CASE")
    if one:
        fault, level, seed = one.split(",")
        r, truth = run_case(fault, int(level), int(seed))
        print("truth:", truth)
        print("detected:", r)
        return
    seeds = int(os.environ.get("STROKE_SEEDS", "10"))
    if os.environ.get("STROKE_SWEEP"):
        sweep(seeds)
        return
    print("Cue %.0f g; %d strokes per case; levels in order %s" % (M_CUE * 1e3, seeds, LEVELS))
    print("%-13s %5s %6s %6s %9s %9s  %s" % ("fault", "level", "top ok", "pace ok", "v err %",
                                              "max err %", "clipped"))
    fails = []
    for fault in FAULTS:
        want_top, want_pace = expected(fault)
        for level in LEVELS:
            ok_top = ok_pace = 0
            errs = []
            clipped = False
            for seed in range(seeds):
                r, truth = run_case(fault, level, seed)
                clipped = clipped or truth["clipped"]
                if r is None:
                    fails.append((fault, level, seed, "no impact found", None))
                    continue
                e = 100 * (r["v"] / truth["v"] - 1)
                errs.append(e)
                ok_top += want_top == r["top"]
                ok_pace += want_pace == r["pace"]
                if want_top != r["top"] or want_pace != r["pace"]:
                    fails.append((fault, level, seed, "%s/%s" % (r["top"], r["pace"]), r))
            e = np.array(errs) if errs else np.array([np.nan])
            print("%-13s %5d %3d/%-2d %3d/%-2d %9.1f %9.1f  %s"
                  % (fault, level, ok_top, seeds, ok_pace, seeds, e.mean(), np.abs(e).max(),
                     "yes" if clipped else "no"))
    print("Failures: %d" % len(fails))
    if fails:
        fault, level, seed, got, r = min(fails, key=lambda f: (f[1], f[2]))
        print("Smallest: %s, level %d, seed %d -> %s" % (fault, level, seed, got))
        if r:
            print("  measured: v %.3f m/s, pause %.2f s, follow %.3f m, pitch %.1f deg, "
                  "yaw %.2f deg" % (r["v"], r["pause"], r["follow"], r["pitch"], r["yaw"]))
        print("  rerun: STROKE_CASE='%s,%d,%d' python3 make_stroke.py" % (fault, level, seed))

if "__main__" == __name__:
    main()
