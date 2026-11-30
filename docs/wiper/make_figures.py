# Generates the wiper paper's figures (PDF) and prints the model numbers used in the text.
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch

S1, S2, S3, S4 = "#0072B2", "#D55E00", "#009E73", "#CC79A7"  # Okabe-Ito blue, vermillion, green, purple
TXT, TXT2, GRID = "#191919", "#666666", "#e3e3e3"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TXT2,
    "axes.labelcolor": TXT, "xtick.color": TXT2, "ytick.color": TXT2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "lines.linewidth": 2, "pdf.fonttype": 42,
})
OUT = "fig/"

# Constants
G_ACC = 9.81
RHO_W, RHO_A, GAMMA, C_W, C_A = 1000.0, 1.2, 0.072, 1480.0, 343.0
L_VAP = 2.26e6                      # J/kg
RHO_G, G_GLASS, NU_G = 2520.0, 29.8e9, 0.22
E_GLASS = 2 * G_GLASS * (1 + NU_G)
H_GLASS = 4.2e-3                    # two 2.1 mm plies, PVB not counted in the stiffness
RHO_PVB, H_PVB = 1070.0, 0.76e-3
MS = RHO_G * H_GLASS + RHO_PVB * H_PVB  # areal mass, kg/m2
A_SCREEN, BETA = 1.5, math.radians(30)  # windscreen area, angle to the horizontal
K_U, CD, K_RET = 0.5, 1.0, 1.0      # local air speed fraction, drop drag coefficient, retention factor

def lwc(R):                         # Marshall-Palmer liquid water content, kg/m3 (R in mm/h)
    lam = 4.1 * R ** -0.21          # 1/mm
    return RHO_W * math.pi * 8000 * 1e-9 / lam ** 4

def water_flow(R, v_kmh):           # kg/s onto the windscreen
    return R / 3600 * A_SCREEN * math.cos(BETA) + lwc(R) * v_kmh / 3.6 * A_SCREEN * math.sin(BETA)

def cap(d, theta):                  # spherical cap of the volume of a sphere of diameter d
    V = math.pi * d ** 3 / 6
    f = (2 - 3 * math.cos(theta) + math.cos(theta) ** 3) / 3
    rs = (V / (math.pi * f)) ** (1 / 3)
    w = 2 * rs * math.sin(theta)
    h = rs * (1 - math.cos(theta))
    A_front = rs ** 2 * (theta - math.sin(theta) * math.cos(theta))
    return V, w, h, A_front

SURF = {  # name: (advancing, receding) contact angle, degrees; assumed values
    "untreated glass": (40, 15),
    "hydrophobic coating": (110, 90),
    "superhydrophobic": (160, 152),
}

def retention(d, ta, tr):
    th = math.radians((ta + tr) / 2)
    V, w, h, A = cap(d, th)
    return K_RET * GAMMA * w * (math.cos(math.radians(tr)) - math.cos(math.radians(ta))), V, A

def shed_speed(d, ta, tr):          # car speed (km/h) at which air drag moves the drop up the glass
    Fr, V, A = retention(d, ta, tr)
    F = Fr + RHO_W * V * G_ACC * math.sin(BETA)
    return math.sqrt(2 * F / (RHO_A * CD * A)) / K_U * 3.6

def d_gravity(ta, tr):              # smallest drop that slides down under gravity alone
    lo, hi = 1e-5, 2e-2
    for _ in range(80):
        m = (lo + hi) / 2
        Fr, V, _ = retention(m, ta, tr)
        lo, hi = (m, hi) if RHO_W * V * G_ACC * math.sin(BETA) < Fr else (lo, m)
    return hi

def f_drop(d):                      # n = 2 Rayleigh mode of a free drop, Hz
    R = d / 2
    return math.sqrt(8 * GAMMA / (RHO_W * R ** 3)) / (2 * math.pi)

D_FLEX = E_GLASS * H_GLASS ** 3 / (12 * (1 - NU_G ** 2))
def c_flex(f):
    return (D_FLEX / MS) ** 0.25 * math.sqrt(2 * math.pi * f)

def decay_len(f, eta):              # amplitude e-folding length of a flexural wave, m
    return 2 * (2 * c_flex(f)) / (2 * math.pi * f * eta)

C_T = math.sqrt(G_GLASS / RHO_G)
C_R = (0.862 + 1.14 * NU_G) / (1 + NU_G) * C_T
F_COINC = C_A ** 2 / (2 * math.pi) * math.sqrt(MS / D_FLEX)

# ---- numbers for the text
print(f"E glass {E_GLASS/1e9:.1f} GPa, areal mass {MS:.1f} kg/m2, D {D_FLEX:.0f} N m")
for R in (2, 10, 50):
    print(f"R={R} mm/h: LWC {lwc(R)*1e3:.2f} g/m3; flow 0/50/100/130 km/h: "
          + ", ".join(f"{water_flow(R, v)*1e3:.1f}" for v in (0, 50, 100, 130)) + " g/s; "
          f"evaporation at 100 km/h {water_flow(R, 100)*L_VAP/1e3:.1f} kW")
for name, (ta, tr) in SURF.items():
    Fr, V, A = retention(1e-3, ta, tr)
    print(f"{name}: F_r(1 mm) {Fr*1e6:.1f} uN, m {RHO_W*V*1e6:.2f} mg, a_req {Fr/(RHO_W*V):.1f} m/s2, "
          f"gravity-only d {d_gravity(ta, tr)*1e3:.2f} mm, shed speed 0.5/1/2 mm "
          + "/".join(f"{shed_speed(d*1e-3, ta, tr):.0f}" for d in (0.5, 1, 2)) + " km/h, "
          f"US power per drop {Fr*C_W*1e3:.1f} mW")
for d in (0.5, 1, 2, 4):
    print(f"drop {d} mm: f2 {f_drop(d*1e-3):.0f} Hz")
for f in (100, 1e3, 28e3, 40e3, 100e3):
    print(f"f {f:.0f} Hz: c_flex {c_flex(f):.0f} m/s, lambda {c_flex(f)/f*100:.1f} cm, "
          f"decay eta .05/.2: {decay_len(f,.05):.2f}/{decay_len(f,.2):.2f} m")
print(f"c_t {C_T:.0f}, c_R {C_R:.0f} m/s, Rayleigh angle in water {math.degrees(math.asin(C_W/C_R)):.1f} deg, "
      f"lambda_R at 1/3 MHz {C_R/1e6*1e3:.2f}/{C_R/3e6*1e3:.2f} mm, coincidence {F_COINC:.0f} Hz")
# low-frequency shaking: hydrophobic coating, 1 mm drop, drop resonance gain Q
ta, tr = SURF["hydrophobic coating"]
Fr, V, _ = retention(1e-3, ta, tr)
for Q in (1, 5):
    a = Fr / (RHO_W * V) / Q
    f = f_drop(1e-3)
    u = a / (2 * math.pi * f)
    for sigma in (0.01, 0.1):
        P = RHO_A * C_A * sigma * A_SCREEN * u ** 2 / 2
        print(f"LF Q={Q} sigma={sigma}: a {a:.1f} m/s2, x {a/(2*math.pi*f)**2*1e6:.0f} um, "
              f"u {u*1e3:.1f} mm/s, P_ac {P*1e3:.2f} mW, Lw {10*math.log10(P/1e-12):.0f} dB")
# ultrasonic plate vibration loss power at 1 g on the whole pane, eta 0.2
for f in (28e3, 40e3):
    u = G_ACC / (2 * math.pi * f)
    print(f"US {f/1e3:.0f} kHz at 1 g: x {G_ACC/(2*math.pi*f)**2*1e9:.2f} nm, "
          f"loss power {2*math.pi*f*0.2*0.5*MS*u**2*A_SCREEN*1e3:.3f} mW")
# ultrasonic budget: pane-wide acceleration affordable, and the ultrasound radiated into the cabin
for f in (28e3, 40e3):
    for ag in (30, 100, 300):
        u = ag * G_ACC / (2 * math.pi * f)
        Ploss = 2 * math.pi * f * 0.2 * 0.5 * MS * u ** 2 * A_SCREEN
        Prad = RHO_A * C_A * A_SCREEN * u ** 2 / 2
        print(f"US {f/1e3:.0f} kHz at {ag} g: x {ag*G_ACC/(2*math.pi*f)**2*1e9:.0f} nm, loss {Ploss:.1f} W, "
              f"radiated per side {Prad*1e3:.1f} mW, Lw {10*math.log10(Prad/1e-12):.0f} dB")
# air blade
for U, slot in ((40, 1e-3), (60, 1e-3)):
    Q = 1.2 * slot * U
    print(f"air blade 1.2 m x {slot*1e3:.0f} mm at {U} m/s: {Q*1e3:.0f} l/s, air power {0.5*RHO_A*Q*U**2:.0f} W")
print(f"surface energy of 5 um mist: {6*GAMMA/(RHO_W*5e-6):.0f} J/kg vs evaporation {L_VAP/1e3:.0f} kJ/kg")

def style_title(ax, t):
    ax.set_title(t, loc="left", fontsize=9.5, color=TXT)

# ---- Fig 1: water onto the windscreen
fig, ax = plt.subplots(figsize=(5.4, 3.0))
vs = list(range(0, 131, 5))
for R, c in ((2, S1), (10, S2), (50, S3)):
    y = [water_flow(R, v) * 1e3 for v in vs]
    ax.plot(vs, y, color=c)
    ax.annotate(f"{R} mm/h", (vs[-1], y[-1]), xytext=(4, 0), textcoords="offset points",
                va="center", fontsize=8.5, color=TXT)
ax.set_yscale("log"); ax.set_xlim(0, 160); ax.set_ylim(0.5, 300)
ax.set_xlabel("Car speed (km/h)"); ax.set_ylabel("Water onto the windscreen (g/s)")
ax2 = ax.secondary_yaxis("right", functions=(lambda g: g * L_VAP / 1e6, lambda k: k * 1e6 / L_VAP))
ax2.set_ylabel("Power to evaporate it (kW)", color=TXT)
style_title(ax, "Rain on a 1.5 m² windscreen at 30°")
fig.tight_layout(); fig.savefig(OUT + "water.pdf"); plt.close(fig)

# ---- Fig 2: car speed at which airflow moves a drop
fig, ax = plt.subplots(figsize=(5.4, 3.0))
ds = [x / 100 for x in range(20, 401, 5)]
for (name, (ta, tr)), c in zip(SURF.items(), (S2, S1, S3)):
    y = [shed_speed(d * 1e-3, ta, tr) for d in ds]
    ax.plot(ds, y, color=c, label=name)
    dg = d_gravity(ta, tr) * 1e3
    if dg < 4:
        ax.axvline(dg, color=c, lw=0.8, ls=(0, (3, 3)))
ax.set_yscale("log"); ax.set_ylim(10, 2000); ax.set_xlim(0.2, 4)
ax.axhspan(10, 130, color=GRID, alpha=0.5, lw=0)
ax.text(3.95, 118, "normal driving speeds", ha="right", va="top", fontsize=8, color=TXT2)
ax.set_xlabel("Drop diameter (mm)"); ax.set_ylabel("Car speed to move the drop (km/h)")
ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0.1, 1.0))
style_title(ax, "Air drag against pinning and gravity (dashed: slides down by itself)")
fig.tight_layout(); fig.savefig(OUT + "shedding.pdf"); plt.close(fig)

# ---- Fig 3: plate waves in the windscreen
fig, ax = plt.subplots(figsize=(5.4, 3.0))
fs = [10 ** (1.5 + x / 50) for x in range(0, 201)]
ax.plot(fs, [c_flex(f) / f for f in fs], color=S1, label="wavelength")
ax.plot(fs, [decay_len(f, 0.05) for f in fs], color=S2, label="decay length, loss factor 0.05")
ax.plot(fs, [decay_len(f, 0.2) for f in fs], color=S3, label="decay length, loss factor 0.2")
for f0 in (20e3,):
    ax.axvline(f0, color=TXT2, lw=0.8, ls=(0, (3, 3)))
ax.axvspan(40, 1000, color=GRID, alpha=0.5, lw=0)
ax.text(200, 40, "drop\nresonances", ha="center", fontsize=8, color=TXT2)
ax.text(22e3, 30, "inaudible", fontsize=8, color=TXT2)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(30, 3.2e5)
ax.set_ylim(0.002, 100)
ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Length (m)")
ax.legend(frameon=False, fontsize=8, loc="lower left")
style_title(ax, "Bending waves in a laminated windscreen (thin-plate model)")
fig.tight_layout(); fig.savefig(OUT + "plate_waves.pdf"); plt.close(fig)

# ---- Fig 4: test rig schematic
fig, ax = plt.subplots(figsize=(5.4, 3.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.3); ax.set_aspect("equal"); ax.axis("off")
x0, y0, L = 3.0, 1.0, 4.6
x1, y1 = x0 + L * math.cos(BETA), y0 + L * math.sin(BETA)
ax.add_patch(Polygon([(x0, y0), (x1, y1), (x1 + 0.12, y1 - 0.2), (x0 + 0.12, y0 - 0.2)],
                     closed=True, fc=S1, ec=S1, alpha=0.35))
ax.text(2.6, 2.9, "windscreen in frame,\ntilt 20–60°", fontsize=8, color=TXT)
for t, lab in ((0.04, "actuators at the edge\n(black band)"), (0.97, None)):
    xa, ya = x0 + t * L * math.cos(BETA), y0 + t * L * math.sin(BETA)
    ax.add_patch(Rectangle((xa - 0.13, ya - 0.33), 0.26, 0.2, fc=S2, ec=S2))
    if lab:
        ax.annotate(lab, (xa, ya - 0.33), xytext=(1.2, 0.05), fontsize=8, color=TXT,
                    arrowprops=dict(arrowstyle="-", color=TXT2, lw=0.7))
for xn in (4.0, 5.5, 7.0):
    ax.add_patch(Rectangle((xn - 0.15, 5.6), 0.3, 0.25, fc=S3, ec=S3))
    for dx in (-0.25, 0, 0.25):
        ax.plot([xn, xn + dx], [5.6, 4.6], color=S3, lw=0.8, ls=(0, (2, 2)))
ax.text(7.4, 5.65, "rain nozzles\n1–50 mm/h", fontsize=8, color=TXT)
ax.add_patch(Rectangle((0.2, 0.55), 1.5, 0.8, fc="none", ec=TXT2, lw=1))
ax.text(0.95, 0.95, "blower\n+ duct", ha="center", va="center", fontsize=8, color=TXT)
ax.add_patch(FancyArrowPatch((1.75, 0.95), (3.4, 1.55), arrowstyle="-|>", mutation_scale=12,
                             color=S4, lw=1.5))
ax.text(1.8, 1.55, "air 0–30 m/s", fontsize=8, color=TXT)
ax.add_patch(Rectangle((6.0, 0.3), 0.6, 0.4, fc=TXT2, ec=TXT2))
ax.plot([6.3, 6.0], [0.7, 2.6], color=TXT2, lw=0.8, ls=(0, (2, 2)))
ax.text(6.8, 0.35, "camera + chart behind\nthe glass; microphone", fontsize=8, color=TXT)
ax.text(0.2, 5.9, "Bench rig, side view (not to scale)", fontsize=9.5, color=TXT)
fig.tight_layout(); fig.savefig(OUT + "rig.pdf"); plt.close(fig)

# ---- actuator layout: actuators along top and bottom edges, pane height H, target acceleration at the centre
H_PANE, W_PANE = 1.0, 1.5
def edge_power(f, eta, a_centre_g):
    w = 2 * math.pi * f
    L = decay_len(f, eta)
    cg = 2 * c_flex(f)
    u_c = a_centre_g * G_ACC / w
    u_e = math.sqrt(u_c ** 2 / 2) * math.exp((H_PANE / 2) / L)  # each edge supplies half the centre energy
    P = 2 * W_PANE * 0.5 * MS * u_e ** 2 * cg                     # two edges, energy flux into the pane
    return L, math.exp(-(H_PANE / 2) / L), u_e * w / G_ACC, P
for f in (20e3, 28e3, 40e3):
    for eta in (0.05, 0.1, 0.2):
        L, r, a_e, P = edge_power(f, eta, 30)
        print(f"layout f {f/1e3:.0f} kHz eta {eta}: L {L:.2f} m, centre/edge {r:.3f}, "
              f"edge accel for 30 g centre {a_e:.0f} g, power {P:.1f} W")

fig, ax = plt.subplots(figsize=(5.4, 3.0))
ys = [i / 200 for i in range(0, 201)]
for (eta, c) in ((0.05, S1), (0.1, S2), (0.2, S3)):
    L = decay_len(28e3, eta)
    amp = [math.sqrt((math.exp(-2 * y / L) + math.exp(-2 * (H_PANE - y) / L)) / 2) for y in ys]
    a0 = amp[100]
    ax.plot(ys, [x / a0 for x in amp], color=c, label=f"loss factor {eta}")
ax.set_yscale("log"); ax.set_xlim(0, 1); ax.set_ylim(0.8, 1e3)
ax.set_xlabel("Position across the windscreen height (m)"); ax.set_ylabel("Amplitude / amplitude at centre")
ax.legend(frameon=False, fontsize=8, loc="upper center")
style_title(ax, "28 kHz, actuators along top and bottom edges")
fig.tight_layout(); fig.savefig(OUT + "layout.pdf"); plt.close(fig)


# ---- focused ultrasound through the air (A86): N cooperating speakers, grazing along the glass
def focus_level(d, ta, tr):         # SPL (dB re 20 uPa) at the focus that pushes a drop along the glass
    Fr, V, A = retention(d, ta, tr)
    I = Fr * C_A / (2 * A)          # full reflection at the drop
    return 20 * math.log10(math.sqrt(I * RHO_A * C_A) / 20e-6), I
for name, (ta, tr) in SURF.items():
    L, I = focus_level(1e-3, ta, tr)
    print(f"focus {name}: 1 mm drop {L:.0f} dB ({I/1e4:.2f} W/cm2); per speaker N=3/6/12: "
          + "/".join(f"{L - 20*math.log10(n):.0f}" for n in (3, 6, 12)) + " dB")
print(f"40 kHz: wavelength {C_A/40e3*1e3:.1f} mm, crossed-beam spot ~{C_A/40e3/2*1e3:.1f} mm")
fig, ax = plt.subplots(figsize=(5.4, 3.0))
ns = list(range(1, 17))
for (name, (ta, tr)), c in zip(SURF.items(), (S2, S1, S3)):
    L, _ = focus_level(1e-3, ta, tr)
    ax.plot(ns, [L - 20 * math.log10(n) for n in ns], color=c, marker="o", ms=3, label=name)
ax.axvline(3, color=TXT2, lw=0.8, ls=(0, (3, 3)))
ax.set_xlim(1, 16); ax.set_ylim(120, 170)
ax.set_xlabel("Number of cooperating speakers"); ax.set_ylabel("Level each speaker adds at the focus (dB)")
ax.legend(frameon=False, fontsize=8, loc="upper right")
style_title(ax, "Pushing a 1 mm drop along the glass with 40 kHz from the edges")
fig.tight_layout(); fig.savefig(OUT + "focus.pdf"); plt.close(fig)
