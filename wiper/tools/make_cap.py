# Radiation force on a rigid spherical cap sitting on a rigid plane (B155, B161), in a grazing travelling wave and in the standing wave of two opposing
# grazing waves. The plane is replaced by the mirror image: cap and image form one body of revolution about the wall normal (z), in the field at the
# wall; the cap feels half the force along the wall. Boundary integral equation for the surface pressure (Nystrom on rings, azimuthal Fourier modes),
# force from the time-averaged momentum flux through a sphere around the body, and again from the surface pressure. Units: rho = c = 1, incident
# pressure amplitude 1 at the wall. Prints comparisons with common.py (drop_push, r_image) and with the Gor'kov force used by make_conveyor.py.
import math
import os
import sys
import numpy as np
from common import push_eff, sph_jy, r_image, cap, K_US, SURF

def body(theta, rs, ns):                             # rings of cap (z > 0) and image (z < 0): radius, height, normal (radial, axial), arc step
    al = (np.arange(ns) + 0.5) * theta / ns
    rho, z = rs * np.sin(al), -rs * math.cos(theta) + rs * np.cos(al)
    nr, nz = np.sin(al), np.cos(al)
    return (np.concatenate([rho, rho[::-1]]), np.concatenate([z, -z[::-1]]), np.concatenate([nr, nr[::-1]]), np.concatenate([nz, -nz[::-1]]),
            rs * theta / ns)

def solve(k, geo, nphi, mmax, incs):                 # surface pressure (rings x azimuths) for each incident field
    rho, z, nr, nz, ds = geo
    N = len(rho); phi = 2 * math.pi * np.arange(nphi) / nphi
    cph, sph = np.cos(phi), np.sin(phi)
    w = rho * ds * (2 * math.pi / nphi)
    ms = np.concatenate([np.arange(0, mmax + 1), np.arange(-mmax, 0)])
    A = np.zeros((len(ms), N, N), complex); D = np.zeros(N)
    Y = np.stack([rho[:, None] * cph, rho[:, None] * sph, z[:, None] * np.ones(nphi)], -1)          # N, nphi, 3
    NY = np.stack([nr[:, None] * cph, nr[:, None] * sph, nz[:, None] * np.ones(nphi)], -1)
    for i in range(N):
        d = Y - np.array([rho[i], 0.0, z[i]])
        r = np.sqrt((d ** 2).sum(-1)); r[i, 0] = 1.0
        dn = (d * NY).sum(-1)
        k0 = -dn / (4 * math.pi * r ** 3) * w[:, None]
        kk = (1j * k * r - 1) * np.exp(1j * k * r) * dn / (4 * math.pi * r ** 3) * w[:, None]
        k0[i, 0] = 0; kk[i, 0] = 0
        D[i] = k0.sum()
        A[:, i, :] = (np.fft.ifft(kk, axis=1) * nphi)[:, ms].T
    out = []
    for inc in incs:
        pin = inc(Y)                                  # N, nphi
        ph = np.fft.fft(pin, axis=1) / nphi
        p = np.zeros((N, nphi), complex); pm = np.zeros((N, nphi), complex)
        for j, m in enumerate(ms):
            pm[:, m % nphi] = np.linalg.solve(np.diag(1 + D) - A[j], ph[:, m % nphi])
        out.append(np.fft.ifft(pm, axis=1) * nphi)
    return out, (Y, NY, w)

def gauss_sphere(R, nt=24, nph=48):                  # points, outward normals and weights on a sphere of radius R
    x, wt = np.polynomial.legendre.leggauss(nt)
    ph = 2 * math.pi * (np.arange(nph) + 0.5) / nph
    st = np.sqrt(1 - x ** 2)
    n = np.stack([st[:, None] * np.cos(ph), st[:, None] * np.sin(ph), x[:, None] * np.ones(nph)], -1).reshape(-1, 3)
    return R * n, n, np.repeat(wt, nph) * (2 * math.pi / nph) * R * R

def scattered(k, p, mesh, X, sub=4):                 # scattered pressure and its gradient at points X (off the surface)
    Y, NY, w = mesh
    Ys, NYs = Y[:, ::sub].reshape(-1, 3), NY[:, ::sub].reshape(-1, 3)
    q = (p[:, ::sub] * w[:, None] * sub).reshape(-1)
    ps = np.zeros(len(X), complex); gs = np.zeros((len(X), 3), complex)
    for a in range(0, len(X), 64):
        d = Ys[None] - X[a:a + 64, None]              # targets, sources, 3
        r = np.sqrt((d ** 2).sum(-1)); dn = (d * NYs[None]).sum(-1); e = np.exp(1j * k * r)
        g = (1j * k * r - 1) * e / (4 * math.pi * r ** 3)
        gp = e * (-k * k / r ** 2 - 3 * (1j * k * r - 1) / r ** 4) / (4 * math.pi)
        ps[a:a + 64] = (g * dn) @ q
        gs[a:a + 64] = np.einsum("ts,tsc->tc", -gp * dn / r * q, d) - (g * q) @ NYs
    return ps, gs

def flux_force(k, p, grad, n, wt):                    # force on what is inside the sphere, from total pressure and gradient on it
    gn = (grad * n).sum(-1)
    lag = (np.abs(p) ** 2 - (np.abs(grad) ** 2).sum(-1) / k ** 2) / 4
    f = lag[:, None] * n + (grad * np.conj(gn)[:, None]).real / (2 * k * k)
    return -(f * wt[:, None]).sum(0)

def surf_force(k, p, geo, mesh, nphi):                # x-force on the cap alone (z > 0), from the surface pressure
    rho, z, nr, nz, ds = geo
    Y, NY, w = mesh; ns = len(rho) // 2
    m = np.fft.fftfreq(nphi, 1 / nphi)
    dphi = np.fft.ifft(1j * m * np.fft.fft(p, axis=1), axis=1) / rho[:, None]
    dsd = np.concatenate([np.gradient(p[:ns], ds, axis=0, edge_order=2), np.gradient(p[ns:], ds, axis=0, edge_order=2)])
    lag = (np.abs(p) ** 2 - (np.abs(dphi) ** 2 + np.abs(dsd) ** 2) / k ** 2) / 4
    fx = -(lag * NY[..., 0] * w[:, None])
    return fx[:ns].sum(), fx[ns:].sum()

def series_field(k, a, e_dirs, amps, X, nmax=25):     # exact total field of a rigid sphere for a sum of plane waves (directions e, amplitudes)
    j, y = sph_jy(nmax + 1, k * a)
    dj = np.empty(nmax + 1); dy = np.empty(nmax + 1); x = k * a
    dj[0] = -j[1]; dy[0] = -y[1]
    for n in range(1, nmax + 1):
        dj[n] = j[n - 1] - (n + 1) / x * j[n]; dy[n] = y[n - 1] - (n + 1) / x * y[n]
    s = -dj / (dj + 1j * dy)
    r = np.linalg.norm(X, axis=1); out = np.zeros(len(X), complex)
    for e, am in zip(e_dirs, amps):
        cg = X @ e / r
        P0, P1 = np.ones_like(cg), cg
        tot = np.exp(1j * k * X @ e)
        for n in range(nmax + 1):
            hn = np.array([complex(*[q[n] for q in sph_jy(nmax + 1, k * rr)]) for rr in np.unique(np.round(r, 12))])
            hn = hn[np.searchsorted(np.unique(np.round(r, 12)), np.round(r, 12))]
            Pn = P0 if n == 0 else P1
            tot = tot + (2 * n + 1) * 1j ** n * s[n] * hn * Pn
            if n >= 1: P0, P1 = P1, ((2 * n + 1) * cg * P1 - n * P0) / (n + 1)
        out += am * tot
    return out

EXH = np.array([1.0, 0.0, 0.0])
def travelling(k):
    return lambda Y: np.exp(1j * k * Y[..., 0])
def standing(k):                                     # antinode an eighth of a wavelength up the x axis: Gor'kov force on a small body is then at its peak, towards -x
    x0 = math.pi / (4 * k)
    return lambda Y: np.cos(k * (Y[..., 0] - x0))

def case(theta_deg, kR, ns=120, nphi=384, mmax=12, check=False):   # body of the cap with contact angle theta whose image sphere has kR; forces in units of E0 = 1/2
    th = math.radians(theta_deg); k = 1.0
    Ri = kR / k                                       # radius of the sphere of the volume of cap and image
    Vb = 4 / 3 * math.pi * Ri ** 3
    f = (2 - 3 * math.cos(th) + math.cos(th) ** 3) / 3
    rs = (Vb / 2 / (math.pi * f)) ** (1 / 3)
    geo = body(th, rs, ns)
    (pt, pst), mesh = solve(k, geo, nphi, mmax, (travelling(k), standing(k)))
    Rc = 1.5 * max(geo[0].max(), geo[1].max())
    X, n, wt = gauss_sphere(Rc)
    res = {}
    for name, p, inc in (("trav", pt, travelling(k)), ("stand", pst, standing(k))):
        ps, gs = scattered(k, p, mesh, X)
        h = 1e-5
        pi_ = inc(X); gi = np.stack([(inc(X + h * np.eye(3)[c]) - inc(X - h * np.eye(3)[c])) / (2 * h) for c in range(3)], -1)
        F = flux_force(k, pi_ + ps, gi + gs, n, wt)
        res[name] = F[0]
        if check: res[name + "_surf"] = surf_force(k, p, geo, mesh, nphi)
    E0 = 0.5
    y_series = push_eff(kR) * math.pi * Ri ** 2 * E0                   # paper: force on the image sphere, travelling wave
    gorkov = -(5 / 8) * Vb * k * 1.0                                  # paper: Gor'kov peak force on the volume of cap and image, p0 = 1
    res.update(dict(theta=theta_deg, kR=kR, trav_db=10 * math.log10(res["trav"] / y_series), stand_db=10 * math.log10(res["stand"] / gorkov),
                    y_body=res["trav"] / (math.pi * Ri ** 2 * E0), krs=k * rs))
    return res

if __name__ == "__main__":
    import multiprocessing as mp
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("check", "all"):
        print("Check 1, free rigid sphere (contact angle 90 deg), travelling wave: solver against the series of common.py; standing wave against Gor'kov")
        for kR in (0.1, 0.2307, 0.4615, 0.9229, 1.2):
            for ns in (60, 120):
                r = case(90.0, kR, ns=ns, nphi=192 if ns == 60 else 384, check=True)
                print(f"  kR {kR:.4f}, {ns} rings per half: Y solver {r['y_body']:.6f}, series {push_eff(kR):.6f} ({r['trav_db']:+.3f} dB); cap alone from the surface "
                      f"{2 * r['trav_surf'][0] / (math.pi * kR ** 2 * 0.5):.6f}; standing over Gor'kov {r['stand_db']:+.3f} dB (surface {10 * math.log10(2 * r['stand_surf'][0] / (-(5 / 8) * 4 / 3 * math.pi * kR ** 3)):+.3f})", flush=True)
        print("Check 2, same integrator on the exact series field of the sphere (momentum flux through a sphere of 1.5 radii):")
        for kR in (0.2307, 0.4615, 0.9229):
            X, n, wt = gauss_sphere(1.5 * kR)
            def grad(fun, h=1e-4):
                return np.stack([(fun(X + h * np.eye(3)[c]) - fun(X - h * np.eye(3)[c])) / (2 * h) for c in range(3)], -1)
            ft = lambda P: series_field(1.0, kR, [EXH], [1.0], P)
            x0 = math.pi / 4
            fs = lambda P: series_field(1.0, kR, [EXH, -EXH], [0.5 * np.exp(-1j * x0), 0.5 * np.exp(1j * x0)], P)
            Ft = flux_force(1.0, ft(X), grad(ft), n, wt)[0]; Fs = flux_force(1.0, fs(X), grad(fs), n, wt)[0]
            print(f"  kR {kR:.4f}: Y {Ft / (math.pi * kR ** 2 * 0.5):.6f} (series {push_eff(kR):.6f}); exact standing-wave force over Gor'kov {10 * math.log10(Fs / (-(5 / 8) * 4 / 3 * math.pi * kR ** 3)):+.3f} dB", flush=True)
    if what in ("table", "all"):
        angles = (27.5, 60.0, 90.0, 100.0, 105.0, 107.5, 110.0, 130.0, 156.0)
        sizes = (0.5e-3, 1e-3, 1.5e-3, 2e-3, 3e-3)
        jobs = [(a, K_US * r_image(d)) for a in angles for d in sizes]
        with mp.Pool(4) as pool: out = pool.starmap(case, jobs)
        print("Cap on a plane against the paper's laws at 40 kHz, dB (positive: the cap feels more than the paper's law). Rows: contact angle; columns: drop diameter (kR of the image sphere)")
        print("  travelling wave, against 0.5 Y(k r_image) pi r_image^2 I/c:")
        print("    angle   " + "  ".join(f"{d*1e3:.1f} mm ({K_US*r_image(d):.2f})" for d in sizes))
        for a in angles:
            print(f"    {a:5.1f}   " + "  ".join(f"{r['trav_db']:+13.2f}" for r in out if r["theta"] == a))
        print("  standing wave, against the Gor'kov peak force with the drop's volume:")
        for a in angles:
            print(f"    {a:5.1f}   " + "  ".join(f"{r['stand_db']:+13.2f}" for r in out if r["theta"] == a))
    if what in ("conv", "all"):
        print("Convergence, 100 and 27.5 and 156 deg at kR 0.4615 (1 mm): rings per half 60 / 120 / 200")
        for a in (100.0, 27.5, 156.0):
            rr = [case(a, 0.4615, ns=ns, nphi=nphi) for ns, nphi in ((60, 192), (120, 384), (200, 512))]
            print(f"  {a:5.1f} deg: travelling " + " / ".join(f"{r['trav_db']:+.3f}" for r in rr) + " dB; standing " + " / ".join(f"{r['stand_db']:+.3f}" for r in rr) + " dB", flush=True)
