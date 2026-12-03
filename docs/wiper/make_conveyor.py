# Standing wave on the glass as a conveyor for small drops (B148): the focus of make_model.py served at once from above and from below the drop,
# phase-only at rated drive, each group scaled by its non-linear loss; Gor'kov force on a small rigid sphere along the glass against the pinning force;
# moving the pattern by the phase between the two groups. Prints the numbers used in the text. Field model: make_model.py, up to its pedestrian zone.
import math
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_model.py")).read()
exec(SRC[:SRC.index("# Pedestrian zone")])
from common import retention, SURF, r_image, need_level, L_77

OMEGA = 2 * math.pi * F
T_UP = EV - normal(PF)[0] * EV.dot(normal(PF)[0]); T_UP /= np.linalg.norm(T_UP)
T_AC = np.cross(normal(PF)[0], T_UP)

def group(sign):                                     # elements whose beams run up (+1) or down (-1) the glass through the drop, phase-only at rated drive
    sel = (dirs @ (sign * T_UP) > 0.5) & (np.abs(gf_all) > 0)
    g = gf_all[sel]; w = np.conj(g) / np.abs(g)
    return sel, w

def loss(sel, w):                                    # amplitude factor of the non-linear loss of this group's beams at the focus (make_model.py nl_check)
    global SEL, gf, SPK_USED
    keep = (SEL, gf, SPK_USED)
    SEL, gf, SPK_USED = sel, gf_all[sel], sorted(set(ESPK[sel]))
    sig, lin, nlv = nl_check(w)
    SEL, gf, SPK_USED = keep
    return 10 ** ((nlv - lin) / 20), np.median(sig)

S = np.arange(-15e-3, 15e-3 + 1e-9, 0.05e-3)          # along the glass through the drop, m
H_ = 0.05e-3
def line(du):
    return np.array([PF[0] + s * T_UP + du * T_AC for s in S])

(su, wu), (sd, wd) = group(+1), group(-1)
fu, sgu = loss(su, wu); fd, sgd = loss(sd, wd)
print(f"Conveyor at the focus of make_model.py: {su.sum()} elements push up ({len(set(ESPK[su]))} speakers), {sd.sum()} push down ({len(set(ESPK[sd]))} speakers); frequency {F/1e3:.0f} kHz")
for name, (au, ad) in (("linear", (1.0, 1.0)), ("non-linear loss included", (fu, fd))):
    def P(du, ph=0.0):
        return au * field(line(du), wu, su) + ad * np.exp(1j * ph) * field(line(du), wd, sd)
    p0 = P(0.0)
    lu = db(au * field(PF, wu, su))[0]; ld = db(ad * field(PF, wd, sd))[0]
    dps = np.gradient(p0, S); dpa = (P(H_) - P(-H_)) / (2 * H_)
    u_per_v = np.abs(p0) ** 2 / (2 * RHO_A * C_A ** 2) - 0.75 * RHO_A * (np.abs(dps) ** 2 + np.abs(dpa) ** 2) / (OMEGA * RHO_A) ** 2   # Gor'kov potential per volume, rigid dense sphere
    f_per_v = -np.gradient(u_per_v, S)
    mid = np.abs(S) < 5e-3
    pk = np.abs(p0[mid]); i = np.argsort(-pk)
    print(f"  {name}: each beam group at the drop {lu:.1f} / {ld:.1f} dB (median shock parameter {sgu:.2f} / {sgd:.2f}); pattern within 5 mm: max {db(pk.max()):.1f} dB, "
          f"min {db(pk.min()):.1f} dB; peak force per volume {np.abs(f_per_v[mid]).max():.3g} N/m^3")
    ta, tr = SURF["hydrophobic coating"]
    row = []
    if name != "linear": LINE, FPV = (db(au * field(line(0.0), wu, su)), db(ad * field(line(0.0), wd, sd)), db(p0)), np.abs(f_per_v[mid]).max()
    for d in (0.5e-3, 0.75e-3, 1e-3, 1.5e-3, 2e-3):
        Fr = retention(d, ta, tr)[0]; V = math.pi * d ** 3 / 6           # drop volume: half the sphere of drop and image
        Fm = V * np.abs(f_per_v[mid]).max()
        row.append(f"{d*1e3:.2f} mm {10*math.log10(Fm/Fr):+.1f} dB (kR {K*r_image(d):.2f})")
    print("    standing-wave force over pinning, coated glass: " + ", ".join(row))
    # moving the pattern: the intensity minimum nearest the drop, followed while the phase of the lower group steps by pi/16
    def node(q, s0):
        m = np.abs(q) ** 2; loc = np.where((m[1:-1] < m[:-2]) & (m[1:-1] < m[2:]))[0] + 1
        return S[loc[np.argmin(np.abs(S[loc] - s0))]]
    s0 = node(p0, 0.0); s1 = s0
    for k in range(1, 9): s1 = node(P(0.0, k * math.pi / 16), s1)
    m = np.abs(p0[mid]) ** 2; loc = np.where((m[1:-1] < m[:-2]) & (m[1:-1] < m[2:]))[0] + 1
    spacing = np.median(np.diff(S[mid][loc]))
    print(f"    node spacing {spacing*1e3:.2f} mm (half wavelength {LAM/2*1e3:.2f} mm); a node moves {abs(s1-s0)*1e3:.2f} mm for a phase step of pi/2 in the lower group")

# Figure: (a) level along the glass through the drop, non-linear loss included; (b) force over pinning against drop size, coated glass
OK = ["#0072B2", "#D55E00", "#009E73", "#CC79A7"]
fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
ax[0].plot(S * 1e3, LINE[0], color=OK[0], lw=1, label="beams up the glass")
ax[0].plot(S * 1e3, LINE[1], color=OK[1], lw=1, label="beams down the glass")
ax[0].plot(S * 1e3, LINE[2], color="k", lw=1, label="both: standing wave")
ax[0].set_xlim(-10, 10); ax[0].set_ylim(140, 180); ax[0].set_xlabel("Distance up the glass from the drop (mm)"); ax[0].set_ylabel("Level (dB)")
ax[0].legend(fontsize=7, loc="lower left"); ax[0].set_title("(a)", fontsize=9)
dd = np.linspace(0.5e-3, 2.5e-3, 41); ta, tr = SURF["hydrophobic coating"]
sw = [10 * math.log10(math.pi * d ** 3 / 6 * FPV / retention(d, ta, tr)[0]) for d in dd]
st = [L_77 - need_level(d, ta, tr) for d in dd]
ax[1].plot(dd * 1e3, sw, color="k", label="standing wave, both groups")
ax[1].plot(dd * 1e3, st, color=OK[0], ls="--", label=f"one focus, steady ({L_77} dB)")
ax[1].axhline(0, color="grey", lw=0.6)
ax[1].set_xlabel("Drop diameter (mm)"); ax[1].set_ylabel("Force over pinning (dB)"); ax[1].legend(fontsize=7); ax[1].set_title("(b)", fontsize=9)
fig.tight_layout()
fig.savefig(OUT + f"conveyor_{NX_E}x{NZ_E}_{F/1e3:.0f}k.pdf", metadata=META)

# Following a sliding pattern (B151): overdamped contact-line slip as in make_drop.py (speed V_SLIP at a net force of the pinning force),
# gravity and air drag along the glass included (air pushes up the glass, make_figures.py drag model); the phase of the lower group ramps so that
# the nodes move 5 mm; non-linear loss included
from common import G_ACC, RHO_W, K_U, CD
V_SLIP = 0.1
def parts(a, b):                                     # |a + e^{i phi} b|^2 = c0 + Re(c1 e^{i phi})
    return np.abs(a) ** 2 + np.abs(b) ** 2, 2 * np.conj(a) * b
pu, pd = fu * field(line(0.0), wu, su), fd * field(line(0.0), wd, sd)
gu = (fu * field(line(H_), wu, su) - fu * field(line(-H_), wu, su)) / (2 * H_)
gd = (fd * field(line(H_), wd, sd) - fd * field(line(-H_), wd, sd)) / (2 * H_)
cp = parts(pu, pd); cs = parts(np.gradient(pu, S), np.gradient(pd, S)); ca = parts(gu, gd)
KP, KV = 1 / (2 * RHO_A * C_A ** 2), 0.75 * RHO_A / (OMEGA * RHO_A) ** 2
F0 = -np.gradient(KP * cp[0] - KV * (cs[0] + ca[0]), S)
F1 = -np.gradient(KP * cp[1] - KV * (cs[1] + ca[1]), S)
def fpv(x, ph):                                      # force per volume along the glass at positions x for phases ph, N/m^3
    c = np.interp(x, S, F1.real) + 1j * np.interp(x, S, F1.imag)
    return np.interp(x, S, F0) + (c * np.exp(1j * ph)).real
Ut = -np.cumsum(F0 + F1.real) * (S[1] - S[0]); near = np.abs(S) < 3e-3
x_start = S[near][np.argmin(Ut[near])]
PH_PER_M = (math.pi / 2) / 1.35e-3
UF0, UF1 = np.cumsum(-F0) * (S[1] - S[0]), np.cumsum(-F1) * (S[1] - S[0])
def node_track(dirn):                                # the potential minimum that starts at x_start, followed to the end of the ramp
    xn = x_start
    for k in range(1, 201):
        u = UF0 + (UF1 * np.exp(1j * dirn * PH_PER_M * TRAVEL * k / 200)).real
        loc = np.where((u[1:-1] < u[:-2]) & (u[1:-1] < u[2:]))[0] + 1
        xn = S[loc[np.argmin(np.abs(S[loc] - xn))]]
    return xn
SPEEDS = np.logspace(-3, 1, 41)                       # node speed, m/s
TRAVEL, N = 5e-3, 40000
print(f"Following the sliding pattern (contact-line slip {V_SLIP} m/s at a net force of the pinning force; glass at {math.degrees(BETA):.0f} deg):")
for d, kmh in ((d, k) for d in (0.5e-3, 0.75e-3, 1e-3) for k in (0, 30, 50, 80)):
    Fr, _, Af = retention(d, *SURF["hydrophobic coating"]); V = math.pi * d ** 3 / 6
    Fa = 0.5 * RHO_A * CD * Af * (K_U * kmh / 3.6) ** 2
    Gs = RHO_W * V * G_ACC * math.sin(BETA) - Fa                # net force down the glass without sound
    xi = Fr / V_SLIP
    out = []
    if abs(Gs) > Fr:
        print(f"  {d*1e3:.2f} mm at {kmh} km/h: air {Fa/Fr:.2f} of pinning; moves {'up' if Gs < 0 else 'down'} the glass without sound"); continue
    for sgn, word in ((+1, "up"), (-1, "down")):
        best = None
        for dirn in (+1, -1):                        # sign of the phase ramp; keep the one that moves the drop in the asked direction
            x = np.full(len(SPEEDS), x_start); dt = TRAVEL / (SPEEDS * N)
            for k in range(N):
                ph = dirn * PH_PER_M * TRAVEL * k / N
                f = V * fpv(x, ph) - Gs
                v = np.sign(f) * np.maximum(np.abs(f) - Fr, 0) / xi
                x = x + np.clip(v * dt, -1e-6, 1e-6)
            nd = node_track(dirn)
            moved = (x - x_start) * sgn
            if (nd - x_start) * sgn > 0: best = (moved, np.abs(x - nd), (nd - x_start) * sgn)
        lock = SPEEDS[(best[1] < 1.0e-3) & (best[0] > 0.5 * best[2])]
        slow = lock[lock == SPEEDS[:len(lock)]] if len(lock) else lock
        out.append(f"{word} {slow.max()*1e3:.0f} mm/s (node {best[2]*1e3:.1f} mm, drop {best[0][0]*1e3:.1f} mm at the slowest)" if len(slow) else
                   f"{word}: not carried (node {best[2]*1e3:.1f} mm, drop {best[0][0]*1e3:.2f} mm at the slowest)")
    print(f"  {d*1e3:.2f} mm at {kmh} km/h: gravity less air along the glass {Gs/Fr:+.2f} of pinning; fastest node speed the drop follows over 5 mm: " + ", ".join(out))
