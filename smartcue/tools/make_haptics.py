# SmartCue haptic patterns per actuator layout: every signal as amplitude steps per channel,
# checked against assumed perception limits and against the buzz budget of make_budget.py.
# Layouts: two coin LRAs (rear, front), one axial actuator (amplitude, and direction: +1 pull
# forward, -1 pull back, 0 plain vibration; a pull needs an asymmetric waveform, so a waveform
# driver, not the DRV2605L's amplitude steps), one coin LRA (Basic).
# Writes ../data/haptic_<layout>.csv: pattern, t_ms, channels (amplitude; axial: and direction).
# Env: HAPTIC_CONTROL=1 runs the checks on planted problems instead.
import os
import numpy as np
import make_budget as b

STEP      = 5                       # ms per amplitude step (driver in real-time playback mode)
TAP_MIN   = 20                      # ms, shortest pulse that is felt, assumed
GAP_MIN   = 60                      # ms between pulses on one channel to feel them apart, assumed
AMP_MIN   = 0.10                    # weakest amplitude that is felt, assumed
LONG_MS   = 80                      # pulses from this length on feel long, assumed
RATE_APART = 1.2                    # pulse periods this far apart feel different, assumed
AMP_APART = 1.3                     # amplitudes this far apart feel different, assumed
AFTER_MAX = 1000                    # ms, longest after-shot sequence
AFTER_GAP = 300                     # ms between the stroke pattern and the pace result

# Segment: (side "R", "F" or "RF", start ms, length ms, envelope, amplitude)
# Envelopes: flat, up (0 to amplitude), down (amplitude to 0), smooth (raised cosine)
COMMON = {
    "ready":          [("RF", 0, 20, "flat", 0.4)],
    "deliver":        [("RF", 0, 20, "flat", 1.0)],
    "good":           [("RF", 0, 400, "smooth", 0.7)],
    "wobble":         [("RF", 0, 50, "flat", 0.9), ("RF", 150, 50, "flat", 0.9)],
    "no pause":       [("RF", t, 40, "flat", 0.9) for t in (0, 120, 240)],
    "decelerate":     [("RF", 0, 400, "down", 1.0)],
    "raised":         [("RF", 0, 400, "up", 1.0)],
}
SIDED = {                           # two coin LRAs or one axial LRA
    "in zone":        [("RF", 0, 25, "flat", 0.8)],
    "pace hard":      [("R", 0, 250, "flat", 0.8)],
    "pace soft":      [("F", 0, 250, "flat", 0.8)],
    "pace right":     [("RF", 0, 80, "flat", 0.6)],
    "hand back":      [("F", t, 40, "flat", 0.6) for t in (0, 200, 400)],
    "hand forward":   [("R", t, 40, "flat", 0.6) for t in (0, 200, 400)],
    "roll":           [("F" if 0 == i % 2 else "R", 120 * i, 60, "flat", 0.7)
                       for i in range(6)],
}
BASIC = {                           # one coin LRA
    "pace hard":      [("RF", 0, 300, "flat", 1.0)],
    "pace soft":      [("RF", 80 * i, 20, "flat", 0.8) for i in range(4)],
    "pace right":     [("RF", 0, 30, "flat", 0.6)],
    "roll":           [("RF", 0, 600, "smooth", 0.5)],
}
for n in range(1, 6):               # level set (roll or taps), contact thickness (rangefinder)
    BASIC["level %d" % n] = [("RF", 120 * i, 30, "flat", 0.6) for i in range(n)]
    BASIC["thickness %d" % n] = [("RF", 200 * i, 120, "flat", 0.6) for i in range(n)]

STROKE = ["good", "wobble", "no pause", "decelerate", "raised"]
PACE_R = ["pace hard", "pace soft", "pace right"]
GROUPS = {
    "two coin": {"after-shot stroke": STROKE, "pace result": PACE_R,
                 "hold": ["hand back", "hand forward", "roll", "in zone"],
                 "pace rhythm": ["pace rhythm %d" % n for n in range(1, 6)]},
    "axial":    {"after-shot stroke": STROKE, "pace result": PACE_R,
                 "hold": ["hand back", "hand forward", "roll", "in zone"],
                 "pace rhythm": ["pace rhythm %d" % n for n in range(1, 6)]},
    "basic":    {"after-shot stroke": STROKE, "pace result": PACE_R,
                 "level and thickness": ["level %d" % n for n in range(1, 6)]
                 + ["thickness %d" % n for n in range(1, 6)],
                 "pace rhythm": ["pace rhythm %d" % n for n in range(1, 6)]},
}
VARIANT = {"two coin": "SmartCue", "axial": "SmartCue, axial LRA", "basic": "Basic"}

# Pace rhythm at address
RHYTHM_LEN    = 1500                # ms
RHYTHM_PULSE  = 40                  # ms
RHYTHM_PERIOD = (600, 100)          # ms at level 1, less per level
RHYTHM_AMP    = (0.3, 0.15)         # amplitude at level 1, more per level

# Grip too tight (two coin, axial): amplitude by pressure between the relaxed and tight hold
GRIP_AMP = 0.35
GRIP_FADE_DEMO = 1500               # ms, pressure falling from tight to relaxed

# Learn mode per shot, novice, assumed: share of shots with each signal
SHARE = {"grip": 1.0, "hand": 0.3, "roll": 0.2, "in zone": 0.5, "level": 0.1,
         "thickness": 0.0}
GRIP_MEAN = (1000, 0.25)            # ms and mean amplitude of the grip buzz per shot, assumed

def rhythm(level):
    period = RHYTHM_PERIOD[0] - RHYTHM_PERIOD[1] * (level - 1)
    amp = RHYTHM_AMP[0] + RHYTHM_AMP[1] * (level - 1)
    return [("RF", t, RHYTHM_PULSE, "flat", amp) for t in range(0, RHYTHM_LEN, period)]

def grip_amp(p):                    # p: 0 relaxed, 1 tight
    a = GRIP_AMP * min(1.0, max(0.0, p))
    return a if a >= AMP_MIN else 0.0

def envelope(env, k, amp):
    x = (np.arange(k) + 0.5) / k
    return {"flat": np.ones(k), "up": x, "down": 1 - x,
            "smooth": (1 - np.cos(2 * np.pi * x)) / 2}[env] * amp

def render(segments, layout):       # steps: (n, channels)
    end = max(s + n for _, s, n, _, _ in segments)
    ch = 2 if "two coin" == layout else 1
    out = np.zeros((end // STEP, ch))
    for side, s, n, env, amp in segments:
        k = n // STEP
        e = envelope(env, k, amp)
        sl = slice(s // STEP, s // STEP + k)
        if "two coin" == layout:
            for j, c in enumerate("RF"):
                if c in side:
                    out[sl, j] = np.maximum(out[sl, j], e)
        elif "axial" == layout:
            out[sl, 0] = np.maximum(out[sl, 0], e)
        else:
            out[sl, 0] = np.maximum(out[sl, 0], e)
    return out

def pulses(col):                    # (start, length) in ms of each run with drive
    on = np.concatenate([[0], (np.abs(col) > 0).astype(int), [0]])
    d = np.diff(on)
    return [(int(a) * STEP, int(z - a) * STEP) for a, z in zip(np.nonzero(1 == d)[0],
                                                             np.nonzero(-1 == d)[0])]

def drive(steps):                   # full-drive seconds of one LRA, over all channels
    return float(np.abs(steps).sum()) * STEP / 1000

def signature(steps):               # what the hand tells apart: pulses, shape, length
    sig = []
    for j in range(steps.shape[1]):
        col = steps[:, j]
        ps = pulses(col)
        shape = ""
        if ps:
            a, n = max(ps, key=lambda p: p[1])
            seg = np.abs(col[a // STEP:(a + n) // STEP])
            k = len(seg) // 3
            if k and seg[:k].mean() < 0.7 * seg[-k:].mean():
                shape = "up"
            elif k and seg[-k:].mean() < 0.7 * seg[:k].mean():
                shape = "down"
            elif k and seg[k:2 * k].mean() > 1.3 * max(seg[:k].mean(), seg[-k:].mean()):
                shape = "swell"
            shape += " long" if n >= LONG_MS else " short"
        sig.append((len(ps), shape))
    return tuple(sig)

def rate_amp(steps):                # mean pulse period ms (0: one pulse) and largest amplitude
    ps = pulses(np.abs(steps).max(axis=1))
    period = (ps[-1][0] - ps[0][0]) / (len(ps) - 1) if len(ps) > 1 else 0.0
    return period, float(np.abs(steps).max())

def alike(a, b, sig_a, sig_b):      # same pulses and shape, rate and amplitude close
    if sig_a != sig_b:
        return False
    (pa, aa), (pb, ab) = rate_amp(a), rate_amp(b)
    rate_close = (0 == pa == pb) or (pa and pb and max(pa, pb) / min(pa, pb) < RATE_APART)
    return bool(rate_close and max(aa, ab) / min(aa, ab) < AMP_APART)

def check(name, steps, problems, layout):
    for j in range(steps.shape[1]):
        ps = pulses(steps[:, j])
        for a, n in ps:
            if n < TAP_MIN:
                problems.append("%s %s: pulse at %d ms is %d ms (< %d)"
                                % (layout, name, a, n, TAP_MIN))
        for (a0, n0), (a1, _) in zip(ps, ps[1:]):
            if a1 - a0 - n0 < GAP_MIN:
                problems.append("%s %s: gap at %d ms is %d ms (< %d)"
                                % (layout, name, a0 + n0, a1 - a0 - n0, GAP_MIN))
        nz = np.abs(steps[:, j])[np.abs(steps[:, j]) > 0]
        if len(nz) and nz.max() < AMP_MIN:
            problems.append("%s %s: never above %.2f" % (layout, name, AMP_MIN))

def patterns(layout):               # name: segments
    p = dict(COMMON)
    p.update(BASIC if "basic" == layout else SIDED)
    for level in range(1, 6):
        p["pace rhythm %d" % level] = rhythm(level)
    return p

def axial_direction(segments):      # +1 forward pull, -1 back pull, 0 plain
    sides = {s[0] for s in segments}
    if sides == {"F"}:
        return 1
    if sides == {"R"}:
        return -1
    return 0

def check_group(layout, group, names, table, pats, problems):
    sigs = {}
    for name in names:
        sig = signature(table[name])
        if "axial" == layout:
            sig = sig + (axial_direction(pats[name]),)
        sigs[name] = sig
    for i, x in enumerate(names):
        for y in names[i + 1:]:
            if alike(table[x], table[y], sigs[x], sigs[y]):
                problems.append("%s %s: %s, %s feel alike %s" % (layout, group, x, y, sigs[x]))

def direction(segments, n):         # axial: +1 pull forward, -1 pull back, 0 plain, per step
    d = np.zeros(n)
    for side, s, k, _, _ in segments:
        if side in ("F", "R"):
            d[s // STEP:(s + k) // STEP] = 1.0 if "F" == side else -1.0
    return d

def run(layout, here, problems):
    pats = patterns(layout)
    table = {name: render(seg, layout) for name, seg in pats.items()}
    if "basic" != layout:
        n = GRIP_FADE_DEMO // STEP
        fade = np.array([grip_amp(1 - (i + 0.5) / n) for i in range(n)])
        table["grip fade"] = np.stack([fade] * table["ready"].shape[1], axis=1)
    print("== %s (%s)" % (layout, VARIANT[layout]))
    print("%-15s %7s %8s  %s" % ("pattern", "len ms", "drive s", "pulses per channel"))
    for name, steps in table.items():
        if not name.startswith("grip"):
            check(name, steps, problems, layout)
        print("%-15s %7d %8.3f  %s" % (name, len(steps) * STEP, drive(steps),
                                     " / ".join(str(len(pulses(steps[:, j])))
                                                for j in range(steps.shape[1]))))
    for group, names in GROUPS[layout].items():
        check_group(layout, group, names, table, pats, problems)
    after = (max(len(table[s]) for s in STROKE) + max(len(table[s]) for s in PACE_R)) * STEP \
        + AFTER_GAP
    if after > AFTER_MAX:
        problems.append("%s: after-shot sequence %d ms (> %d)" % (layout, after, AFTER_MAX))
    stroke = np.mean([drive(table[s]) for s in STROKE])
    pace = np.mean([drive(table[s]) for s in PACE_R])
    ch = table["ready"].shape[1]
    learn = {
        "ticks (ready, deliver)": drive(table["ready"]) + drive(table["deliver"]),
        "after-shot stroke, mean": stroke,
        "pace result, mean": pace,
        "pace rhythm, level 3": drive(table["pace rhythm 3"]),
        "roll": SHARE["roll"] * drive(table["roll"]),
    }
    if "basic" == layout:
        learn["level set"] = SHARE["level"] * np.mean([drive(table["level %d" % n])
                                                       for n in range(1, 6)])
    else:
        learn["grip buzz"] = SHARE["grip"] * ch * GRIP_MEAN[0] / 1000 * GRIP_MEAN[1]
        learn["hand position"] = SHARE["hand"] * drive(table["hand back"])
        learn["in zone"] = SHARE["in zone"] * drive(table["in zone"])
    budget = b.VARIANTS[VARIANT[layout]]["buzz"]
    total = sum(learn.values())
    practice = stroke + pace
    print("After-shot sequence: %d ms" % after)
    print("Drive per shot, Learn: %s; total %.3f (budget %.3f)"
          % (", ".join("%s %.3f" % kv for kv in learn.items()), total, budget["Learn"]))
    print("Drive per shot, Practice: %.3f (budget %.3f)" % (practice, budget["Practice"]))
    if total > budget["Learn"]:
        problems.append("%s: Learn drive %.3f s > budget %.3f s"
                        % (layout, total, budget["Learn"]))
    if practice > budget["Practice"]:
        problems.append("%s: Practice drive %.3f s > budget %.3f s"
                        % (layout, practice, budget["Practice"]))
    cols = {"two coin": "rear,front", "axial": "axial,dir", "basic": "lra"}[layout]
    path = os.path.join(here, "..", "data", "haptic_%s.csv" % layout.replace(" ", "_"))
    with open(path, "w") as f:
        f.write("pattern,t_ms,%s\n" % cols)
        for name, steps in table.items():
            if "axial" == layout:
                d = direction(pats.get(name, []), len(steps))
                steps = np.column_stack([steps[:, 0], d])
            for i, row in enumerate(steps):
                f.write("%s,%d,%s\n" % (name, i * STEP, ",".join("%.2f" % a for a in row)))
    print("wrote %s" % path)

PLANTED = {                         # name: segments, each with one problem the checks must report
    "short pulse":  [("RF", 0, 10, "flat", 0.8)],
    "small gap":    [("RF", 0, 40, "flat", 0.8), ("RF", 80, 40, "flat", 0.8)],
    "too weak":     [("RF", 0, 100, "flat", 0.05)],
    "twin a":       [("RF", t, 40, "flat", 0.6) for t in (0, 300, 600)],
    "twin b":       [("RF", t, 40, "flat", 0.65) for t in (0, 320, 640)],
    "rate twin a":  [("RF", t, 40, "flat", 0.5) for t in (0, 500)],
    "rate twin b":  [("RF", t, 40, "flat", 0.55) for t in (0, 450)],
    "shape twin a": [("RF", 0, 300, "up", 0.9)],
    "shape twin b": [("RF", 0, 250, "up", 1.0)],
}

def control():                      # the checks on planted problems: each must be reported
    problems = []
    table = {k: render(v, "two coin") for k, v in PLANTED.items()}
    for name in ("short pulse", "small gap", "too weak"):
        check(name, table[name], problems, "control")
    for pair in (("twin a", "twin b"), ("rate twin a", "rate twin b"),
                 ("shape twin a", "shape twin b")):
        check_group("control", "pair", list(pair), table, PLANTED, problems)
    problems = list(dict.fromkeys(problems))   # once per pattern, not per channel
    planted = 6
    print("Control: %d problems planted, %d reported" % (planted, len(problems)))
    for p in problems:
        print("  " + p)

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    if os.environ.get("HAPTIC_CONTROL"):
        control()
        return
    problems = []
    for layout in GROUPS:
        run(layout, here, problems)
    print("Problems: %d" % len(problems))
    for p in problems:
        print("  " + p)

if "__main__" == __name__:
    main()
