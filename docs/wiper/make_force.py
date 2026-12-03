# Radiation force on water drops on the glass (B144): rigid-sphere scattering series, the level that unpins drops of each size, sensitivity to the contact-angle hysteresis, gradient force in the focus, a standing wave for comparison, and the predictions of a bead-pendulum test. Prints the numbers used in the text.
import math
from common import (G_ACC, RHO_W, RHO_A, C_A, P_REF, K_US, SURF, L_77, L_NL, retention, push_eff,
                    drop_push, r_image, level, intensity, need_level)

SIZES = (0.5e-3, 1e-3, 1.5e-3, 2e-3, 3e-3)

def iso9613(f, T=293.15, h_rel=50.0, pa=101.325):   # air absorption, dB/m (ISO 9613-1)
    T0, T01, pr = 293.15, 273.16, 101.325
    psat = pr * 10 ** (-6.8346 * (T01 / T) ** 1.261 + 4.6151)
    h = h_rel * psat / pa
    frO = pa / pr * (24 + 4.04e4 * h * (0.02 + h) / (0.391 + h))
    frN = pa / pr * (T / T0) ** -0.5 * (9 + 280 * h * math.exp(-4.170 * ((T / T0) ** (-1 / 3) - 1)))
    return 8.686 * f * f * (1.84e-11 * (pr / pa) * (T / T0) ** 0.5 + (T / T0) ** -2.5 * (
        0.01275 * math.exp(-2239.1 / T) / (frO + f * f / frO) + 0.1068 * math.exp(-3352 / T) / (frN + f * f / frN)))

def mirror_level(d, ta, tr):        # level of the earlier drafts: full reflection, F = 2 I A_front / c
    Fr, _, A = retention(d, ta, tr)
    return level(Fr * C_A / (2 * A))

print(f"Series check: Y/(ka)^4 at ka 0.02 = {push_eff(0.02)/0.02**4:.4f} (11/9 = {11/9:.4f}); Y(30) = {push_eff(30.0):.3f}")
for d in (1e-3, 2e-3, 3e-3, 10e-3):
    x = K_US * d / 2
    print(f"  free sphere {d*1e3:.0f} mm: ka {x:.3f}, Y {push_eff(x):.4f}, {10*math.log10(2/push_eff(x)):.1f} dB below the mirror law")

print("Drop and image as one sphere: " + ", ".join(f"{d*1e3:.1f} mm kR {K_US*r_image(d):.2f}" for d in SIZES))
print("Steady level at the glass that unpins a drop, 40 kHz (series; mirror law of earlier drafts in brackets):")
for name, (ta, tr) in SURF.items():
    row = [f"{d*1e3:.1f} mm {need_level(d, ta, tr):.1f} ({mirror_level(d, ta, tr):.0f})" for d in SIZES]
    print(f"  {name} ({ta}/{tr} deg): " + "; ".join(row))

ta, tr = SURF["hydrophobic coating"]
print("Hysteresis on the coating (advancing 110 deg):")
for hy in (20, 10, 5):
    print(f"  {hy:2d} deg: " + ", ".join(f"{d*1e3:.1f} mm {need_level(d, 110, 110 - hy):.1f}" for d in SIZES) + " dB")

print(f"Coated glass against the field model (7 x 7 {L_77} dB, 10 x 5 {L_NL} dB at rated drive, non-linear loss included):")
for d in SIZES:
    L = need_level(d, ta, tr)
    print(f"  {d*1e3:.1f} mm: need {L:.1f} dB, 7 x 7 {L_77 - L:+.1f} dB, 10 x 5 {L_NL - L:+.1f} dB")

print("Higher frequency (coated glass; air absorption at 20 C, 50 %):")
for f in (40e3, 80e3, 120e3):
    k = 2 * math.pi * f / C_A
    print(f"  {f/1e3:.0f} kHz, {iso9613(f):.1f} dB/m: " + ", ".join(f"{d*1e3:.1f} mm {need_level(d, ta, tr, k):.1f}" for d in SIZES) + " dB")

# Gradient force across a focus with Gaussian intensity profile exp(-2 x^2 / w^2), small-sphere (Gorkov) potential in a travelling wave
W3 = 5.4e-3                                            # -3 dB width of the spot across the beams, 7 x 7 layout, m
w = (W3 / 2) / math.sqrt(math.log(2) / 2)
print(f"Gradient force across the spot (-3 dB width {W3*1e3:.1f} mm), against the push, coated glass:")
for d in SIZES:
    rs = r_image(d)
    E = intensity(L_77) / C_A
    f_lat = 0.5 * (4 / 3 * math.pi * rs ** 3) * E * 2 * math.exp(-0.5) / w / 4
    f_push = drop_push(d, intensity(L_77))
    print(f"  {d*1e3:.1f} mm at {L_77} dB: lateral up to {f_lat*1e6:.2f} uN, push {f_push*1e6:.2f} uN, ratio {f_lat/f_push:.1f}")

# Standing wave of two opposing beams along the glass (Gorkov, small rigid sphere): peak force (5/6) pi R^3 k p0^2 / (rho c^2) on the cap plus image, half on the drop
print("Standing wave of two opposing beams, coated glass:")
for d in (1e-3, 2e-3):
    Fr, _, _ = retention(d, ta, tr); rs = r_image(d)
    p0 = math.sqrt(Fr / (0.5 * 5 / 6 * math.pi * rs ** 3 * K_US / (RHO_A * C_A ** 2)))
    print(f"  {d*1e3:.0f} mm: antinode {20*math.log10(p0/math.sqrt(2)/P_REF):.1f} dB rms, each beam {20*math.log10(p0/2/math.sqrt(2)/P_REF):.1f} dB at the glass")

print("Bead pendulum in a free travelling focus (water-density bead on a thread): deflection, mirror law / series:")
for d in (1e-3, 2e-3, 3e-3):
    a = d / 2; m = RHO_W * math.pi * d ** 3 / 6
    for L in (150, 160):
        I = intensity(L)
        fp = 2 * I * math.pi * a * a / C_A; fs = push_eff(K_US * a) * I * math.pi * a * a / C_A
        print(f"  {d*1e3:.0f} mm at {L} dB: {math.degrees(math.atan(fp/(m*G_ACC))):.1f} / {math.degrees(math.atan(fs/(m*G_ACC))):.1f} deg ({fp*1e6:.2f} / {fs*1e6:.3f} uN)")
