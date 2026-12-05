# Drop scattering (B101): a water cap on the rigid glass as a rigid hemisphere, solved as a rigid sphere under the incident and the mirrored waves (series solution).
# Incident waves: plane waves from every element at focus 1, with the field-synthesis drive. Prints the numbers used in the text. Geometry and drive: make_field.py, up to its sweep.
import math
import os
import numpy as np

SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_field.py")).read()
exec(SRC[:SRC.index("f0 = db(A_F @ w0)")])
N_MAX = 25

def sph_jy(n_max, x):                                  # spherical Bessel j_n (downward recurrence) and y_n (upward) for n = 0..n_max
    x = np.asarray(x, float); j = np.zeros((n_max + 2,) + x.shape); y = np.zeros_like(j)
    m = n_max + 30 + int(np.max(x)); a, b = np.zeros_like(x), np.full_like(x, 1e-30)
    for n in range(m, 0, -1):
        a, b = b, (2 * n + 1) / x * b - a
        if n - 1 <= n_max + 1: j[n - 1] = b
        if np.max(np.abs(b)) > 1e200: a, b, j = a * 1e-200, b * 1e-200, j * 1e-200
    j0, j1 = np.sin(x) / x, np.sin(x) / x ** 2 - np.cos(x) / x
    j *= (j0 * j[0] + j1 * j[1]) / (j[0] ** 2 + j[1] ** 2)   # normalised on j_0 and j_1 together
    y[0] = -np.cos(x) / x; y[1] = -np.cos(x) / x ** 2 - np.sin(x) / x
    for n in range(1, n_max + 1): y[n + 1] = (2 * n + 1) / x * y[n] - y[n - 1]
    return j, y

def deriv(f, x, n_max):                                # f_n'(x) = f_{n-1}(x) - (n+1)/x f_n(x), n = 0..n_max
    d = np.empty((n_max + 1,) + np.shape(x)); d[0] = -f[1]
    for n in range(1, n_max + 1): d[n] = f[n - 1] - (n + 1) / x * f[n]
    return d

def legendre(n_max, c):
    p = np.ones((n_max + 1,) + c.shape); p[1] = c
    for n in range(1, n_max): p[n + 1] = ((2 * n + 1) * c * p[n] - n * p[n - 1]) / (n + 1)
    return p

def scatter(a, amp, dirs, pts):                        # scattered pressure at pts (relative to the drop centre) for plane waves amp * exp(i K dirs.r)
    ja, ya = sph_jy(N_MAX, np.array(K * a)); jd = deriv(ja, K * a, N_MAX); hd = jd + 1j * deriv(ya, K * a, N_MAX)
    n = np.arange(N_MAX + 1); coef = (2 * n + 1) * 1j ** n * (-jd / hd)
    r = np.linalg.norm(pts, axis=1); jr, yr = sph_jy(N_MAX, K * r); hr = (jr + 1j * yr)[:N_MAX + 1]
    cg = np.clip((pts / r[:, None]) @ dirs.T, -1, 1)    # cos of the angle between each wave direction and each point
    return np.einsum("n,np,npm,m->p", coef, hr, legendre(N_MAX, cg), amp)

fu, fv = FOCI[0]; pf = surf(fu, fv); nf = normal(pf[None, :])[0]
w = quiet(spots(0.03, (90, -90)), 0.005)
gw = green(pf[None, :], None)[0] * w                   # contribution of each element at the focus, direct plus reflected
on = np.abs(gw) > 0
d = pf - EP[on]; d /= np.linalg.norm(d, axis=1, keepdims=True)
dm = d - 2 * (d @ nf)[:, None] * nf                    # reflected waves
dirs = np.vstack([d, dm]); amp = np.concatenate([gw[on], gw[on]]) / 2
p_inc = gw.sum()
t1 = np.cross(nf, EV); t1 /= np.linalg.norm(t1); t2 = np.cross(nf, t1)
ang = np.radians(np.arange(0, 360, 5))
print(f"Drop scattering: rigid hemisphere on rigid glass at focus 1 ({db(p_inc):.1f} dB), {on.sum()} elements, quieting drive; levels on the glass around the drop")
for dia in (1e-3, 2e-3, 3e-3, 5e-3):
    a = dia / 2; parts = []
    for rho in (0.02, 0.03, 0.05):
        pts = rho * (np.cos(ang)[:, None] * t1 + np.sin(ang)[:, None] * t2)
        ps = scatter(a, amp, dirs, pts)
        rel = 20 * np.log10(np.abs(ps) / abs(p_inc))
        parts.append(f"{rho*100:.0f} cm {10*math.log10(np.mean(10**(rel/10))):+.0f} dB mean, {rel.max():+.0f} max")
    ray = 20 * math.log10(K ** 2 * a ** 3 / 0.03 * abs(1 - 1.5 * math.cos(math.pi)) / 3)   # rigid sphere, small ka: |p_s/p_i| = (ka)^2 a / r * (1 - 1.5 cos theta) / 3, theta = 180 deg (back towards the source)
    print(f"  {dia*1e3:.0f} mm (ka {K*a:.2f}): " + "; ".join(parts) + f" re the focus (Rayleigh estimate at 3 cm {ray:+.0f} dB)")
