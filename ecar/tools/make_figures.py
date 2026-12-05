# Generates the paper's figures (PDF) from the plan's model assumptions.
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S1, S2, S3 = "#0072B2", "#D55E00", "#009E73"  # Okabe-Ito blue, vermillion, bluish green
TXT, TXT2, GRID = "#191919", "#666666", "#e3e3e3"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TXT2,
    "axes.labelcolor": TXT, "xtick.color": TXT2, "ytick.color": TXT2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "lines.linewidth": 2, "pdf.fonttype": 42,
})
g, r, CdA, crr = 9.81, 0.34, 0.95, 0.009
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fig", "")

def energy_per_km(v, m=2600, aux=800):
    vs = v / 3.6
    return ((0.5 * 1.2 * CdA * vs**3 + crr * m * g * vs) / 0.88 + aux) / 1000 / v

def label_end(ax, x, y, text, color, dy=0):
    ax.annotate(text, (x, y), xytext=(4, dy), textcoords="offset points",
                va="center", color=TXT, fontsize=8.5)
    ax.plot([x], [y], "o", ms=4, color=color)

# Range vs speed, AC load
fig, ax = plt.subplots(figsize=(5.4, 3.0))
speeds = list(range(50, 131, 5))
for ac, c, name in ((0, S1, "no AC"), (1500, S2, "AC 1.5 kW"), (3000, S3, "AC 3 kW")):
    rng = [63 / energy_per_km(v, aux=800 + ac) for v in speeds]
    ax.plot(speeds, rng, color=c, label=name)
    ax.annotate(name, (speeds[2], rng[2]), xytext=(0, 7), textcoords="offset points", color=TXT, fontsize=8.5)
ax.legend(frameon=False, fontsize=8, loc="upper right")
ax.set_xlim(50, 132); ax.set_ylim(150, 520)
ax.set_xlabel("Constant speed (km/h)"); ax.set_ylabel("Range (km)")
ax.set_title("Range, 70 kWh pack (63 kWh usable), 2.6 t", loc="left", fontsize=9.5, color=TXT)
fig.tight_layout(); fig.savefig(OUT + "range.pdf"); plt.close(fig)

# Acceleration v(t), 160 kW; front e-axle (wheel torque TF, power PF) + 2 rear in-wheel motors (TR, PR each)
TF, PF, TR, PR = 2300, 150e3, 450, 40e3
def run(m, Psys=160e3):
    me, v, t, dt, ts, vsl = m * 1.04, 0.0, 0.0, 0.01, [0.0], [0.0]
    while v < 130 / 3.6:
        w = max(v / r, 1e-9)
        T = min(TF, PF / w) + 2 * min(TR, PR / w)
        F = min(T / r, Psys * 0.9 / max(v, 1e-3)) - 0.5 * 1.2 * CdA * v * v - crr * m * g
        v += F / me * dt; t += dt; ts.append(t); vsl.append(v * 3.6)
    return ts, vsl
fig, ax = plt.subplots(figsize=(5.4, 3.0))
for m, c in ((2200, S1), (2600, S2), (2900, S3)):
    ts, vs = run(m)
    ax.plot(ts, vs, color=c, label=f"{m/1000:.1f} t")
    label_end(ax, ts[-1], vs[-1], f"{m/1000:.1f} t", c, dy={2200: 0, 2600: -9, 2900: 0}[m])
ax.legend(frameon=False, fontsize=8, loc="lower right")
ax.axhline(100, color=TXT2, lw=0.8, ls=(0, (3, 3)))
ax.set_xlim(0, 22); ax.set_ylim(0, 140)
ax.set_xlabel("Time (s)"); ax.set_ylabel("Speed (km/h)")
ax.set_title("Acceleration at 160 kW (both layouts)", loc="left", fontsize=9.5, color=TXT)
fig.tight_layout(); fig.savefig(OUT + "acceleration.pdf"); plt.close(fig)

# Descent braking power vs grade
fig, ax = plt.subplots(figsize=(5.4, 3.0))
grades = [x / 100 for x in range(0, 15)]
for v, c in ((50, S1), (70, S2), (90, S3)):
    vs = v / 3.6
    P = [max(0, (2600 * g * gr * vs - (crr * 2600 * g * vs + 0.5 * 1.2 * CdA * vs**3)) / 1000) for gr in grades]
    xs = [gr * 100 for gr in grades]
    ax.plot(xs, P, color=c, label=f"{v} km/h")
    label_end(ax, xs[-1], P[-1], f"{v} km/h", c)
ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0, 0.95))
ax.axhline(50, color=TXT, lw=1, ls=(0, (4, 3)))
ax.text(0.3, 52, "brake resistor, 50 kW continuous", color=TXT, fontsize=8.5)
ax.set_xlim(0, 17.5); ax.set_ylim(0, 90)
ax.set_xlabel("Downhill grade (%)"); ax.set_ylabel("Braking power (kW)")
ax.set_title("Steady braking power on a descent, 2.6 t", loc="left", fontsize=9.5, color=TXT)
fig.tight_layout(); fig.savefig(OUT + "descent.pdf"); plt.close(fig)

# Braking split bar
fig, ax = plt.subplots(figsize=(5.4, 1.5))
ax.barh([0], [0.37], color=S3, height=0.5)
ax.barh([0], [0.43], left=[0.37], color=S1, height=0.5)
ax.text(0.185, 0, "motors (regen)", ha="center", va="center", color=TXT, fontsize=8.5)
ax.text(0.585, 0, "friction brake adds the rest", ha="center", va="center", color="white", fontsize=8.5)
ax.axvline(0.15, color=TXT2, lw=0.8, ls=(0, (3, 3)))
ax.text(0.15, 0.42, "typical city stop", ha="center", color=TXT2, fontsize=8)
ax.set_xlim(0, 0.8); ax.set_ylim(-0.4, 0.6); ax.set_yticks([])
ax.grid(visible=False); ax.spines["left"].set_visible(False)
ax.set_xlabel("Deceleration (g), 2.6 t")
fig.tight_layout(); fig.savefig(OUT + "braking_split.pdf"); plt.close(fig)

# Mass budget, four-motor concept and current layout
items = [("Engine, gearbox, fuel, exhaust\n(4 motors: driveshafts too)", -320, -300), ("3rd-row seats", -45, -45),
         ("Front e-axle", 0, 90), ("Wheel units (net):\n4 / 2 rear", 120, 35), ("Electronics, buffer,\ncharger, thermal mgmt", 80, 80),
         ("Thermal battery", 35, 35), ("Traction battery 70 kWh\n(midpoint of 390–440)", 415, 415)]
fig, ax = plt.subplots(figsize=(5.4, 4.0))
ys = list(range(len(items)))[::-1]
h = 0.36
for y, (name, k4, kc) in zip(ys, items):
    for dy, kg, c in ((h / 2, k4, S3), (-h / 2, kc, S1)):
        ax.barh(y + dy, kg, color=c, height=h)
        ax.text(kg + (8 if kg >= 0 else -8), y + dy, f"{kg:+d}" if kg else "0", va="center",
                ha=("left" if kg >= 0 else "right"), color=TXT, fontsize=7.5)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=S3, label="4 in-wheel motors: net ≈ +285 kg"), Patch(color=S1, label="e-axle + 2 rear: net ≈ +310 kg")], frameon=False, fontsize=7.5, loc="upper right")
ax.set_yticks(ys); ax.set_yticklabels([n for n, _, _ in items], fontsize=8)
ax.axvline(0, color=TXT2, lw=0.8)
ax.set_xlim(-420, 720); ax.set_xlabel("Mass change vs. stock Grand Espace IV (kg)")
ax.grid(axis="y", visible=False)
ax.set_title("Mass budget of the conversion, both layouts", loc="left", fontsize=9.5, color=TXT)
fig.tight_layout(); fig.savefig(OUT + "mass_budget.pdf"); plt.close(fig)
print("figures ok")
