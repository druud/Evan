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
