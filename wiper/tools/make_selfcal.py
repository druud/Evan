# Self-calibration by drops (B100): Hadamard-coded phase stepping against the focus, read as the intensity at a drop, with noise; per panel, then per element.
# Writes fig/selfcal.pdf and prints the numbers used in the text. Foci and element selection: make_field.py, up to its sweep.
import math
import os
import numpy as np

SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_field.py")).read()
exec(SRC[:SRC.index("f0 = db(A_F @ w0)")])
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.environ.get("FIELD_OUT", "../fig/"))

T_READ = 0.01                                          # time per reading: a few bursts at about 300 Hz seen by the camera, s (assumed)
SIG_PANEL, SIG_PH, SIG_DB = 60.0, 5.0, 0.5             # rms errors before calibration: phase per panel (deg), phase (deg) and level (dB) per element

S = np.flatnonzero(np.abs(A_F[0]) > 0)                 # elements that serve focus 1
g = A_F[0, S]; spk = ESPK[S]
_, grp_p = np.unique(spk, return_inverse=True)         # group index per element: its panel

def hadamard(n):
    h = np.array([[1.0]])
    while len(h) < n: h = np.block([[h, h], [h, -h]])
    return h

def wrap(x):
    return (x + math.pi) % (2 * math.pi) - math.pi

def calibrate(h, w, grp, noise, n_avg, rng):       # one round: estimate the contribution of each group at the focus and align its phase
    ng = grp.max() + 1; Hd = hadamard(ng); n = len(Hd)
    i_ideal = np.abs(h).sum() ** 2
    hw = h * w
    c = np.bincount(grp, hw.real, ng) + 1j * np.bincount(grp, hw.imag, ng)
    A = c.sum(); B = Hd[:, :ng] @ c
    y = [np.abs(A + np.exp(1j * th) * B) ** 2 / 4 + noise / math.sqrt(n_avg) * i_ideal * rng.standard_normal(n)
         for th in (0, math.pi / 2, math.pi, 1.5 * math.pi)]  # each pattern read n_avg times and averaged
    z = (y[0] - y[2]) + 1j * (y[3] - y[1])             # conj(A) * B per coded pattern
    est = Hd[:, :ng].T @ z / n                         # conj(A) * c per group
    return w * np.exp(-1j * np.angle(est))[grp], 4 * n * n_avg

def state(h, w):                                       # focus intensity re ideal (dB) and rms phase error of the contributions (deg, weighted)
    hw = h * w; ph = wrap(np.angle(hw) - np.angle(hw.sum()))
    return 10 * math.log10(np.abs(hw.sum()) ** 2 / np.abs(h).sum() ** 2), math.degrees(math.sqrt(np.average(ph ** 2, weights=np.abs(hw))))

print(f"Self-calibration: focus 1, {len(S)} elements in {grp_p.max()+1} panels; errors before: {SIG_PANEL:.0f} deg per panel, {SIG_PH:.0f} deg and {SIG_DB} dB per element; {T_READ*1e3:.0f} ms per reading (assumed)")
curves = {}
for noise in (0.01, 0.05):
    for n_el in (16, 64, 256):
        rng = np.random.default_rng(7)
        e = 10 ** (rng.normal(0, SIG_DB, len(S)) / 20) * np.exp(1j * np.radians(rng.normal(0, SIG_PH, len(S)) + rng.normal(0, SIG_PANEL, grp_p.max() + 1)[grp_p]))
        h = g * e                                      # what the elements really deliver at the focus
        w = np.conj(g) / np.abs(g)                     # drive from the model
        n_read = 0; L, P = state(h, w); cv = [(n_read, P)]
        line = f"  noise {noise*100:.0f} % per reading, {n_el} readings per element pattern: start {L:+.1f} dB, {P:.0f} deg"
        for level, grp, rounds, n_avg in (("panels", grp_p, 2, 16), ("elements", np.arange(len(S)), 2, n_el)):
            for _ in range(rounds):
                w, nr = calibrate(h, w, grp, noise, n_avg, rng); n_read += nr
                L, P = state(h, w); cv.append((n_read, P))
            line += f"; after {level} ({n_read} readings, {n_read*T_READ/60:.1f} min) {L:+.2f} dB, {P:.1f} deg"
        curves[(noise, n_el)] = cv
        print(line)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(5.0, 3.0))
for (noise, n_el), cv in curves.items():
    n, p = zip(*cv)
    col = {16: "#0072B2", 64: "#E69F00", 256: "#D55E00"}[n_el]
    ax.plot(np.array(n) * T_READ / 60, p, "o-" if noise < 0.03 else "s--", color=col, ms=3, lw=1,
            label=f"{noise*100:.0f} % noise, {n_el} per pattern")
ax.axhline(1, color="0.4", ls=":", lw=1); ax.text(0.012, 1.1, "quieting spots", fontsize=8, color="0.3")
ax.set_xscale("symlog", linthresh=0.1, linscale=0.5); ax.set_xlim(0, 500); ax.set_ylim(0.7, 150); ax.set_yscale("log"); ax.set_xlabel("time at 10 ms per reading (min)"); ax.set_ylabel("rms phase error (deg)")
ax.legend(fontsize=7, frameon=False, ncol=2, loc="upper center")
fig.savefig(OUT + "selfcal.pdf", bbox_inches="tight", metadata={"CreationDate": None, "ModDate": None}); plt.close(fig)
