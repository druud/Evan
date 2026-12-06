# SmartCue haptic patterns with places (B204, B205): the cue with two coin LRAs (rear, front) and
# four patches around the butt (top, bottom, left, right); the feet with five places per foot
# (big toe, toes 2-4, little toe, arch, heel). Rule: the buzz is where the cue, hand or weight
# should go. Strength in three steps. Checks of make_haptics.py per pattern and per group; places
# assumed confusable are merged before the group check; for the inlay sole (B205, one driver and a
# switch per foot) at most one place per foot at a time. Groups also tell patterns apart by the
# order in which the places start (direction of travel).
# Writes ../data/haptic_places_cue.csv and ../data/haptic_places_feet.csv: pattern, t_ms, places.
import os
import numpy as np
import make_haptics as hp
import make_budget as b
import make_insole as ins

CUE = ["rear", "front", "top", "bottom", "left", "right"]
FOOT = ["big", "mid", "little", "arch", "heel"]
FEET = ["%s %s" % (s, p) for s in ("L", "R") for p in FOOT]
STRENGTH = (0.4, 0.6, 0.9)          # three steps, 1.5 times apart
CONFUSED = {}                       # place: place it is felt as, assumed (toes 2-4 already one)
ROLL_STEP = 120                     # ms per place as the buzz goes around the butt
AROUND = ["top", "right", "bottom", "left"]   # clockwise, seen from the butt end
PATCHES = ["top", "bottom", "left", "right"]
# Piezo patch current at full drive: C Vpp^2 f / (efficiency V_bat), assumed
PIEZO_C, PIEZO_VPP, PIEZO_F, PIEZO_EFF = 15e-9, 100.0, 200.0, 0.6
I_PATCH = PIEZO_C * PIEZO_VPP ** 2 * PIEZO_F / (PIEZO_EFF * 3.7) * 1e3   # mA
GRIP_LRA = 0.5                      # s per shot of grip guidance on the LRAs (make_haptics)
RHYTHM_LRA = hp.drive(hp.render(hp.rhythm(3), "two coin"))   # pace rhythm at address, level 3

def tap2(places, amp=0.9):          # double tap, 50 ms, 150 ms apart
    return [(places, t, 50, "flat", amp) for t in (0, 150)]

def tap3(places, amp=0.7):          # three taps of 40 ms, 200 ms apart
    return [(places, t, 40, "flat", amp) for t in (0, 200, 400)]

def around(seq, amp=0.7, turns=2):
    return [((seq[i % 4],), ROLL_STEP * i, 60, "flat", amp) for i in range(4 * turns)]

ALL_CUE = tuple(CUE)
CUE_PATTERNS = {
    "ready":            [(("rear", "front"), 0, 20, "flat", 0.4)],
    "deliver":          [(("rear", "front"), 0, 20, "flat", 1.0)],
    "good":             [(("rear", "front"), 0, 400, "smooth", 0.7)],
    "sideways, go left":  tap2(("left",)),
    "sideways, go right": tap2(("right",)),
    "no pause":         [(("rear", "front"), t, 40, "flat", 0.9) for t in (0, 120, 240)],
    "decelerate":       [(("rear", "front"), 0, 400, "down", 1.0)],
    "raised, go down":  [(("bottom",), 0, 400, "up", 1.0)],
    "pace hard":        [(("rear",), 0, 250, "flat", 0.8)],
    "pace soft":        [(("front",), 0, 250, "flat", 0.8)],
    "pace right":       [(("rear", "front"), 0, 80, "flat", 0.6)],
    "hand back":        tap3(("front",), 0.6),
    "hand forward":     tap3(("rear",), 0.6),
    "roll clockwise":   around(AROUND),
    "roll anticlockwise": around(AROUND[:1] + AROUND[:0:-1]),
    "in zone":          [(("rear", "front"), 0, 25, "flat", 0.8)],
}
for k, a in enumerate(STRENGTH):    # size of the sideways fault: weak, middle, strong
    CUE_PATTERNS["sideways, go left, size %d" % (k + 1)] = tap2(("left",), a)
CUE_GROUPS = {
    "after-shot stroke": ["good", "sideways, go left", "sideways, go right", "no pause",
                          "decelerate", "raised, go down"],
    "pace result": ["pace hard", "pace soft", "pace right"],
    "hold": ["hand back", "hand forward", "roll clockwise", "roll anticlockwise", "in zone"],
    "size": ["sideways, go left, size %d" % (k + 1) for k in range(3)],
}

def both(place):
    return ("L " + place, "R " + place)

FEET_PATTERNS = {                   # B204 insole (sensing) and B205 inlay sole (cue's signals)
    "stance set":       [(both("arch"), 0, 30, "flat", 0.7)],
    "weight back":      tap3(both("mid")),
    "weight forward":   tap3(both("heel")),
    "weight inside":    tap3(both("little")),
    "weight outside":   tap3(both("big")),
    "load left":        tap3(("L arch",)),
    "load right":       tap3(("R arch",)),
    "stay down":        [(both("arch"), 0, 300, "flat", 1.0)],
    "moved, back":      tap2(both("heel")),
    "moved, forward":   tap2(both("mid")),
    "still":            [(both("arch"), 0, 400, "smooth", 0.6)],
    "ready":            [(both("arch"), 0, 20, "flat", 0.4)],
    "deliver":          [(both("arch"), 0, 20, "flat", 1.0)],
    "good":             [(both("arch"), 0, 400, "smooth", 0.7)],
    "sideways, go left":  tap2(("L little",)),
    "sideways, go right": tap2(("R little",)),
    "no pause":         [(both("arch"), t, 40, "flat", 0.9) for t in (0, 120, 240)],
    "decelerate":       [(both("arch"), 0, 400, "down", 1.0)],
    "raised, go down":  [(both("heel"), 0, 400, "up", 1.0)],
    "pace hard":        [(both("heel"), 0, 250, "flat", 0.8)],
    "pace soft":        [(both("mid"), 0, 250, "flat", 0.8)],
    "pace right":       [(both("arch"), 0, 80, "flat", 0.6)],
}
FEET_GROUPS = {
    "stance": ["stance set", "weight back", "weight forward", "weight inside", "weight outside",
               "load left", "load right"],
    "after the shot, body": ["stay down", "moved, back", "moved, forward", "still"],
    "after-shot stroke": ["good", "sideways, go left", "sideways, go right", "no pause",
                          "decelerate", "raised, go down"],
    "pace result": ["pace hard", "pace soft", "pace right"],
}
LEARN_SHARE = {"ready": 1, "deliver": 1, "stance set": 1, "weight back": 0.1,
               "weight forward": 0.1, "weight inside": 0.05, "weight outside": 0.05,
               "load left": 0.1, "load right": 0.1, "stay down": 0.3, "moved, back": 0.15,
               "moved, forward": 0.15, "still": 0.4}   # Learn, novice, assumed; plus one
#                                    after-shot stroke and one pace result per shot

def render(segments, places):       # steps: (n, places)
    end = max(s + n for _, s, n, _, _ in segments)
    out = np.zeros((end // hp.STEP, len(places)))
    for where, s, n, env, amp in segments:
        k = n // hp.STEP
        e = hp.envelope(env, k, amp)
        for p in where:
            j = places.index(p)
            sl = slice(s // hp.STEP, s // hp.STEP + k)
            out[sl, j] = np.maximum(out[sl, j], e)
    return out

def merged(steps, places):          # places assumed confusable felt as one
    cols = {}
    for j, p in enumerate(places):
        q = CONFUSED.get(p, p)
        cols[q] = np.maximum(cols.get(q, 0), steps[:, j])
    return np.stack([cols[q] for q in sorted(cols)], axis=1)

def order(steps):                   # places in the order they start: the direction of travel
    first = [(int(np.argmax(steps[:, j] > 0)), j) for j in range(steps.shape[1])
             if steps[:, j].any()]
    seq = [j for _, j in sorted(first)]
    return tuple(seq) if len(seq) > 2 else ()

def check_group(layout, group, names, table, problems):   # as make_haptics, plus the order
    sigs = {n: hp.signature(table[n]) + (order(table[n]),) for n in names}
    for i, x in enumerate(names):
        for y in names[i + 1:]:
            if hp.alike(table[x], table[y], sigs[x], sigs[y]):
                problems.append("%s %s: %s, %s feel alike" % (layout, group, x, y))

def one_per_foot(name, steps, problems):    # inlay sole: one switch per foot
    for side in ("L", "R"):
        cols = [j for j, p in enumerate(FEET) if p.startswith(side)]
        on = (steps[:, cols] > 0).sum(axis=1)
        if (on > 1).any():
            problems.append("inlay %s: %d places on the %s foot at once" % (name, on.max(), side))

def run(layout, places, pats, groups, here, problems, inlay=False):
    table = {n: render(seg, places) for n, seg in pats.items()}
    print("== %s" % layout)
    print("%-28s %7s %8s  %s" % ("pattern", "len ms", "drive s", "places"))
    for name, steps in table.items():
        hp.check(name, steps, problems, layout)
        if inlay:
            one_per_foot(name, steps, problems)
        used = [places[j] for j in range(len(places)) if steps[:, j].any()]
        print("%-28s %7d %8.3f  %s" % (name, len(steps) * hp.STEP, hp.drive(steps),
                                       ", ".join(used)))
    for group, names in groups.items():
        m = {n: merged(table[n], places) for n in names}
        check_group(layout, group, names, m, problems)
    path = os.path.join(here, "..", "data", "haptic_places_%s.csv" % layout.split()[0])
    with open(path, "w") as f:
        f.write("pattern,t_ms,%s\n" % ",".join(p.replace(" ", "_") for p in places))
        for name, steps in table.items():
            for i, row in enumerate(steps):
                f.write("%s,%d,%s\n" % (name, i * hp.STEP, ",".join("%.2f" % a for a in row)))
    print("wrote %s" % path)
    return table

def per_shot(table, groups, share):
    stroke = np.mean([hp.drive(table[n]) for n in groups["after-shot stroke"]])
    pace = np.mean([hp.drive(table[n]) for n in groups["pace result"]])
    return stroke + pace + sum(s * hp.drive(table[n]) for n, s in share.items() if n in table)

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    problems = []
    cue = run("cue places (B204)", CUE, CUE_PATTERNS, CUE_GROUPS, here, problems)
    feet = run("feet places (B204, B205)", FEET, FEET_PATTERNS, FEET_GROUPS, here, problems,
               inlay=True)
    share_cue = {"ready": 1, "deliver": 1, "roll clockwise": 0.1, "roll anticlockwise": 0.1,
                 "hand back": 0.15, "hand forward": 0.15, "in zone": 0.5}
    print("Drive per shot, Learn, cue places (ticks, after-shot, pace, hold): %.3f s"
          % per_shot(cue, CUE_GROUPS, share_cue))
    lra = [CUE.index(p) for p in ("rear", "front")]
    pat = [CUE.index(p) for p in PATCHES]
    t_lra = (per_shot({n: t[:, lra] for n, t in cue.items()}, CUE_GROUPS, share_cue) + GRIP_LRA
             + RHYTHM_LRA)
    t_pat = per_shot({n: t[:, pat] for n, t in cue.items()}, CUE_GROUPS, share_cue)
    i0 = b.battery("SmartCue")["Silent"][0]
    i = i0 + (b.I_LRA * t_lra + I_PATCH * t_pat) * b.SHOTS_H / b.S_PER_H
    print("Cue places, Learn: LRAs %.3f s (with grip %.2f s, pace rhythm %.2f s) at %.0f mA, "
          "patches %.3f s at %.0f mA (assumed); %.2f mA, %.0f h per charge"
          % (t_lra, GRIP_LRA, RHYTHM_LRA, b.I_LRA, t_pat, I_PATCH, i, b.CAP_MAH / i))
    i2 = i0 + b.I_LRA * 1.30 * b.SHOTS_H / b.S_PER_H
    print("  against two LRAs with make_haptics' Learn drive of 1.30 s: %.2f mA, %.0f h"
          % (i2, b.CAP_MAH / i2))
    body = {n: s for n, s in LEARN_SHARE.items()}
    cue_on_feet = {n: s for n, s in LEARN_SHARE.items() if n in ("ready", "deliver")}
    print("Drive per shot, Learn, feet with sensing (B204 insole): %.3f s over both feet"
          % per_shot(feet, FEET_GROUPS, body))
    t_inlay = per_shot(feet, FEET_GROUPS, cue_on_feet)
    print("Drive per shot, Learn, the cue's signals on the feet (B205 inlay): %.3f s over both "
          "feet" % t_inlay)
    t_body = per_shot(feet, FEET_GROUPS, body)
    print("Pod per foot, Learn: B204 insole %.0f h (150 mAh), B205 inlay %.0f h (300 mAh)"
          % (ins.battery(t_body / 2)[1],
             ins.battery(t_inlay / 2, ins.I_IDLE_INLAY, ins.I_SHOT_INLAY, ins.CAP_INLAY)[1]))
    print("Problems: %d" % len(problems))
    for p in problems:
        print("  " + p)

if "__main__" == __name__:
    main()
