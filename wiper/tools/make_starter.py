# Field-model prediction for the starter set (B118): one flat array of 16 by 16 elements, aimed at a focus on a flat rigid pane from a distance and an elevation angle.
# Prints focus level and spot size on the pane, linear acoustics at rated drive. Element model: make_model.py, up to its speakers.
# Writes ../data/starter_phases.csv: per element the delay in 1/64 period for a focus at STARTER_DIST (m, default 0.3) and STARTER_ELEV (deg, default 30).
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

dist = float(os.environ.get("STARTER_DIST", 0.3)); el = float(os.environ.get("STARTER_ELEV", 30))
ep, ea = array(dist, math.radians(el))
phi = -np.angle(pane(np.zeros((1, 3)), ep, ea)[0])    # drive phase per element, signal cos(wt - phi)
steps = np.round(np.mod(phi, 2 * math.pi) / (2 * math.pi) * 64).astype(int) % 64
c = -dist * ea[0]; e1 = np.array([0.0, 1.0, 0.0]); e2 = np.cross(ea[0], e1)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "starter_phases.csv")
with open(out, "w") as fh:
    fh.write(f"# Starter set, {N_SIDE}x{N_SIDE} elements at {PITCH_S*1e3:.1f} mm, focus on the pane at {dist*100:.0f} cm along the array axis, axis {el:.0f} deg above the pane; {F/1e3:.0f} kHz, c {C_A:.0f} m/s\n")
    fh.write("# x_mm: across the beam, parallel to the pane, positive to the right seen from behind the array looking at the focus; y_mm: in the plane of the array, positive away from the pane; row and col count from 0 at the lower left\n")
    fh.write("# delay_64: delay of the element's drive in 1/64 period (0-63), so that all waves arrive at the focus in phase\n")
    fh.write("row,col,x_mm,y_mm,delay_64\n")
    x = -(ep - c) @ e1; y = (ep - c) @ e2              # x to the right seen from behind the array; e2 points away from the pane
    col = np.round(x / PITCH_S + (N_SIDE - 1) / 2).astype(int); row = np.round(y / PITCH_S + (N_SIDE - 1) / 2).astype(int)
    for i in np.lexsort((col, row)):
        fh.write(f"{row[i]},{col[i]},{x[i] * 1e3:.2f},{y[i] * 1e3:.2f},{steps[i]}\n")
print(f"Wrote {os.path.basename(out)}: {dist*100:.0f} cm, {el:.0f} deg, delays {steps.min()}-{steps.max()} of 64")
