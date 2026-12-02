# Drop model for the waveform choice (B12): a pinned 1 mm drop as a mass on a spring with a stick-slip contact line, driven by the acoustic radiation force of different burst shapes at equal mean intensity. Writes fig/drop_model.pdf and prints the numbers used in the text.
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S1, S2, S3, S4 = "#0072B2", "#D55E00", "#009E73", "#CC79A7"  # Okabe-Ito blue, vermillion, green, purple
S5, S6 = "#E69F00", "#000000"                                # Okabe-Ito orange, black
TXT, TXT2, GRID = "#191919", "#666666", "#e3e3e3"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TXT2,
    "axes.labelcolor": TXT, "xtick.color": TXT2, "ytick.color": TXT2,
    "axes.spines.top": False, "axes.spines.right": False,
    "lines.linewidth": 1.5, "pdf.fonttype": 42,
})
OUT = "fig/"
META = {"CreationDate": None, "ModDate": None}

# Drop and surface (assumptions, to be measured on the rig)
M = 0.52e-6                 # mass of a 1 mm drop, kg
F0 = 300.0                  # shape resonance of the drop on the glass, Hz (free drop 340 Hz)
ZETA = 0.1                  # damping ratio of that mode
F_R = 28e-6                 # pinning force on coated glass, N (Table tab:surfaces)
V_SLIP = 0.1                # contact-line speed at a net force of F_R, m/s
L_NEED = 159.0              # steady level at the focus that just unpins the drop (Table tab:focus), dB
L_RATED = 164.9             # focus level at rated drive in the field model with 10 x 5 panels and the glass reflection (linear), dB
L_NL = 158.9                # the same with the estimated non-linear loss, dB
L_77 = 165.0                # focus level at rated drive with 7 x 7 panels, non-linear loss included, dB
K_SP = M * (2 * math.pi * F0) ** 2
C_D = 2 * ZETA * M * 2 * math.pi * F0
XI = F_R / V_SLIP

DT, T_END, T_SKIP = 4e-6, 0.12, 0.02
T = np.arange(0, T_END, DT)
rng = np.random.default_rng(3)

def gauss_train(rate, duty, jitter=0.0):     # intensity envelope of Gaussian bursts, mean 1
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

WAVES = [
    ("continuous", np.ones_like(T), S6, "-"),
    ("square bursts, 1 kHz, duty 25 %", square_train(1000, 0.25), S4, "-"),
    ("Gaussian bursts, 1 kHz, duty 25 %", gauss_train(1000, 0.25), S1, "-"),
    ("sine modulation at the drop resonance", 1 + np.cos(2 * math.pi * F0 * T), S3, "-"),
    ("Gaussian bursts at the drop resonance", gauss_train(F0, 0.25), S2, "-"),
    ("as above, rate jittered by 10 %", gauss_train(F0, 0.25, 0.1), S5, "--"),
]

def speed(env, levels):                       # mean contact-line speed for each mean level, m/s
    phi = 10 ** ((np.asarray(levels) - L_NEED) / 10)       # mean force / pinning force
    x = np.zeros(len(phi)); v = np.zeros(len(phi)); y = np.zeros(len(phi)); y_skip = None
    for i, e in enumerate(env):
        f = phi * F_R * e
        fs = K_SP * (x - y)
        a = (f - fs - C_D * v) / M
        v += a * DT; x += v * DT
        y += np.where(np.abs(fs) > F_R, (fs - np.sign(fs) * F_R) / XI, 0.0) * DT
        if y_skip is None and T[i] >= T_SKIP: y_skip = y.copy()
    return (y - y_skip) / (T_END - T_SKIP)

LEV = np.arange(140.0, 166.01, 0.5)
res = []
for name, env, col, ls in WAVES:
    sp = speed(env, LEV)
    thr = LEV[np.argmax(sp > 1e-3)] if (sp > 1e-3).any() else float("nan")
    pk = 10 * math.log10(env[T > T_SKIP].max())
    res.append((name, col, ls, sp, thr, pk))
    print(f"{name}: unpins (1 mm/s) at a mean level of {thr:.1f} dB, peak {thr + pk:.1f} dB (peak/mean {pk:.1f} dB); at {L_RATED} dB mean: {1e3*sp[np.argmin(np.abs(LEV-L_RATED))]:.1f} mm/s")

RATES = np.array([50, 75, 100, 150, 200, 250, 280, 300, 320, 350, 400, 500, 700, 1000, 1500, 2000])
thr_rate = []
for r in RATES:
    sp = speed(gauss_train(r, 0.25), LEV)
    thr_rate.append(LEV[np.argmax(sp > 1e-3)] if (sp > 1e-3).any() else np.nan)
print("Threshold of Gaussian bursts (duty 25 %) against burst rate: " + ", ".join(f"{r} Hz {t:.1f} dB" for r, t in zip(RATES, thr_rate)))

fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.0), gridspec_kw={"width_ratios": [1.25, 1]})
a = axs[0]
for name, col, ls, sp, thr, pk in res:
    a.plot(LEV, sp * 1e3, color=col, ls=ls, label=name)
a.axvline(L_NL, color=TXT2, lw=0.8, ls=":")
a.text(L_NL - 0.3, 0.45, "10 x 5", rotation=90, ha="right", va="center", fontsize=7, color=TXT2, transform=a.get_xaxis_transform())
a.axvline(L_77, color=TXT2, lw=0.8, ls=":")
a.text(L_77 - 0.3, 0.45, "7 x 7", rotation=90, ha="right", va="center", fontsize=7, color=TXT2, transform=a.get_xaxis_transform())
a.set_xlabel("mean level at the focus (dB)"); a.set_ylabel("drop speed (mm/s)")
a.set_title("(a) speed of a 1 mm drop", fontsize=9)
a.set_xlim(146, 167); a.set_ylim(0, 100)
a.legend(fontsize=6.5, frameon=True, facecolor="white", edgecolor="none", framealpha=1, loc="upper left")
a.grid(color=GRID, lw=0.5)
b = axs[1]
b.semilogx(RATES, thr_rate, color=S2, marker="o", ms=3)
b.axvline(F0, color=TXT2, lw=0.8, ls=":")
b.text(F0 * 1.05, 0.98, "drop resonance", rotation=90, ha="left", va="top", fontsize=7, color=TXT2, transform=b.get_xaxis_transform())
b.axhline(L_NEED, color=S6, lw=0.8, ls="--")
b.set_xlabel("burst rate (Hz)"); b.set_ylabel("mean level to unpin (dB)")
b.set_title("(b) Gaussian bursts, duty 25 %", fontsize=9)
b.grid(color=GRID, lw=0.5)
fig.tight_layout()
fig.savefig(OUT + "drop_model.pdf", bbox_inches="tight", metadata=META); plt.close(fig)
