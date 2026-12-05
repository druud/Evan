# Shared constants and functions of the wiper scripts: air, water, drop geometry, pinning force, radiation force on a drop, and the field-model levels used by the drop model.
import math
import numpy as np

G_ACC = 9.81
RHO_W, RHO_A, GAMMA, C_W, C_A = 1000.0, 1.2, 0.072, 1480.0, 343.0
P_REF = 20e-6
F_US = 40e3
K_US = 2 * math.pi * F_US / C_A
K_RET = 1.0                         # retention factor
K_U, CD = 0.5, 1.0                  # local air speed at the drop as a fraction of the car speed, drop drag coefficient
NU_A, PR_A, GAM_A = 1.5e-5, 0.71, 1.4   # air: kinematic viscosity (m^2/s), Prandtl number, ratio of specific heats
HARM_SAW = (1 / 2, 1 / 3, 1 / 4)    # harmonics 2 to 4 of a sawtooth wave, pressure over the fundamental

SURF = {  # name: (advancing, receding) contact angle, degrees; assumed values
    "untreated glass": (40, 15),
    "hydrophobic coating": (110, 90),
    "superhydrophobic": (160, 152),
}

# Focus levels from the field model (make_model.py, focus 1 of Figure fig:model3d), dB at the glass
L_RATED = 164.9                     # 10 x 5 panels, rated drive, linear
L_NL = 158.9                        # 10 x 5 panels, rated drive, non-linear loss included
L_77_LIN = 171.7                    # 7 x 7 panels, rated drive, linear
L_77 = 165.0                        # 7 x 7 panels, rated drive, non-linear loss included
HARM_77 = (0.484, 0.318, 0.236)     # 7 x 7 panels, rated drive: harmonics 2 to 4 at the focus, pressure over the fundamental, all beams in phase (make_model.py)
HARM_105 = (0.486, 0.319, 0.237)    # the same, 10 x 5 panels

def cap(d, theta):                  # spherical cap of the volume of a sphere of diameter d: volume, base width, height, frontal area, sphere radius
    V = math.pi * d ** 3 / 6
    f = (2 - 3 * math.cos(theta) + math.cos(theta) ** 3) / 3
    rs = (V / (math.pi * f)) ** (1 / 3)
    w = 2 * rs * math.sin(theta)
    h = rs * (1 - math.cos(theta))
    A_front = rs ** 2 * (theta - math.sin(theta) * math.cos(theta))
    return V, w, h, A_front, rs

def retention(d, ta, tr):           # pinning force (N), volume, frontal area
    th = math.radians((ta + tr) / 2)
    V, w, h, A, _ = cap(d, th)
    return K_RET * GAMMA * w * (math.cos(math.radians(tr)) - math.cos(math.radians(ta))), V, A

def sph_jy(nmax, x):                # spherical Bessel j_n (downward recurrence) and y_n (upward), n = 0..nmax+1
    j = np.zeros(nmax + 2); y = np.zeros(nmax + 2)
    m = nmax + 40 + int(x); a, b = 0.0, 1e-30; tmp = {}
    for n in range(m, 0, -1):
        a, b = b, (2 * n + 1) / x * b - a
        if n - 1 <= nmax + 1: tmp[n - 1] = b
    sc = (math.sin(x) / x) / tmp[0]
    for n in range(nmax + 2): j[n] = tmp[n] * sc
    y[0] = -math.cos(x) / x; y[1] = -math.cos(x) / x ** 2 - math.sin(x) / x
    for n in range(1, nmax + 1): y[n + 1] = (2 * n + 1) / x * y[n] - y[n - 1]
    return j, y

def push_eff(x, nmax=None):         # radiation-force efficiency Y = F / (pi a^2 I / c) of a fixed rigid sphere in a plane travelling wave, x = ka
    nmax = nmax or int(x) + 30
    j, y = sph_jy(nmax + 1, x)
    dj = np.empty(nmax + 1); dy = np.empty(nmax + 1)
    dj[0] = -j[1]; dy[0] = -y[1]
    for n in range(1, nmax + 1):
        dj[n] = j[n - 1] - (n + 1) / x * j[n]; dy[n] = y[n - 1] - (n + 1) / x * y[n]
    s = -dj / (dj + 1j * dy)
    al, be = s.real, s.imag
    tot = sum((n + 1) * (al[n] + al[n + 1] + 2 * (al[n] * al[n + 1] + be[n] * be[n + 1])) for n in range(nmax))
    return -4 / x ** 2 * tot

def scat_coef(x, nmax):             # scattering coefficients s_n = alpha_n + i beta_n of a rigid sphere, n = 0..nmax
    j, y = sph_jy(nmax + 1, x)
    dj = np.empty(nmax + 1); dy = np.empty(nmax + 1)
    dj[0] = -j[1]; dy[0] = -y[1]
    for n in range(1, nmax + 1):
        dj[n] = j[n - 1] - (n + 1) / x * j[n]; dy[n] = y[n - 1] - (n + 1) / x * y[n]
    return -dj / (dj + 1j * dy)

def stand_eff(x):                   # peak force on a fixed rigid sphere in a plane standing wave over the small-sphere (Gor'kov) force, x = ka
    nmax = int(x) + 30
    s = scat_coef(x, nmax); al, be = s.real, s.imag
    tot = sum((n + 1) * (-1) ** (n + 1) * (be[n] * (1 + 2 * al[n + 1]) - be[n + 1] * (1 + 2 * al[n])) for n in range(nmax))
    return 8 / x ** 2 * tot / (20 / 3 * x)

def absorb_eff(a, k):               # efficiency F / (pi a^2 I / c) of the sound absorbed in the viscous and thermal boundary layers on a sphere of radius a, layers thin against a wavelength
    dv = math.sqrt(2 * NU_A / (k * C_A)); dt = dv / math.sqrt(PR_A)
    return 3 * k * dv * (1 + dv / a) + 2 * k * dt * (GAM_A - 1)

def r_image(d):                     # radius of the sphere with the volume of the drop and its mirror image in the glass
    return d / 2 * 2 ** (1 / 3)

def drop_eff(r, k, absorb=True, harm=()):   # efficiency of a sphere of radius r for a wave of fundamental wavenumber k: scattering, absorption on the sphere, harmonics n = 2.. of relative pressure harm
    tot = 0.0
    for n, b in enumerate((1.0,) + tuple(harm), 1):
        tot += b ** 2 * (push_eff(n * k * r) + (absorb_eff(r, n * k) if absorb else 0.0))
    return tot

def drop_push(d, I_glass, k=K_US, absorb=True, harm=()):   # force (N) along the glass on a drop of diameter-equivalent d: drop plus image as one rigid sphere in the field at the glass, I_glass the intensity of the fundamental; half the force on the drop
    r = r_image(d)
    return 0.5 * drop_eff(r, k, absorb, harm) * math.pi * r ** 2 * I_glass / C_A

def level(I):                       # SPL (dB re 20 uPa) of a travelling wave of intensity I
    return 20 * math.log10(math.sqrt(I * RHO_A * C_A) / P_REF)

def intensity(L):
    return (P_REF * 10 ** (L / 20)) ** 2 / (RHO_A * C_A)

def need_level(d, ta, tr, k=K_US, absorb=True, harm=()):   # steady level of the fundamental at the glass that just unpins a drop
    Fr, _, _ = retention(d, ta, tr)
    return level(Fr / drop_push(d, 1.0, k, absorb, harm))
