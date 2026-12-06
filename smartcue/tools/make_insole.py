# SmartCue insole helper (B202): what pressure insoles see of the stance and of getting up on the
# shot, battery life of the clip-on pod, and the insole haptic patterns (one LRA per foot) with
# the checks of make_haptics.py. Writes ../data/haptic_insole.csv: pattern, t_ms, left, right.
import os
import math
import numpy as np
import make_haptics as hp

G         = 9.81
M_BODY    = 80.0                    # kg, player, assumed
UPPER     = 0.60                    # share of body mass above the hips
RISE_HEAD = (0.05, 0.15)            # m the head rises when getting up on the shot, small to clear
RISE_T    = (0.4, 0.8)              # s for that rise, fast to slow, assumed (no source)
COM_SHARE = (0.3, 0.6)              # upper-body centre of mass rises this share of the head's
                                    # rise, assumed (no source)
ZONES     = ["heel", "ball, inner", "ball, outer", "toe"]
FS_ZONE   = 450.0                   # N full scale per pressure zone
NOISE     = 0.01                    # of full scale, rms per zone after 50 Hz filtering, assumed
SWAY      = 5.0                     # mm rms, centre-of-pressure sway in a still stance, assumed
MOVE_MAX  = 20.0                    # mm, centre-of-pressure shift from the pause to 0.3 s after
                                    # impact counted as "moved on the shot", assumed
STAY_MAX  = 0.025                   # change of total load (share of body weight) counted as
                                    # getting up, assumed
FOOT_L    = 0.27                    # m, heel to toe zone
COVER     = 0.8                     # share of the load on the four zones (midfoot, edges left out)
COVER_MM  = 0.003                   # change of that share per mm of centre-of-pressure shift
CREEP     = 0.03                    # FSR reading drift under constant load, share per s
CREEP_LEFT = 0.3                    # of the creep left after taking out its rate from the pause
T_CMP     = 0.5                     # s from the pause to the end of the compare window
WIN_N     = 10                      # samples averaged per window (0.2 s at 50 Hz)
SHIFT_OK  = 3.0                     # mm rms, true centre-of-pressure shift on a still shot
MOVED     = (15.0, 40.0)            # mm, true shift when the player moves on the shot
N_SIM     = 20000                   # simulated shots per case

# Pod on the shoe's heel counter: nRF52832, DRV2605L, LRA, 150 mAh LiPo, USB-C, LED
CAP_MAH   = 150.0 * 0.85
I_IDLE    = 0.8                     # mA, BLE link to the cue, sensors at 10 Hz, assumed
I_SHOT    = 3.0                     # mA, sensors at 50 Hz during a shot, assumed
T_SHOT    = 6.0                     # s per shot
SHOTS_H   = 90
I_LRA     = 80.0                    # mA, LRA at full drive
# Simple inlay sole (B205): five buzzers per foot, no pressure zones; plays the cue's signals;
# battery and board in a rigid shell in the heel
CAP_INLAY    = 300.0 * 0.85         # mAh usable, flat LiPo 402535, assumed
I_IDLE_INLAY = 0.5                  # mA, BLE link to the cue, assumed
I_SHOT_INLAY = 1.5                  # mA, short link interval during a shot, assumed
CUE_LEARN    = 1.30                 # s per shot: the cue's Learn drive (make_haptics), upper
#                                    bound; make_places.py: 0.60 s for ticks, after-shot and pace

# Patterns, one LRA under each arch: channel 0 left foot, channel 1 right foot, written with the
# sides of make_haptics ("R" = left, "F" = right, "RF" = both)
INSOLE = {
    "stance set":     [("RF", 0, 30, "flat", 0.7)],
    "load left":      [("R", t, 40, "flat", 0.7) for t in (0, 200, 400)],
    "load right":     [("F", t, 40, "flat", 0.7) for t in (0, 200, 400)],
    "stay down":      [("RF", 0, 300, "flat", 1.0)],
    "moved":          [("RF", 0, 60, "flat", 0.9), ("RF", 160, 60, "flat", 0.9)],
    "still":          [("RF", 0, 400, "smooth", 0.6)],
}
GROUPS = {"stance": ["stance set", "load left", "load right"],
          "after the shot": ["stay down", "moved", "still"]}
SHARE = {"stance set": 1.0, "load left": 0.15, "load right": 0.15, "stay down": 0.3,
         "moved": 0.3, "still": 0.4}   # Learn mode, novice, assumed

def load_change(rise, t=RISE_T[0], share=COM_SHARE[1]):   # peak change of total load, share
    s = share * rise                                       # of body weight
    a = s / 2 * (math.pi / t) ** 2
    return UPPER * a / G

def simulate(rng, rise, shift):     # per shot: (got up named, moved named), arrays
    n = len(rise)
    t = rng.uniform(*RISE_T, n)
    share = rng.uniform(*COM_SHARE, n)
    true = np.where(rise > 0, UPPER * share * rise / 2 * (np.pi / t) ** 2 / G, 0.0)
    w = M_BODY * G
    noise_load = NOISE * FS_ZONE * math.sqrt(2 * len(ZONES)) / w / math.sqrt(WIN_N)
    creep = CREEP * T_CMP * COVER * rng.uniform(-CREEP_LEFT, CREEP_LEFT, n)
    load = COVER * true + COVER_MM * np.abs(shift) * COVER + creep + rng.normal(0, noise_load, n)
    cop_n = cop_noise() / math.sqrt(WIN_N)
    sway = math.sqrt(2) * SWAY      # two moments, taken as independent
    cop = shift + rng.normal(0, math.hypot(cop_n * math.sqrt(2), sway), n)
    return load > STAY_MAX, np.abs(cop) > MOVE_MAX

def cop_noise():                    # mm rms of the centre of pressure along the foot, one foot
    w = M_BODY * G / 2
    return math.sqrt(2) * NOISE * FS_ZONE / w * FOOT_L * 1e3

def battery(drive_s, i_idle=I_IDLE, i_shot=I_SHOT, cap=CAP_MAH):   # hours per charge
    duty = SHOTS_H * T_SHOT / 3600
    i = i_idle * (1 - duty) + i_shot * duty + I_LRA * drive_s * SHOTS_H / 3600
    return i, cap / i

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    print("Getting up on the shot (%.0f kg, rise in %.1f-%.1f s, centre of mass %.2f-%.2f of "
          "the head):" % ((M_BODY,) + RISE_T + COM_SHARE))
    for rise in RISE_HEAD:
        print("  head %.2f m: total load changes by %.1f-%.1f %% of body weight (threshold %.1f %%)"
              % (rise, 100 * load_change(rise, RISE_T[1], COM_SHARE[0]),
                 100 * load_change(rise, RISE_T[0], COM_SHARE[1]), 100 * STAY_MAX))
    noise_total = NOISE * FS_ZONE * math.sqrt(2 * len(ZONES)) / (M_BODY * G)
    print("Total-load noise: %.1f %% of body weight" % (100 * noise_total))
    print("Centre of pressure: noise %.1f mm rms per foot, sway %.0f mm rms, 'moved' at %.0f mm"
          % (cop_noise(), SWAY, MOVE_MAX))
    rng = np.random.default_rng(7)
    zero = np.zeros(N_SIM)
    up_still, mv_still = simulate(rng, zero, rng.normal(0, SHIFT_OK, N_SIM))
    up_rise, _ = simulate(rng, rng.uniform(*RISE_HEAD, N_SIM), rng.normal(0, SHIFT_OK, N_SIM))
    _, mv_moved = simulate(rng, zero, rng.uniform(*MOVED, N_SIM))
    print("Per shot, %d simulated (zones carry %.0f %% of the load, FSR creep %.0f %%/s, "
          "windows of %d samples):" % (N_SIM, 100 * COVER, 100 * CREEP, WIN_N))
    print("  got up: named on %.1f %% of shots with a rise of %.2f-%.2f m; false on %.1f %% of "
          "still shots" % (100 * up_rise.mean(), RISE_HEAD[0], RISE_HEAD[1],
                           100 * up_still.mean()))
    print("  moved: named on %.1f %% of shifts of %.0f-%.0f mm; false on %.1f %% of still shots"
          % (100 * mv_moved.mean(), MOVED[0], MOVED[1], 100 * mv_still.mean()))
    problems = []
    table = {n: hp.render(seg, "two coin") for n, seg in INSOLE.items()}
    print("%-12s %7s %8s  %s" % ("pattern", "len ms", "drive s", "pulses left / right"))
    for name, steps in table.items():
        hp.check(name, steps, problems, "insole")
        print("%-12s %7d %8.3f  %s" % (name, len(steps) * hp.STEP, hp.drive(steps),
                                       " / ".join(str(len(hp.pulses(steps[:, j])))
                                                  for j in range(2))))
    for group, names in GROUPS.items():
        hp.check_group("insole", group, names, table, INSOLE, problems)
    learn = sum(SHARE[n] * hp.drive(table[n]) for n in INSOLE)
    print("Drive per shot, Learn: %.3f s of one LRA, both feet" % learn)
    for mode, d in (("Learn", learn), ("Silent", 0.0)):
        i, h = battery(d / 2)
        print("Pod per foot, %s: %.2f mA, %.0f h per charge" % (mode, i, h))
    for mode, d in (("Learn, the cue's signals on the feet", CUE_LEARN), ("Silent", 0.0)):
        i, h = battery(d / 2, I_IDLE_INLAY, I_SHOT_INLAY, CAP_INLAY)
        print("Inlay sole pod per foot, %s: %.2f mA, %.0f h per charge" % (mode, i, h))
    path = os.path.join(here, "..", "data", "haptic_insole.csv")
    with open(path, "w") as f:
        f.write("pattern,t_ms,left,right\n")
        for name, steps in table.items():
            for i, row in enumerate(steps):
                f.write("%s,%d,%s\n" % (name, i * hp.STEP, ",".join("%.2f" % a for a in row)))
    print("wrote %s" % path)
    print("Problems: %d" % len(problems))
    for p in problems:
        print("  " + p)

if "__main__" == __name__:
    main()
