# Checks of the element model (B144): the levitator array of the paper's reference pmcfocus with the same element and non-linear estimate, and the grating lobes of one 7 x 7 panel at 10 mm pitch when steered.
# Prints the numbers used in the text. Element model: make_model.py, up to its speakers.
import math
import os
import numpy as np

SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_model.py")).read()
exec(SRC[:SRC.index("# Speakers along the four edges")])

def fund(sig):                                         # fundamental left after distortion, as make_model.py
    if sig <= 1: return float(2 * j1(np.array(sig)) / sig) if sig > 1e-6 else 1.0
    if sig >= 3: return 2 / (1 + sig)
    a, b = math.log(fund(1.0)), math.log(fund(3.0)); return math.exp(a + (b - a) * (sig - 1) / 2)

def pfree(pts, ep, ea, w):                             # free-field pressure of elements ep (axes ea) with drive w at rated amplitude
    d = pts[:, None, :] - ep[None, :, :]; r = np.linalg.norm(d, axis=-1)
    cos_t = np.einsum("pek,ek->pe", d, ea) / r
    return (P1_ELEM * piston(cos_t) * np.exp(1j * K * r - ALPHA * r) / r) @ w

# Levitator: 17 x 17 grid at 10 mm without the 4 corners = 285 elements, focus 200 mm on the axis, phase-only at rated drive
g = (np.arange(17) - 8) * 0.010
U, V = np.meshgrid(g, g); m = ~((np.abs(U) == 0.08) & (np.abs(V) == 0.08))
ep = np.column_stack([U[m], V[m], 0 * U[m]]); ea = np.tile([0, 0, 1.0], (len(ep), 1))
F0 = np.array([[0, 0, 0.2]])
w = np.exp(-1j * K * np.linalg.norm(F0 - ep, axis=1))
p = abs(pfree(F0, ep, ea, w)[0])
s = np.linspace(0, 0.2, 801)[1:]; ray = np.column_stack([0 * s, 0 * s, s])
BETA_NL, RHO_NL = 1.2, 1.2                             # as make_model.py
sig = BETA_NL * K / (RHO_NL * C_A ** 2) * (math.sqrt(2) * np.abs(pfree(ray, ep, ea, w))).sum() * (s[1] - s[0])
print(f"Levitator: {len(ep)} elements, focus 0.2 m: linear {p:.0f} Pa rms ({db(p):.1f} dB); shock parameter on the axis {sig:.2f}; with the loss {p*fund(sig):.0f} Pa ({db(p*fund(sig)):.1f} dB); measured 2585 Pa (drive not stated)")

# One 7 x 7 panel at PITCH, steered in the plane of its rows: strongest lobe outside +-12 deg of the main lobe, 0.7 m away
gi = (np.arange(7) - 3) * PITCH
U, V = np.meshgrid(gi, gi); ep = np.column_stack([U.ravel(), V.ravel(), 0 * U.ravel()]); ea = np.tile([0, 0, 1.0], (49, 1))
th = np.radians(np.linspace(-89, 89, 713))
for st in (0, 10, 20, 30, 45):
    f = 0.7 * np.array([[math.sin(math.radians(st)), 0, math.cos(math.radians(st))]])
    w = np.exp(-1j * K * np.linalg.norm(f - ep, axis=1))
    arc = 0.7 * np.column_stack([np.sin(th), 0 * th, np.cos(th)])
    L = db(pfree(arc, ep, ea, w)); i0 = np.argmax(L)
    i1 = np.argmax(np.where(np.abs(np.degrees(th) - st) > 12, L, -999))
    gl = math.sin(math.radians(st)) - LAM / PITCH
    print(f"Panel 7 x 7 at {PITCH*1e3:.0f} mm, steered {st:2d} deg: main lobe {L[i0]:.1f} dB at {math.degrees(th[i0]):.0f} deg; strongest other lobe {L[i1]-L[i0]:+.1f} dB at {math.degrees(th[i1]):.0f} deg"
          + (f" (grating lobe direction {math.degrees(math.asin(gl)):.0f} deg)" if gl >= -1 else ""))

# Acoustic power of one element at rated drive: on-axis intensity at 1 m times 4 pi m^2 over the directivity factor of the piston in its baffle
th = np.linspace(1e-6, math.pi / 2, 20001)
D2 = np.abs(piston(np.cos(th))) ** 2
Q_DIR = 4 * math.pi / np.trapezoid(D2 * 2 * math.pi * np.sin(th), th)
P_EL = P1_ELEM ** 2 / (1.2 * C_A) * 4 * math.pi / Q_DIR
print(f"Element at rated drive: directivity factor {Q_DIR:.2f}, acoustic power {P_EL:.3f} W; "
      + ", ".join(f"{n} elements {n * P_EL:.0f} W" for n in (311, 515, 528, 687, 981, 1049, 1244, 1700, 3234)))
