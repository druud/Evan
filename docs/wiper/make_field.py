# Field synthesis on the glass (B85): several foci and quieting spots, amplitude and phase per element within the rated drive.
# Writes fig/field_quiet.pdf and prints the numbers used in the text. Geometry and element model: make_model.py, up to its coverage section.
import math
import os
import numpy as np

SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_model.py")).read()
exec(SRC[:SRC.index("# Coverage:")])
OUT = os.environ.get("FIELD_OUT", "fig/")

FOCI = [(0.30, 0.15), (-0.35, -0.10), (0.10, -0.25), (-0.10, 0.25)]          # (u, v) on the glass, m
STEP_C = LAM / 8                                                               # spacing of the constraint points in a quieting spot
STEP_E = LAM / 11.3                                                            # spacing of the check points, offset from the constraint grid
REG = 1e-5                                                                     # regularisation, relative to the mean row power

def push_dir(fu, fv):                   # up the glass and away from the centre line, in the tangent plane
    nf = normal(surf(fu, fv)[None, :])[0]
    pv = math.copysign(0.5, fu) * EX + 0.866 * EV
    pv -= nf * pv.dot(nf); return pv / np.linalg.norm(pv)

rows, axes = [], []
for fu, fv in FOCI:
    pf = surf(fu, fv)[None, :]
    g = green(pf, None)[0]
    dr = pf[0] - EP; dr /= np.linalg.norm(dr, axis=1, keepdims=True)
    s_ = (dr @ push_dir(fu, fv) > 0.5) & (np.abs(g) > 0)                       # elements whose beams push this drop the right way
    rows.append(np.where(s_, g, 0))
    d = (np.abs(g[s_])[:, None] * (pf[0] - EP[s_])).sum(0)                     # mean direction of travel of the beams at the focus
    axes.append(math.atan2(d @ EV, d @ EX))
A_F = np.array(rows)
w0 = (np.conj(A_F) / np.maximum(np.abs(A_F), 1e-30) * (np.abs(A_F) > 0) / np.abs(A_F).sum(1, keepdims=True)).sum(0)
w0 /= np.abs(w0).max()                  # phase-only per focus, summed, every element within its rated drive

def disc(cu, cv, rad, step):
    g = np.arange(-rad, rad + 1e-9, step); g -= g.mean()
    U, V = np.meshgrid(g, g); m = U ** 2 + V ** 2 <= rad ** 2 + 1e-12
    return np.column_stack([cu + U[m], cv + V[m]])

def spots(dist, angs):                  # spot centres per focus, at angles from the direction of travel of its beams
    return [(fu + dist * math.cos(a0 + math.radians(a)), fv + dist * math.sin(a0 + math.radians(a)))
            for (fu, fv), a0 in zip(FOCI, axes) for a in angs]

def quiet(cs, rad, w=w0):               # remove from w the part that reaches the spots, then rescale to rated drive
    pc = surf(*np.vstack([disc(cu, cv, rad, STEP_C) for cu, cv in cs]).T)
    Ac = np.vstack([green(pc[i:i + 400], None) for i in range(0, len(pc), 400)])
    G = Ac @ Ac.conj().T
    w = w - Ac.conj().T @ np.linalg.solve(G + REG * np.trace(G).real / len(G) * np.eye(len(G)), Ac @ w)
    return w / np.abs(w).max()

def level(cs, rad, w):                  # mean and maximum level over the spots on the check grid
    p = field(surf(*np.vstack([disc(cu, cv, rad, STEP_E) for cu, cv in cs]).T), w, None, chunk=400)
    return 10 * np.log10(np.mean(np.abs(p) ** 2) / P_REF ** 2), db(p).max()

f0 = db(A_F @ w0)
print(f"Field synthesis: {len(EP)} elements, {len(FOCI)} foci; phase-only at rated drive: foci {f0.min():.1f}-{f0.max():.1f} dB")
for rad in (0.005, 0.01):
    for dist in (0.03, 0.05):
        for name, angs in (("beside", (90, -90)), ("along", (0, 180))):
            cs = spots(dist, angs)
            w = quiet(cs, rad)
            m0, _ = level(cs, rad, w0); m1, x1 = level(cs, rad, w); f = db(A_F @ w)
            print(f"  spots {2*rad*100:.0f} cm, {dist*100:.0f} cm from each focus, {name} the beams: {m0:.0f} -> {m1:.0f} dB mean, {x1:.0f} max; foci {f.min():.1f}-{f.max():.1f} dB")

cs = spots(0.03, (90, -90)); RAD = 0.005
wq = quiet(cs, RAD)
rng = np.random.default_rng(3)
for ph, amp in ((1, 0.1), (5, 0.5), (10, 1.0)):
    m = []
    for _ in range(5):
        e = 10 ** (rng.normal(0, amp, len(EP)) / 20) * np.exp(1j * np.radians(rng.normal(0, ph, len(EP))))
        m.append(level(cs, RAD, wq * e)[0])
    print(f"  with {ph} deg and {amp} dB rms element errors: spots {np.mean(m):.0f} dB mean")
k2a3 = {d: K ** 2 * (d / 2) ** 3 for d in (1e-3, 3e-3)}
print("  scattered by a drop at 3 cm, rigid-sphere Rayleigh estimate: " + ", ".join(f"{d*1e3:.0f} mm {20*math.log10(v/0.03):.0f} dB" for d, v in k2a3.items()) + " re the incident wave")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42})
fu, fv = FOCI[0]
zu = fu + np.linspace(-0.06, 0.06, 241); zv = fv + np.linspace(-0.06, 0.06, 241)
ZU, ZV = np.meshgrid(zu, zv); PZ = surf(ZU, ZV).reshape(-1, 3)
fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.4))
for a, w, t in ((axs[0], w0, "(a) foci only"), (axs[1], wq, "(b) with quieting spots")):
    L = db(field(PZ, w, None, chunk=400)).reshape(ZU.shape)
    im = a.imshow(L, origin="lower", extent=[-60, 60, -60, 60], cmap="viridis", vmin=90, vmax=165)
    for cu, cv in cs[:2]:
        a.add_patch(plt.Circle(((cu - fu) * 1e3, (cv - fv) * 1e3), RAD * 1e3, fill=False, color="#D55E00", lw=1.2))
    a.plot(0, 0, "+", color="#D55E00", ms=8)
    a.set_title(t, fontsize=9); a.set_xlabel("across (mm)"); a.set_ylabel("up the glass (mm)")
fig.colorbar(im, ax=list(axs), fraction=0.04, pad=0.03, label="level (dB)")
fig.savefig(OUT + "field_quiet.pdf", bbox_inches="tight", metadata={"CreationDate": None, "ModDate": None}); plt.close(fig)
