# Field-model prediction for the starter set (B118): one flat array of 16 by 16 elements, aimed at a focus on a flat rigid pane from a distance and an elevation angle.
# Prints focus level and spot size on the pane, linear acoustics at rated drive. Element model: make_model.py, up to its speakers.
import math
import os
import numpy as np

SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_model.py")).read()
exec(SRC[:SRC.index("# Speakers along the four edges")])
N_SIDE = 16
PITCH_S = 10.5e-3                                      # element pitch of the starter array, m

def array(dist, elev):                                 # element positions and axes; focus at the origin on the pane z = 0, beam travelling along +x
    ax = np.array([math.cos(elev), 0.0, -math.sin(elev)])            # axis of the array, towards the focus
    c = -dist * ax
    e1 = np.array([0.0, 1.0, 0.0]); e2 = np.cross(ax, e1)
    g = (np.arange(N_SIDE) - (N_SIDE - 1) / 2) * PITCH_S
    U, V = np.meshgrid(g, g)
    ep = c + U.reshape(-1, 1) * e1 + V.reshape(-1, 1) * e2
    return ep, np.tile(ax, (len(ep), 1))

def pane(pts, ep, ea):                                 # pressure on the rigid pane per element at rated drive, direct plus reflected
    d = pts[:, None, :] - ep[None, :, :]
    r = np.linalg.norm(d, axis=-1)
    cos_t = np.einsum("pek,ek->pe", d, ea) / r
    return (1 + REFL) * P1_ELEM * piston(cos_t) * np.exp(1j * K * r - ALPHA * r) / r

print(f"Starter set: {N_SIDE}x{N_SIDE} elements at {PITCH_S*1e3:.1f} mm ({N_SIDE*PITCH_S*100:.0f} cm square), phase-only focus on a flat rigid pane, linear, rated drive")
xs = np.linspace(-0.06, 0.06, 481)
for dist in (0.2, 0.3, 0.4):
    for el in (20, 30, 45, 90):
        ep, ea = array(dist, math.radians(el))
        if ep[:, 2].min() <= 0.005: continue          # array would touch the pane
        g0 = pane(np.zeros((1, 3)), ep, ea)[0]; w = np.conj(g0) / np.abs(g0)
        f = db(g0 @ w)
        lx = db(pane(np.column_stack([xs, 0 * xs, 0 * xs]), ep, ea) @ w)
        ly = db(pane(np.column_stack([0 * xs, xs, 0 * xs]), ep, ea) @ w)
        wid = lambda L: (xs[L >= f - 3].max() - xs[L >= f - 3].min()) * 1e3
        print(f"  {dist*100:.0f} cm, {el:2d} deg above the pane: focus {f:.1f} dB; -3 dB spot {wid(lx):.0f} mm along the beam by {wid(ly):.0f} mm across")
