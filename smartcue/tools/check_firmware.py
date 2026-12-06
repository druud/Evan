# Host check of the prototype firmware (B196): builds firmware/test/host_test with g++, feeds it
# synthetic strokes of make_stroke.py, and compares its tracker events and detector results with
# detect() of make_stroke.py on the same samples. Build products go to ../firmware/_build/.
# Env: CHECK_SEEDS (strokes per case and level, default 4).
import os
import subprocess
import numpy as np
import make_stroke as st

SEEDS = int(os.environ.get("CHECK_SEEDS", "4"))
CASES = st.FAULTS + st.MIXED
TOP = ["good", "wobble", "no pause", "decelerate", "raised", "short follow"]
PACE = ["soft", "right", "hard"]
DELIVER_PAUSE = 0.30                # s, the tracker's default
TICK_SURE = DELIVER_PAUSE + 0.1     # s of pause: two blocks of alignment and quiet onset

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    fw = os.path.join(here, "..", "firmware")
    build = os.path.join(fw, "_build")
    os.makedirs(build, exist_ok=True)
    exe = os.path.join(build, "host_test")
    src = [os.path.join(fw, "test", "host_test.cpp"),
           os.path.join(fw, "smartcue_proto", "detector.cpp"),
           os.path.join(fw, "smartcue_proto", "tracker.cpp")]
    subprocess.run(["g++", "-O2", "-std=c++17", "-Wall", "-o", exe] + src, check=True)
    cases, blob = [], []
    for fault in CASES:
        for level in st.LEVELS:
            for seed in range(SEEDS):
                rng = np.random.default_rng(1000 * CASES.index(fault) + 10 * level + seed)
                f_ax, f_up, f_lat, g_yaw, g_pitch, tr = st.synth(fault, level, rng)
                x = np.stack([f_ax, f_up, g_yaw, g_pitch], axis=1).astype(np.float32)
                blob.append(np.array([level, len(x)], dtype=np.int32).tobytes() + x.tobytes())
                cases.append((fault, level, seed, x, tr["pause"]))
    path = os.path.join(build, "strokes.bin")
    with open(path, "wb") as f:
        f.write(b"".join(blob))
    out = subprocess.run([exe, path], check=True, capture_output=True, text=True).stdout.split("\n")
    bad, dv_max, n_named, n_shots = [], 0.0, 0, 0
    for (fault, level, seed, x, pause), line in zip(cases, out):
        ev, w = [p.split() for p in line.split("|")]
        lv, i_addr, i_ready, i_del, i_imp, i_done, a, z = map(int, ev)
        want = st.expected(fault, level)
        y = x[a:z].astype(float)
        py = st.detect(y[:, 0], y[:, 1], np.zeros(z - a), y[:, 2], y[:, 3], level)
        ok, top, pace, v = int(w[0]), TOP[int(w[1])], PACE[int(w[2])], float(w[3])
        tag = "%s L%d s%d" % (fault, level, seed)
        if min(i_addr, i_imp, i_done) < 0 or (want is not None and i_ready < 0):
            bad.append("%s: events address %d ready %d impact %d done %d"
                       % (tag, i_addr, i_ready, i_imp, i_done))
        if want is not None:            # tick due once the pause has lasted DELIVER_PAUSE
            if (i_del < 0 and pause >= TICK_SURE) or (i_del >= 0 and pause < st.PAUSE_MIN):
                bad.append("%s: deliver tick at %d, pause %.2f s" % (tag, i_del, pause))
            elif i_del >= 0 and not i_del < i_imp:
                bad.append("%s: deliver tick %d after impact %d" % (tag, i_del, i_imp))
        if (py is None) != (not ok):
            bad.append("%s: C++ %s, Python %s" % (tag, "shot" if ok else "no shot",
                                                  "no shot" if py is None else "shot"))
            continue
        if py is not None:
            if top != py["top"] or pace != py["pace"]:
                bad.append("%s: C++ %s/%s, Python %s/%s" % (tag, top, pace, py["top"], py["pace"]))
            else:
                dv_max = max(dv_max, abs(v - py["v"]) / py["v"])
        if want is None:
            n_shots += py is not None
        elif py is None or (top, pace) != want:
            n_named += 1
    print("%d strokes (%d per case and level, %d cases); C++ against Python speed within %.4f %%"
          % (len(cases), SEEDS, len(CASES), 100 * dv_max))
    print("C++ against Python and tracker events: %d problems" % len(bad))
    for m in bad[:30]:
        print("  " + m)
    print("Named other than injected (on the tracker's window): %d; taps taken as shots: %d"
          % (n_named, n_shots))

if "__main__" == __name__:
    main()
