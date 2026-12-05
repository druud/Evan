# Drop model for the waveform choice (B12): a pinned drop on coated glass as a mass on a spring with a stick-slip contact line, driven by the acoustic radiation force of different burst shapes at equal mean intensity; steady need per drop size from common.need_level (B144), as a band from the fundamental alone to the harmonics of the 7 x 7 focus (B157). Writes fig/drop_model.pdf and prints the numbers used in the text.
import math
import numpy as np
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import RHO_W, SURF, L_NL, L_77, HARM_77, retention, need_level

S1, S2, S3, S4 = "#0072B2", "#D55E00", "#009E73", "#CC79A7"  # Okabe-Ito blue, vermillion, green, purple
S5, S6 = "#E69F00", "#000000"                                # Okabe-Ito orange, black
TXT, TXT2, GRID = "#191919", "#666666", "#e3e3e3"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TXT2,
    "axes.labelcolor": TXT, "xtick.color": TXT2, "ytick.color": TXT2,
    "axes.spines.top": False, "axes.spines.right": False,
    "lines.linewidth": 1.5, "pdf.fonttype": 42,
})
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fig", "")
META = {"CreationDate": None, "ModDate": None}

# Drop and surface (assumptions, to be measured on the rig); a 1 mm drop on coated glass, other sizes scaled from it
D_REF = 1e-3                # reference drop diameter, m
F0_REF = 300.0              # shape resonance of a 1 mm drop on the glass, Hz (free drop 340 Hz); scaled with d^-1.5 as the free drop
ZETA = 0.1                  # damping ratio of that mode
V_SLIP = 0.1                # contact-line speed at a net force of F_R, m/s
TA, TR = SURF["hydrophobic coating"]
SIZES = (0.5e-3, 0.75e-3, 1e-3, 1.25e-3, 1.5e-3, 1.75e-3, 2e-3, 2.5e-3, 3e-3)
L_BURST_77, L_BURST_105 = L_77 - 6.0, L_NL - 6.0  # mean level of Gaussian bursts at 25 % duty with rated peaks

def drop(d):                # mass, resonance, pinning force, steady level that unpins
    Fr, V, _ = retention(d, TA, TR)
    return RHO_W * V, F0_REF * (d / D_REF) ** -1.5, Fr, need_level(d, TA, TR)

DT, T_END, T_SKIP = 4e-6, 0.12, 0.02
T = np.arange(0, T_END, DT)
rng = np.random.default_rng(3)

def gauss_train(rate, duty, jitter=0.0):     # intensity envelope of Gaussian bursts, mean 1; each burst shifted by up to +-jitter of the period
    tau = duty / (math.sqrt(2 * math.pi) * rate)
    n = int(T_END * rate) + 2
    tn = (np.arange(n) + 0.5) / rate + jitter / rate * rng.uniform(-1, 1, n)
    e = np.zeros_like(T)
    for t0 in tn:
        i0, i1 = np.searchsorted(T, [t0 - 5 * tau, t0 + 5 * tau])
        e[i0:i1] += np.exp(-0.5 * ((T[i0:i1] - t0) / tau) ** 2)
    return e / e[T > T_SKIP].mean()

def square_train(rate, duty):
    e = ((T * rate) % 1.0 < duty).astype(float)
    return e / e.mean()

TAU_EL = 20 / (math.pi * 40e3)                # amplitude time constant of an element, Q 20 at 40 kHz, s
def ringup_train(rate, duty):                 # intensity envelope of square drive slots through the element ring-up, mean 1
    on = ((T * rate) % 1.0 < duty).astype(float)
    a = np.zeros_like(T); x = 0.0
    for i, u in enumerate(on):
        x += (u - x) * DT / TAU_EL; a[i] = x
    e = a ** 2
    return e / e[T > T_SKIP].mean()

def speed(env, rel, d):                       # mean contact-line speed for each mean level re the steady need, m/s
    m, f0, Fr, _ = drop(d)
    k_sp = m * (2 * math.pi * f0) ** 2; c_d = 2 * ZETA * m * 2 * math.pi * f0; xi = Fr / V_SLIP
    phi = 10 ** (np.asarray(rel) / 10)        # mean force / pinning force
    x = np.zeros(len(phi)); v = np.zeros(len(phi)); y = np.zeros(len(phi)); y_skip = None
    for i, e in enumerate(env):
        f = phi * Fr * e
        fs = k_sp * (x - y)
        a = (f - fs - c_d * v) / m
        v += a * DT; x += v * DT
        y += np.where(np.abs(fs) > Fr, (fs - np.sign(fs) * Fr) / xi, 0.0) * DT
        if y_skip is None and T[i] >= T_SKIP: y_skip = y.copy()
    return (y - y_skip) / (T_END - T_SKIP)

STEP = 0.25
REL = np.arange(-14.0, 2.01, STEP)            # mean level re the steady need, dB
def thresh(env, d):                           # lowest mean level (re steady need, on the STEP grid) at which the drop moves faster than 1 mm/s
    sp = speed(env, REL, d)
    return REL[np.argmax(sp > 1e-3)] if (sp > 1e-3).any() else float("nan")

m1, f1, Fr1, L1 = drop(D_REF)
print(f"Drop model, coated glass, level grid {STEP} dB. 1 mm drop: mass {m1*1e6:.2f} mg, resonance {f1:.0f} Hz, pinning {Fr1*1e6:.1f} uN, steady need {L1:.1f} dB")
WAVES = [
    ("continuous", lambda f0: np.ones_like(T), S6, "-"),
    ("square bursts, 1 kHz, duty 25 %", lambda f0: square_train(1000, 0.25), S4, "-"),
    ("Gaussian bursts, 1 kHz, duty 25 %", lambda f0: gauss_train(1000, 0.25), S1, "-"),
    ("sine modulation at the drop resonance", lambda f0: 1 + np.cos(2 * math.pi * f0 * T), S3, "-"),
    ("Gaussian bursts at the drop resonance", lambda f0: gauss_train(f0, 0.25), S2, "-"),
    ("as above, burst times jittered by up to 10 % of the period", lambda f0: gauss_train(f0, 0.25, 0.1), S5, "--"),
]
for name, envf, col, ls in WAVES:
    env = envf(f1)
    t = thresh(env, D_REF)
    pk = 10 * math.log10(env[T > T_SKIP].max())
    print(f"  {name}: unpins at {t:+.2f} dB re steady ({L1 + t:.1f} dB mean), peak/mean {pk:.1f} dB")

for d in (0.75e-3, 1e-3, 1.5e-3, 2e-3):      # square slots through the element ring-up against Gaussian bursts, both at the drop resonance (B166)
    f0 = drop(d)[1]; g = gauss_train(f0, 0.25); r = ringup_train(f0, 0.25)
    pg, pr = (10 * math.log10(x[T > T_SKIP].max()) for x in (g, r))
    tg, tr = thresh(g, d), thresh(r, d)
    print(f"  {d*1e3:.2f} mm, slots through the element ring-up (Q 20): unpins at {tr:+.2f} dB mean re steady (Gaussian {tg:+.2f}), peak/mean {pr:.2f} dB (Gaussian {pg:.2f}); at the same peak {(tg + pg) - (tr + pr):+.2f} dB against Gaussian")

RATES = np.array([0.2, 0.3, 0.5, 0.7, 0.85, 1.0, 1.15, 1.3, 1.6, 2.0, 3.0, 5.0])   # burst rate / drop resonance
thr_rate = [thresh(gauss_train(r * f1, 0.25), D_REF) for r in RATES]
print("  Gaussian bursts (duty 25 %) against burst rate: " + ", ".join(f"{r*f1:.0f} Hz {t:+.2f} dB" for r, t in zip(RATES, thr_rate)))

res = []
for d in SIZES:
    m, f0, Fr, L = drop(d)
    tc = thresh(np.ones_like(T), d); tb = thresh(gauss_train(f0, 0.25), d)
    hg = L - need_level(d, TA, TR, harm=HARM_77)             # lower need with the harmonics of the 7 x 7 focus, dB
    sp = speed(gauss_train(f0, 0.25), [L_BURST_77 - L, L_BURST_77 - L + hg], d)
    sc = speed(np.ones_like(T), [L_77 - L, L_77 - L + hg], d)
    res.append((d, L + tc, L + tb, hg))
    print(f"  {d*1e3:.2f} mm: resonance {f0:.0f} Hz, steady need {L - hg:.1f}-{L:.1f} dB; continuous unpins at {L + tc - hg:.1f}-{L + tc:.1f}, resonant bursts at {L + tb - hg:.1f}-{L + tb:.1f} dB mean; "
          f"7 x 7 at rated drive: continuous {L_77 - (L + tc):+.1f} to {L_77 - (L + tc) + hg:+.1f} dB (speed {sc[0]*1e3:.0f} to {sc[1]*1e3:.0f} mm/s), bursts {L_BURST_77 - (L + tb):+.1f} to {L_BURST_77 - (L + tb) + hg:+.1f} dB (speed {sp[0]*1e3:.0f} to {sp[1]*1e3:.0f} mm/s)")

fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.0), gridspec_kw={"width_ratios": [1.2, 1]})
a = axs[0]
ds = [r[0] * 1e3 for r in res]
for j, col, lab in ((1, S6, "continuous sound"), (2, S2, "Gaussian bursts at the drop resonance")):
    a.fill_between(ds, [r[j] - r[3] for r in res], [r[j] for r in res], color=col, alpha=0.25, lw=0)
    a.plot(ds, [r[j] for r in res], color=col, marker="o", ms=3, label=lab)
    a.plot(ds, [r[j] - r[3] for r in res], color=col, lw=0.8, ls="--")
for L, txt, ls in ((L_77, "7 x 7, rated, continuous", "-"), (L_BURST_77, "7 x 7, rated, bursts (mean)", "--"), (L_NL, "10 x 5, rated, continuous", ":")):
    a.axhline(L, color=TXT2, lw=0.8, ls=ls)
    a.text(2.98, L + 0.4, txt, ha="right", va="bottom", fontsize=6.5, color=TXT2)
a.set_xlabel("drop diameter (mm)"); a.set_ylabel("mean level of the fundamental to unpin (dB)")
a.set_title("(a) coated glass, by drop size", fontsize=9)
a.set_xlim(0.5, 3); a.set_ylim(145, 192)
a.legend(fontsize=6.5, frameon=True, facecolor="white", edgecolor="none", framealpha=1, loc="upper right")
a.grid(color=GRID, lw=0.5)
b = axs[1]
b.semilogx(RATES, thr_rate, color=S2, marker="o", ms=3)
b.axvline(1.0, color=TXT2, lw=0.8, ls=":")
b.text(1.05, 0.98, "drop resonance", rotation=90, ha="left", va="top", fontsize=7, color=TXT2, transform=b.get_xaxis_transform())
b.axhline(0.0, color=S6, lw=0.8, ls="--")
b.set_xlabel("burst rate / drop resonance"); b.set_ylabel("mean level to unpin, re continuous (dB)")
b.set_title("(b) 1 mm drop, Gaussian bursts, duty 25 %", fontsize=9)
b.grid(color=GRID, lw=0.5)
fig.tight_layout()
fig.savefig(OUT + "drop_model.pdf", bbox_inches="tight", metadata=META); plt.close(fig)
