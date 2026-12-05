# Field model of focused 40 kHz ultrasound over a curved windscreen (A95): writes fig/model_*.pdf and prints the numbers used in the text.
import math
import os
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
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.environ.get("MODEL_OUT", "../fig/"))   # figure path prefix, relative to this script; a variant run writes elsewhere
META = {"CreationDate": None, "ModDate": None}

# Constants
F, C_A = float(os.environ.get("MODEL_F", 40e3)), 343.0      # frequency, Hz; speed of sound, m/s
LAM = C_A / F
K = 2 * math.pi / LAM
ALPHA_DB = float(os.environ.get("MODEL_ALPHA", 1.3))       # air absorption, dB/m: 1.3 at 40 kHz, 2.6 at 80 kHz (ISO 9613-1, 20 C, 50 %)
ALPHA = ALPHA_DB / (20 / math.log(10))  # Np/m
P_REF = 20e-6
P1_ELEM = float(os.environ.get("MODEL_P1", 6.0))          # Pa at 1 m on axis per element at rated drive (about 120 dB at 30 cm, verify)
A_PISTON = float(os.environ.get("MODEL_PISTON", 4.5e-3))   # element radius, m
PITCH = float(os.environ.get("MODEL_PITCH", 10e-3))          # element pitch, m
A_MOUTH = float(os.environ.get("MODEL_HORN", A_PISTON))      # radiating radius: the piston, or the mouth of a horn on it (B81), m
R_GLASS = 5.0                           # radius of curvature of the outer glass surface, m (verify)
W, H = (float(x) for x in os.environ.get("MODEL_GLASS", "1.5x1.0").split("x"))  # glass width and slant height, m
BETA = math.radians(30)                 # inclination to the horizontal
H_SPK = 0.06                            # height of the lower element row above the glass edge, m
GAP = 0.02                              # distance of the speakers outside the glass edge, m
SPK_STEP = float(os.environ.get("MODEL_STEP", 0.15))       # speaker spacing along the edges, m
NX_E, NZ_E = (int(x) for x in os.environ.get("MODEL_PANEL", "10x5").split("x"))   # elements per speaker along the edge and in height
L_FOCUS_DB = 159.0                      # reference level at the focus for drive, nulls and exposure (sec:model)
GROUND = -1.1                           # ground height relative to the glass centre, m
REFL = float(os.environ.get("MODEL_REFL", 1.0))  # pressure reflection coefficient of the glass for points on it (B66); 0: free field
R_ZONE = 4.0                            # radius of the pedestrian zone around the glass centre, m

EX = np.array([1.0, 0.0, 0.0])                                  # across the car
EV = np.array([0.0, -math.cos(BETA), math.sin(BETA)])           # up the glass
EN = np.array([0.0, math.sin(BETA), math.cos(BETA)])            # outward normal at the centre
CTR = -R_GLASS * EN                                             # centre of the glass sphere

def db(p):
    return 20 * np.log10(np.maximum(np.abs(p), 1e-12) / P_REF)

def surf(u, v):                         # point on the outer glass surface for local coordinates u, v
    u, v = np.asarray(u, float), np.asarray(v, float)
    n = np.sqrt(np.maximum(R_GLASS ** 2 - u ** 2 - v ** 2, 0)) - R_GLASS
    return u[..., None] * EX + v[..., None] * EV + n[..., None] * EN

def normal(p):
    d = p - CTR
    return d / np.linalg.norm(d, axis=-1, keepdims=True)

def j1(x):                              # Bessel J1: polynomial approximations of Abramowitz and Stegun 9.4.4 (|x| <= 3) and 9.4.6 (x >= 3), error below 1e-7
    x = np.asarray(x, float); ax = np.abs(x)
    y = (np.minimum(ax, 3.0) / 3.0) ** 2
    small = x * (0.5 + y * (-0.56249985 + y * (0.21093573 + y * (-0.03954289 + y * (0.00443319 + y * (-0.00031761 + y * 0.00001109))))))
    t = 3.0 / np.maximum(ax, 3.0)
    f1 = 0.79788456 + t * (0.00000156 + t * (0.01659667 + t * (0.00017105 + t * (-0.00249511 + t * (0.00113653 - t * 0.00020033)))))
    th = ax - 2.35619449 + t * (0.12499612 + t * (0.00005650 + t * (-0.00637879 + t * (0.00074348 + t * (0.00079824 - t * 0.00029166)))))
    large = np.sign(x) * f1 * np.cos(th) / np.sqrt(np.maximum(ax, 3.0))
    return np.where(ax <= 3.0, small, large)

def piston(cos_t):
    s = np.sqrt(np.clip(1 - cos_t ** 2, 0, 1))
    x = K * A_MOUTH * s
    d = np.where(x < 1e-6, 1.0, 2 * j1(x) / np.where(x < 1e-6, 1, x))
    return np.where(cos_t > 0, d, 0.0)

def dir_factor(a):                      # directivity factor of a baffled piston of radius a: 4 pi / integral of D^2 over the half space
    th = np.linspace(0, math.pi / 2, 2001)
    x = K * a * np.sin(th)
    d = np.where(x < 1e-6, 1.0, 2 * j1(x) / np.where(x < 1e-6, 1, x))
    return 4 * math.pi / (2 * math.pi * np.trapezoid(d ** 2 * np.sin(th), th))

HORN_GAIN = math.sqrt(dir_factor(A_MOUTH) / dir_factor(A_PISTON))   # same radiated power in a narrower beam: on-axis pressure gain

# Speakers along the four edges; each a panel of NX_E x NZ_E elements aimed along the glass at the centre
edges = {
    "bottom": [(u, -H / 2 - GAP) for u in np.arange(-W / 2 + SPK_STEP / 2, W / 2, SPK_STEP)],
    "top":    [(u, H / 2 + GAP) for u in np.arange(-W / 2 + SPK_STEP / 2, W / 2, SPK_STEP)],
    "left":   [(-W / 2 - GAP, v) for v in np.arange(-H / 2 + SPK_STEP / 2, H / 2, SPK_STEP)],
    "right":  [(W / 2 + GAP, v) for v in np.arange(-H / 2 + SPK_STEP / 2, H / 2, SPK_STEP)],
}
elem_pos, elem_axis, elem_spk, elem_edge, spk_pos, spk_edge = [], [], [], [], [], []
for name, pts in edges.items():
    for (u, v) in pts:
        base = surf(u, v); nrm = normal(base)
        tgt = surf(0.0, 0.0)
        ax = tgt - base; ax -= nrm * ax.dot(nrm); ax /= np.linalg.norm(ax)
        along = np.cross(nrm, ax); along /= np.linalg.norm(along)
        sid = len(spk_pos)
        spk_pos.append(base + nrm * (H_SPK + PITCH * (NZ_E - 1) / 2)); spk_edge.append(name)
        for i in range(NX_E):
            for j in range(NZ_E):
                p = base + nrm * (H_SPK + j * PITCH) + along * (i - (NX_E - 1) / 2) * PITCH
                a = tgt - p; a /= np.linalg.norm(a)          # each panel tilted at the glass centre
                elem_pos.append(p); elem_axis.append(a); elem_spk.append(sid); elem_edge.append(name)
EP, EA = np.array(elem_pos), np.array(elem_axis)
ESPK, EEDGE = np.array(elem_spk), np.array(elem_edge)
SP, SEDGE = np.array(spk_pos), np.array(spk_edge)

def green_py(pts, sel=None, onglass=True):
    """Pressure per unit drive (Pa per element at P1_ELEM) from the selected elements at the points: shape (npts, nel)."""
    ep = EP if sel is None else EP[sel]; ea = EA if sel is None else EA[sel]
    d = pts[:, None, :] - ep[None, :, :]
    r = np.linalg.norm(d, axis=-1)
    cos_t = np.einsum("pek,ek->pe", d, ea) / r
    g = P1_ELEM * HORN_GAIN * piston(cos_t) * np.exp(1j * K * r - ALPHA * r) / r
    if onglass:                          # the line of sight must stay above the tangent plane at the point
        nrm = normal(pts)
        vis = np.einsum("pek,pk->pe", -d, nrm) > 0
        g = (1 + REFL) * g * vis         # direct plus reflected wave at a point on the rigid glass
    return g

def field_py(pts, w, sel, onglass=True, chunk=4000):
    out = np.empty(len(pts), complex)
    for i in range(0, len(pts), chunk):
        out[i:i + chunk] = green_py(pts[i:i + chunk], sel, onglass) @ w
    return out

# C++ core (fieldcore.cpp, B125): built on first use into _build/libfieldcore.so; FIELD_PY=1 or a failed build selects the Python versions above
import ctypes, subprocess
_HERE = os.path.dirname(os.path.abspath(__file__))
_LIB = None
if os.environ.get("FIELD_PY") != "1":
    _src, _so = os.path.join(_HERE, "fieldcore.cpp"), os.path.join(_HERE, "_build", "libfieldcore.so")
    try:
        os.makedirs(os.path.dirname(_so), exist_ok=True)
        if not os.path.exists(_so) or os.path.getmtime(_so) < os.path.getmtime(_src):
            for _cmd in (["g++", "-O3", "-march=native", "-fopenmp"], ["clang++", "-O3", "-Xpreprocessor", "-fopenmp", "-lomp"], ["c++", "-O3"]):   # OpenMP, macOS clang with libomp, single thread
                try:
                    if subprocess.run(_cmd + ["-shared", "-fPIC", "-o", _so, _src], capture_output=True).returncode == 0: break
                except FileNotFoundError:
                    continue
            else: raise OSError("fieldcore.cpp: no compiler succeeded")
        _LIB = ctypes.CDLL(_so)
        _P = ctypes.POINTER(ctypes.c_double); _D = ctypes.c_double; _I = ctypes.c_int
        _LIB.green_c.argtypes = [_I, _P, _I, _P, _P, _P, _D, _D, _D, _D, _D, _P]
        _LIB.field_c.argtypes = [_I, _P, _I, _P, _P, _P, _D, _D, _D, _D, _D, _P, _P]
    except (OSError, subprocess.CalledProcessError):
        _LIB = None
print("Field core: " + ("C++ (libfieldcore.so)" if _LIB is not None else "Python"))

def _c_args(pts, sel, onglass):
    ep = np.ascontiguousarray(EP if sel is None else EP[sel], float); ea = np.ascontiguousarray(EA if sel is None else EA[sel], float)
    pts = np.ascontiguousarray(pts, float).reshape(-1, 3)
    nrm = np.ascontiguousarray(normal(pts), float) if onglass else None
    ptr = lambda a: None if a is None else a.ctypes.data_as(_P)
    keep = (ep, ea, pts, nrm)
    return keep, [len(pts), ptr(pts), len(ep), ptr(ep), ptr(ea), ptr(nrm), K, ALPHA, P1_ELEM * HORN_GAIN, K * A_MOUTH, REFL]

def green(pts, sel=None, onglass=True):
    """Pressure per unit drive (Pa per element at P1_ELEM) from the selected elements at the points: shape (npts, nel)."""
    if _LIB is None: return green_py(pts, sel, onglass)
    keep, args = _c_args(pts, sel, onglass)
    out = np.empty((args[0], args[2]), complex)
    _LIB.green_c(*args, out.ctypes.data_as(_P))
    return out

def field(pts, w, sel, onglass=True, chunk=4000):
    if _LIB is None: return field_py(pts, w, sel, onglass, chunk)
    keep, args = _c_args(pts, sel, onglass)
    w = np.ascontiguousarray(w, complex); out = np.empty(args[0], complex)
    _LIB.field_c(*args, w.ctypes.data_as(_P), out.ctypes.data_as(_P))
    return out

# Coverage: number of speakers that see each point of the glass
gu = np.linspace(-W / 2, W / 2, 151); gv = np.linspace(-H / 2, H / 2, 101)
UU, VV = np.meshgrid(gu, gv)
PG = surf(UU, VV).reshape(-1, 3)
d = PG[:, None, :] - SP[None, :, :]
vis_spk = np.einsum("pek,pk->pe", -d, normal(PG)) > 0
cover = vis_spk.sum(1).reshape(UU.shape)

# Focus: a drop up and to the right of the centre, pushed up and to the right
FU, FV = 0.30, 0.15
PF = surf(FU, FV)[None, :]
push = 0.5 * EX + 0.866 * EV; push -= normal(PF)[0] * push.dot(normal(PF)[0]); push /= np.linalg.norm(push)
dirs = PF[0] - EP; dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
gf_all = green(PF, None)[0]
SEL = (dirs @ push > 0.5) & (np.abs(gf_all) > 0)        # elements whose beams push the right way and see the drop
gf = gf_all[SEL]
n_spk = len(set(ESPK[SEL]))

p_target = P_REF * 10 ** (L_FOCUS_DB / 20)
w_phase = np.conj(gf) / np.abs(gf)                      # phase-only, all elements at full drive
p_full = np.abs(gf @ w_phase)
drive_phase = p_target / p_full                         # drive relative to the element's rated drive
w_phase = w_phase * drive_phase

# Field on the glass
gu2 = np.linspace(-W / 2, W / 2, 501); gv2 = np.linspace(-H / 2, H / 2, 335)
U2, V2 = np.meshgrid(gu2, gv2)
L_glass = db(field(surf(U2, V2).reshape(-1, 3), w_phase, SEL)).reshape(U2.shape)
ZH = 0.04                               # half-size of the window around the focus, m
zu = FU + np.linspace(-ZH, ZH, 161); zv = FV + np.linspace(-ZH, ZH, 161)
ZU, ZV = np.meshgrid(zu, zv)
L_zoom = db(field(surf(ZU, ZV).reshape(-1, 3), w_phase, SEL)).reshape(ZU.shape)
def width(line, step, drop):            # width of the main lobe through the maximum, down to drop dB below it
    i0 = int(np.argmax(line)); thr = line[i0] - drop
    a = i0
    while a > 0 and line[a - 1] >= thr: a -= 1
    b = i0
    while b < len(line) - 1 and line[b + 1] >= thr: b += 1
    return (b - a + 1) * step
iz = np.unravel_index(np.argmax(L_zoom), L_zoom.shape)
spot_u = width(L_zoom[iz[0], :], zu[1] - zu[0], 6); spot_v = width(L_zoom[:, iz[1]], zv[1] - zv[0], 6)
spot3_u = width(L_zoom[iz[0], :], zu[1] - zu[0], 3); spot3_v = width(L_zoom[:, iz[1]], zv[1] - zv[0], 3)
clip_v = spot_v >= 2 * ZH - 1e-9

# Non-linear check (B14): each speaker's beam distorts on its own along its ray to the focus (crossing beams hardly interact);
# shock parameter sigma = beta k / (rho c^2) * integral of the peak pressure along the ray; fundamental left: Fubini (sigma <= 1), Fay 2/(1+sigma) (sigma >= 3), log-interpolated between
BETA_NL, RHO_A = 1.2, 1.2
N_RAY = 400
def fund(sig):
    if sig <= 1: return float(2 * j1(np.array(sig)) / sig) if sig > 1e-6 else 1.0
    if sig >= 3: return 2 / (1 + sig)
    a, b = math.log(fund(1.0)), math.log(fund(3.0))
    return math.exp(a + (b - a) * (sig - 1) / 2)
def jn(n, z):                           # Bessel J_n by its power series, z of order 1
    s, term, m = 0.0, (z / 2) ** n / math.factorial(n), 0
    while abs(term) > 1e-16: s += term; m += 1; term *= -(z * z / 4) / (m * (m + n))
    return s
def harm(n, sig):                       # harmonic n of the distorted wave over the undistorted amplitude: Fubini 2 J_n(n sigma)/(n sigma), sawtooth 2/(n (1 + sigma)), log-interpolated as fund
    if sig <= 1: return 2 * jn(n, n * sig) / (n * sig) if sig > 1e-6 else float(n == 1)
    if sig >= 3: return 2 / (n * (1 + sig))
    a, b = math.log(harm(n, 1.0)), math.log(harm(n, 3.0))
    return math.exp(a + (b - a) * (sig - 1) / 2)
SPK_USED = sorted(set(ESPK[SEL]))
def nl_check(w, harmonics=False):       # shock parameter per speaker, focus level linear and with the loss; with harmonics: also harmonics 2 to 4 at the focus over the fundamental, all beams in phase
    sigs, contrib, contrib_nl = [], 0j, 0j
    hs = np.zeros(3)
    for sp in SPK_USED:
        m = ESPK[SEL] == sp
        msel = SEL.copy(); msel[SEL] = m
        ray = SP[sp] + np.linspace(0, 1, N_RAY)[1:, None] * (PF[0] - SP[sp])
        ds = np.linalg.norm(PF[0] - SP[sp]) / (N_RAY - 1)
        pk = np.sqrt(2) * np.abs(field(ray, w[m], msel, onglass=False))
        sig = BETA_NL * K / (RHO_A * C_A ** 2) * pk.sum() * ds
        c = gf[m] @ w[m]
        sigs.append(sig); contrib += c; contrib_nl += fund(sig) * c
        hs += [harm(n, sig) * abs(c) for n in (2, 3, 4)]
    if harmonics: return np.array(sigs), db(contrib), db(contrib_nl), hs / abs(contrib_nl)
    return np.array(sigs), db(contrib), db(contrib_nl)
nl = {}
for name, w in (("rated", w_phase / drive_phase), ("needed", w_phase)):
    nl[name] = nl_check(w)
lo, hi = -20.0, 20.0                                    # drive (dB re rated) at which the focus reaches L_FOCUS_DB with the non-linear loss
for _ in range(25):
    mid = (lo + hi) / 2
    if nl_check(w_phase / drive_phase * 10 ** (mid / 20))[2] < L_FOCUS_DB: lo = mid
    else: hi = mid
drive_nl = (lo + hi) / 2
nl["needed with loss"] = nl_check(w_phase / drive_phase * 10 ** (drive_nl / 20))
Z_OFF = drive_nl - 20 * math.log10(drive_phase)          # zone and patch levels are given at the drive for L_FOCUS_DB with the non-linear loss
xs = {L: (RHO_A * C_A ** 2) / (BETA_NL * K * math.sqrt(2) * P_REF * 10 ** (L / 20)) for L in (140, 150, 154, 160)}

# Pedestrian zone: cylinder of radius R_ZONE, 0.5-2.0 m above the ground, all around the glass centre
def zone(nphi, nz, r=R_ZONE, z0=0.5, z1=2.0):
    phi = np.linspace(-math.pi, math.pi, nphi, endpoint=False)
    z = np.linspace(GROUND + z0, GROUND + z1, nz)
    PH, ZZ = np.meshgrid(phi, z)
    pts = np.stack([r * np.sin(PH), r * np.cos(PH), ZZ], -1).reshape(-1, 3)
    return PH, ZZ, pts

# Nulls on a head-sized patch at the loudest point of the zone: least drive power with the focus fixed and zero at the null points
L_z0 = db(field(pz_f := zone(2520, 150)[2], w_phase, SEL, onglass=False)).reshape(150, 2520) + Z_OFF
PHf, ZZf, _ = zone(2520, 150)
m0 = 10 * np.log10(np.mean((P_REF * 10 ** (L_z0 / 20)) ** 2) / P_REF ** 2); x0 = L_z0.max()
ih = np.unravel_index(np.argmax(L_z0), L_z0.shape)
hc = np.array([R_ZONE * math.sin(PHf[ih]), R_ZONE * math.cos(PHf[ih]), ZZf[ih]])
et = np.array([math.cos(PHf[ih]), -math.sin(PHf[ih]), 0.0]); ez = np.array([0.0, 0.0, 1.0])
def patch(n, size):
    a = np.linspace(-size / 2, size / 2, n)
    A_, B_ = np.meshgrid(a, a)
    return A_, B_, hc + A_[..., None] * et + B_[..., None] * ez
PA, PB, PP = patch(61, 0.30)
def patch_stats(w):
    p = field(PP.reshape(-1, 3), w, SEL, onglass=False)
    inner = (np.abs(PA) <= 0.10) & (np.abs(PB) <= 0.10)
    L = db(p).reshape(PA.shape) + Z_OFF
    return L, 10 * np.log10(np.mean(np.abs(p.reshape(PA.shape)[inner]) ** 2) / P_REF ** 2) + Z_OFF
Lp0, mp0 = patch_stats(w_phase)
REG_NULL = 1e-5                                          # regularisation of the null solve, relative to the mean row power
trade = []
for n in (3, 5, 7, 11):                                  # n x n null points on a 20 x 20 cm patch
    _, _, NP = patch(n, 0.20)
    Gn = green(NP.reshape(-1, 3), SEL, onglass=False)
    # minimum |w|^2 subject to gf.w = p_target and Gn.w = 0
    G = np.vstack([gf[None, :], Gn])
    b = np.zeros(G.shape[0], complex); b[0] = p_target
    GG = G @ G.conj().T
    w = G.conj().T @ np.linalg.solve(GG + REG_NULL * np.trace(GG).real / len(GG) * np.eye(len(GG)), b)
    L, mp = patch_stats(w)
    trade.append((n, mp0 - mp, 20 * np.log10(np.abs(w).max() / np.abs(w_phase).max()),
                  10 * np.log10(np.sum(np.abs(w) ** 2) / np.sum(np.abs(w_phase) ** 2)), L, w))
best = [t for t in trade if t[0] == 11][0]
mz_best = 10 * np.log10(np.mean(np.abs(field(pz_f, best[5], SEL, onglass=False)) ** 2) / P_REF ** 2) + Z_OFF
near = []
for r_ in (1.0, 2.0, 4.0):                               # nearer cylinders and up to 2.5 m height; at 1 m the cylinder passes through bonnet and cabin, so its values are upper limits
    Lr = db(field(zone(720, 41, r_, 0.5, 2.5)[2], w_phase, SEL, onglass=False)) + Z_OFF
    near.append((r_, 10 * np.log10(np.mean(10 ** (Lr / 10))), Lr.max()))
rng = np.random.default_rng(1)
err = []
for ph_deg, amp_db in ((1, 0.1), (5, 0.5), (10, 1.0)):   # rms phase and amplitude errors of the elements
    red = []
    for _ in range(3):
        e = np.exp(1j * np.radians(ph_deg) * rng.standard_normal(SEL.sum())) * 10 ** (amp_db / 20 * rng.standard_normal(SEL.sum()))
        Le, me = patch_stats(best[5] * e)
        red.append(mp0 - me)
    err.append((ph_deg, amp_db, float(np.mean(red))))
    if ph_deg == 5: L_err5 = Le

print(f"Wavelength {LAM*1e3:.1f} mm; {len(SP)} speakers, {len(EP)} elements; glass radius {R_GLASS} m, speaker height {H_SPK*100:.0f}-{(H_SPK+PITCH*(NZ_E-1))*100:.0f} cm, panels {NX_E} x {NZ_E}, pitch {PITCH*1e3:.0f} mm, radiating radius {A_MOUTH*1e3:.1f} mm (on-axis gain {20*math.log10(HORN_GAIN):+.1f} dB)")
print(f"Reach of one speaker d = sqrt(2 R h) = {math.sqrt(2*R_GLASS*H_SPK):.2f} m; coverage min/median/max {cover.min()}/{int(np.median(cover))}/{cover.max()} speakers; area seen by >=3: {100*(cover>=3).mean():.0f} %")
print(f"Focus at u={FU}, v={FV}: {SEL.sum()} elements in {n_spk} speakers used")
_d = PF[0] - EP[SEL]; _d /= np.linalg.norm(_d, axis=1, keepdims=True)
_net = (np.abs(gf) * np.abs(w_phase)) @ _d; _net -= normal(PF)[0] * _net.dot(normal(PF)[0])
print(f"Net push direction at the focus (amplitude-weighted beam directions): {math.degrees(math.atan2(abs(_net.dot(EX)), _net.dot(EV))):.0f} deg from straight up the glass")
print(f"Phase-only drive for {L_FOCUS_DB:.0f} dB: {20*math.log10(drive_phase):+.1f} dB re rated element drive; full-drive focus {db(p_full):.1f} dB")
print(f"Spot (main lobe, across x up the glass): -3 dB {spot3_u*1e3:.1f} x {spot3_v*1e3:.1f} mm, -6 dB {spot_u*1e3:.1f} x {spot_v*1e3:.1f} mm" + (" (clipped by the window)" if clip_v else "") + f"; glass map: median {np.median(L_glass):.0f} dB, 99th percentile {np.percentile(L_glass,99):.0f} dB, focus {L_glass.max():.0f} dB")
for name, (sg, l_lin, l_nl) in nl.items():
    print(f"Non-linear check at {name} drive: shock parameter per beam at the focus min/median/max {sg.min():.2f}/{np.median(sg):.2f}/{sg.max():.2f} (shock forms at 1); focus {l_lin:.1f} dB linear, {l_nl:.1f} dB with the loss of the fundamental ({l_nl-l_lin:+.1f} dB)")
hm = nl_check(w_phase / drive_phase, harmonics=True)[3]
md = (np.abs(gf)[:, None] * dirs[SEL]).sum(0) / np.abs(gf).sum()     # mean direction of travel of the beams at the focus, weighted by their pressure there
print(f"Beams at the focus: net momentum flux {np.linalg.norm(md):.3f} of that of one plane wave of the same pressure ({10*math.log10(np.linalg.norm(md)):+.1f} dB in the push), {md @ push:.3f} along the asked push ({10*math.log10(md @ push):+.1f} dB)")
print("Harmonics at the focus at rated drive, pressure over the fundamental after its loss, all beams in phase: " + ", ".join(f"n = {n}: {h:.3f} ({20*math.log10(h):+.1f} dB)" for n, h in zip((2, 3, 4), hm)))
print(f"Drive for {L_FOCUS_DB:.0f} dB at the focus with the non-linear loss: {drive_nl:+.1f} dB re rated (reflection coefficient {REFL})")
print(f"  plane-wave shock distance at {F/1e3:.0f} kHz: " + ", ".join(f"{L} dB {x:.2f} m" for L, x in xs.items()))
print(f"Zone and patch levels below at the drive for {L_FOCUS_DB:.0f} dB with the non-linear loss ({Z_OFF:+.1f} dB over the linear phase-only drive)")
for r_, mn, mx in near:
    print(f"  cylinder at {r_:.0f} m, 0.5-2.5 m high: mean {mn:.0f} dB, max {mx:.0f} dB; at rated drive {mn - drive_nl:.0f} / {mx - drive_nl:.0f} dB")
print(f"Pedestrian zone at {R_ZONE} m, phase-only: mean {m0:.0f} dB, max {x0:.0f} dB at {math.degrees(PHf[ih]):.0f} deg, {ZZf[ih]-GROUND:.2f} m high")
print(f"Head patch 20 x 20 cm at that point, phase-only: mean {mp0:.0f} dB")
for n, dm, dpk, dpw, _, _ in trade:
    print(f"  {n}x{n} nulls: patch mean -{dm:.1f} dB, peak element drive {dpk:+.1f} dB, total drive power {dpw:+.1f} dB")
print(f"  zone mean with 11x11 nulls: {mz_best-m0:+.1f} dB")
for ph, am, r in err:
    print(f"  11x11 nulls with {ph} deg / {am} dB rms element errors: patch mean -{r:.1f} dB")

# Figures
CM = "viridis"
EDGE_COL = {"bottom": S1, "top": S4, "left": S2, "right": S3}

fig = plt.figure(figsize=(6.6, 4.6))
ax = fig.add_subplot(projection="3d", computed_zorder=False)
Pg = surf(U2[::6, ::6], V2[::6, ::6])
cols = plt.get_cmap(CM)((np.clip(L_glass[::6, ::6], 110, 160) - 110) / 50)
ax.plot_surface(Pg[..., 0], Pg[..., 1], Pg[..., 2], facecolors=cols, rstride=1, cstride=1, linewidth=0, antialiased=False, shade=False, zorder=1)
used = set(ESPK[SEL])
for s, (p, e) in enumerate(zip(SP, SEDGE)):
    ax.scatter(*p, s=14, color=EDGE_COL[e], edgecolor=S6 if s in used else "none", linewidth=0.8, depthshade=False, zorder=3)
for s in used:
    a = SP[s]; b = PF[0]; dvec = (b - a) / np.linalg.norm(b - a)
    ax.plot(*np.stack([a, b + 0.8 * dvec]).T, color=S5, lw=0.8, zorder=4)
ax.scatter(*PF[0], s=40, color=S2, marker="x", depthshade=False, zorder=5)
ax.set_xlabel("across (m)"); ax.set_ylabel("forward (m)"); ax.set_zlabel("up (m)")
ax.set_xlim(-0.9, 0.9); ax.set_ylim(-0.9, 0.9); ax.set_zlim(-0.6, 0.9)
ax.set_box_aspect((1.8, 1.8, 1.5)); ax.view_init(elev=38, azim=55)
sm = plt.cm.ScalarMappable(cmap=CM, norm=plt.Normalize(110, 160)); sm.set_array([])
fig.colorbar(sm, ax=ax, shrink=0.6, pad=0.08, label="sound level on the glass (dB)")
fig.tight_layout(); fig.savefig(OUT + "model_3d.pdf", metadata=META); plt.close(fig)

fig, axs = plt.subplots(1, 3, figsize=(7.4, 2.7), gridspec_kw={"width_ratios": [1.5, 1.5, 1.05]})
ext = [-W / 2, W / 2, -H / 2, H / 2]
im = axs[0].imshow(cover, origin="lower", extent=ext, cmap=CM, vmin=0, vmax=cover.max())
cs = axs[0].contour(UU, VV, cover, levels=[2.5], colors=S2, linewidths=1.2)
fig.colorbar(im, ax=axs[0], fraction=0.046, pad=0.03, label="speakers in view")
axs[0].set_title("(a) coverage", fontsize=9)
im = axs[1].imshow(L_glass, origin="lower", extent=ext, cmap=CM, vmin=110, vmax=160)
axs[1].plot(FU, FV, "x", color=S2, ms=5)
fig.colorbar(im, ax=axs[1], fraction=0.046, pad=0.03, label="level (dB)")
axs[1].set_title("(b) level; focus: cross", fontsize=9)
im = axs[2].imshow(L_zoom, origin="lower", extent=[-ZH * 1e3, ZH * 1e3, -ZH * 1e3, ZH * 1e3], cmap=CM, vmin=130, vmax=160)
axs[2].set_title("(c) around the focus", fontsize=9)
fig.colorbar(im, ax=axs[2], fraction=0.046, pad=0.03)
axs[2].set_xlabel("mm"); axs[2].set_ylabel("mm")
for a in axs[:2]:
    a.set_xlabel("across (m)"); a.set_ylabel("up the glass (m)")
fig.tight_layout(); fig.savefig(OUT + "model_maps.pdf", metadata=META); plt.close(fig)

fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.5), gridspec_kw={"width_ratios": [2.2, 1, 1]})
Lc = L_z0.reshape(50, 3, 360, 7).max(axis=(1, 3))
im = axs[0].imshow(Lc, origin="lower", aspect="auto", cmap=CM, vmin=60, vmax=130, extent=[-180, 180, 0.5, 2.0])
axs[0].plot(math.degrees(PHf[ih]), ZZf[ih] - GROUND, "s", mfc="none", color=S2, ms=6)
axs[0].set_xlabel("direction (degrees, 0 = ahead, 90 = right)"); axs[0].set_ylabel("height (m)")
axs[0].set_title(f"(a) {R_ZONE:.0f} m around the glass", fontsize=9)
fig.colorbar(im, ax=axs[0], fraction=0.04, pad=0.02, label="max. level (dB)")
for a, L, t in ((axs[1], Lp0, "(b) square, no nulls"), (axs[2], L_err5, "(c) 11 x 11 nulls, 5°")):
    im = a.imshow(L, origin="lower", cmap=CM, vmin=60, vmax=130, extent=[-15, 15, -15, 15])
    a.plot([-10, 10, 10, -10, -10], [-10, -10, 10, 10, -10], color=S2, lw=0.8)
    a.set_title(t, fontsize=9); a.set_xlabel("cm"); a.grid(False)
axs[1].set_ylabel("cm")
for a in axs: a.grid(False)
fig.tight_layout(); fig.savefig(OUT + "model_quiet.pdf", metadata=META); plt.close(fig)

# Control chain (B08): camera image of the wet glass -> wet map -> sparse targets -> one matrix product -> element drive
rng = np.random.default_rng(7)
n_cl = 6
cl_c = np.column_stack([rng.uniform(-0.6, 0.6, n_cl), rng.uniform(-0.4, 0.4, n_cl)])
drops = [np.column_stack([rng.normal(cu, 0.04, 80), rng.normal(cv, 0.03, 80)]) for cu, cv in cl_c]
drops.append(np.column_stack([rng.uniform(-W / 2, W / 2, 600), rng.uniform(-H / 2, H / 2, 600)]))
drops = np.vstack(drops)
dd = np.clip(rng.lognormal(math.log(0.8e-3), 0.5, len(drops)), 0.2e-3, 3e-3)      # drop diameters, m
CELL = 0.01
wet = np.zeros((int(H / CELL), int(W / CELL)))
iu = np.clip(((drops[:, 0] + W / 2) / CELL).astype(int), 0, wet.shape[1] - 1)
iv = np.clip(((drops[:, 1] + H / 2) / CELL).astype(int), 0, wet.shape[0] - 1)
np.add.at(wet, (iv, iu), dd ** 2 * math.pi / 4 / CELL ** 2)                        # wetted fraction per 1 cm cell
PAD = 12                                                                          # zero padding in cells, so that the blur does not wrap round the glass edges
wp = np.pad(wet, PAD)
ky = np.fft.fftfreq(wp.shape[0]); kx = np.fft.fftfreq(wp.shape[1])
blur = np.real(np.fft.ifft2(np.fft.fft2(wp) * np.exp(-2 * (math.pi * 3) ** 2 * (ky[:, None] ** 2 + kx[None, :] ** 2))))[PAD:-PAD, PAD:-PAD]  # 3 cm Gaussian
N_FOC = 4
foci, m = [], blur.copy()
for _ in range(N_FOC):                                                            # largest concentrations, at least 15 cm apart
    i = np.unravel_index(np.argmax(m), m.shape)
    fu, fv = (i[1] + 0.5) * CELL - W / 2, (i[0] + 0.5) * CELL - H / 2
    foci.append((fu, fv))
    yy, xx = np.ogrid[:m.shape[0], :m.shape[1]]
    m[(yy - i[0]) ** 2 + (xx - i[1]) ** 2 < 15 ** 2] = -1
def drive(up):                                                                    # push up (at speed) or down (standstill) and away from the centre line
    w_all = np.zeros(len(EP), complex); sel_all = np.zeros(len(EP), bool); pushes = []; nets = []
    for fu, fv in foci:
        pf = surf(fu, fv)[None, :]; nf = normal(pf)[0]
        pv = math.copysign(0.5, fu) * EX + (0.866 if up else -0.866) * EV; pv -= nf * pv.dot(nf); pv /= np.linalg.norm(pv); pushes.append(pv)
        dr = pf[0] - EP; dr /= np.linalg.norm(dr, axis=1, keepdims=True)
        g = green(pf, None)[0]
        s_ = (dr @ pv > 0.5) & (np.abs(g) > 0)
        w_all[s_] += np.conj(g[s_]) / np.abs(g[s_]) / np.abs(g[s_]).sum()        # one row of the physics matrix, conjugated
        sel_all |= s_
        net = np.abs(g[s_]) @ dr[s_]; net -= nf * net.dot(nf)                       # amplitude-weighted beam direction at the focus
        nets.append(math.degrees(math.acos(np.clip(net.dot(pv) / np.linalg.norm(net), -1, 1))))
    w_c = np.exp(1j * np.angle(w_all[sel_all]))                                   # phase-only: every element at rated drive
    L_foc = [float(db(field(surf(fu, fv)[None, :], w_c, sel_all))[0]) for fu, fv in foci]
    L_map = db(field(surf(U2, V2).reshape(-1, 3), w_c, sel_all)).reshape(U2.shape)
    return sel_all, pushes, L_foc, L_map, nets
modes = {"down": drive(False), "up": drive(True)}
for name, (sel_all, pushes, L_foc, _, nets) in modes.items():
    print(f"Control chain, push {name} and out: {len(drops)} drops, {N_FOC} targets, {sel_all.sum()} elements driven; levels at the targets at rated drive: " + ", ".join(f"{x:.0f}" for x in L_foc) + " dB; net push off the chosen direction: " + ", ".join(f"{x:.0f}" for x in nets) + " deg")
macs = modes["up"][0].sum() * N_FOC
print(f"  one frame: {macs} complex multiply-adds; at 1000 frames/s {macs*1000/1e6:.1f} million per second")
print(f"  phase steps of 1/64 period: step {360/64:.1f} deg, rms error {360/64/math.sqrt(12):.1f} deg")

fig, axs = plt.subplots(1, 3, figsize=(7.4, 3.0))
ext = [-W / 2, W / 2, -H / 2, H / 2]
im = axs[0].imshow(blur * 100, origin="lower", extent=ext, cmap=CM)
axs[0].scatter(drops[:, 0], drops[:, 1], s=(dd * 1e3) ** 2 * 0.4, color="white", linewidth=0, alpha=0.7)
fig.colorbar(im, ax=axs[0], orientation="horizontal", fraction=0.06, pad=0.22, label="wetted area (%)")
axs[0].set_title("(a) drops, wet map, targets", fontsize=9)
for a, name, t in ((axs[1], "down", "(b) standstill: down and out"), (axs[2], "up", "(c) at speed: up and out")):
    _, pushes, _, L_map, _ = modes[name]
    im = a.imshow(L_map, origin="lower", extent=ext, cmap=CM, vmin=110, vmax=160)
    a.set_title(t, fontsize=9)
    for (fu, fv), pv in zip(foci, pushes):
        a.annotate("", xy=(fu + 0.15 * pv.dot(EX), fv + 0.15 * pv.dot(EV)), xytext=(fu, fv),
                   arrowprops=dict(arrowstyle="->", color=S2, lw=1.2))
fig.colorbar(im, ax=list(axs[1:]), orientation="horizontal", fraction=0.06, pad=0.22, aspect=40, label="level (dB)")
for a in axs:
    for (fu, fv) in foci:
        a.plot(fu, fv, "x", color=S2, ms=5, mew=1.3)
    a.set_xlabel("across (m)"); a.grid(False)
axs[0].set_ylabel("up the glass (m)")
fig.savefig(OUT + "model_control.pdf", bbox_inches="tight", metadata=META); plt.close(fig)
