# Radiation force on water drops on the glass (B144, B157): rigid-sphere scattering series, absorption in the boundary layers on the drop, harmonics of the distorted wave, the level that unpins drops of each size, sensitivity to the contact-angle hysteresis, gradient force in the focus, a standing wave for comparison, and the predictions of a bead-pendulum test. Prints the numbers used in the text.
import math
from common import (G_ACC, RHO_W, RHO_A, C_A, P_REF, K_US, F_US, NU_A, PR_A, SURF, L_77, L_NL, HARM_77, HARM_105, HARM_SAW, retention, push_eff,
                    absorb_eff, drop_eff, drop_push, r_image, level, intensity, need_level)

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
dv = math.sqrt(2 * NU_A / (2 * math.pi * F_US))
print(f"Boundary layers on the drop at 40 kHz: viscous {dv*1e6:.1f} um, thermal {dv/math.sqrt(PR_A)*1e6:.1f} um")
print("Push over the scattering series, drop and image as one sphere (dB): absorption added; harmonics 2 to 4 of a sawtooth added as well (2nd only in brackets)")
for d in SIZES:
    r = r_image(d); y = push_eff(K_US * r)
    g = [10 * math.log10(drop_eff(r, K_US, True, h) / y) for h in ((), HARM_SAW, HARM_SAW[:1])]
    print(f"  {d*1e3:.1f} mm: absorption {absorb_eff(r, K_US)/y:.2f} of the series push, {g[0]:+.1f} dB; with harmonics {g[1]:+.1f} dB ({g[2]:+.1f})")
print("Steady level of the fundamental at the glass that unpins a drop, 40 kHz: with harmonics 2 to 4 of a sawtooth - fundamental only [scattering series alone; mirror law of earlier drafts]:")
for name, (ta, tr) in SURF.items():
    row = [f"{d*1e3:.1f} mm {need_level(d, ta, tr, harm=HARM_SAW):.1f}-{need_level(d, ta, tr):.1f} [{need_level(d, ta, tr, absorb=False):.1f}; {mirror_level(d, ta, tr):.0f}]" for d in SIZES]
    print(f"  {name} ({ta}/{tr} deg): " + "; ".join(row))

ta, tr = SURF["hydrophobic coating"]
print("Hysteresis on the coating (advancing 110 deg):")
for hy in (20, 10, 5):
    print(f"  {hy:2d} deg: " + ", ".join(f"{d*1e3:.1f} mm {need_level(d, 110, 110 - hy, harm=HARM_SAW):.1f}-{need_level(d, 110, 110 - hy):.1f}" for d in SIZES) + " dB")

print(f"Coated glass against the field model (7 x 7 {L_77} dB, 10 x 5 {L_NL} dB at rated drive, non-linear loss included):")
for d in SIZES + (0.75e-3, 1.25e-3, 1.75e-3):
    L, L7, L5 = need_level(d, ta, tr), need_level(d, ta, tr, harm=HARM_77), need_level(d, ta, tr, harm=HARM_105)
    print(f"  {d*1e3:.2f} mm: need {L7:.1f}-{L:.1f} dB, 7 x 7 {L_77 - L:+.1f} to {L_77 - L7:+.1f} dB, 10 x 5 {L_NL - L:+.1f} to {L_NL - L5:+.1f} dB (harmonics of each focus from the field model)")
for name, hm in (("fundamental only", ()), ("with harmonics", HARM_77)):
    lo, hi = 0.5e-3, 3e-3
    for _ in range(40):
        mid = (lo + hi) / 2
        if need_level(mid, ta, tr, harm=hm) > L_77: lo = mid
        else: hi = mid
    print(f"  7 x 7, steady, {name}: unpins from {hi*1e3:.2f} mm up")

print("Higher frequency (coated glass; air absorption at 20 C, 50 %):")
for f in (40e3, 80e3, 120e3):
    k = 2 * math.pi * f / C_A
    print(f"  {f/1e3:.0f} kHz, {iso9613(f):.1f} dB/m: " + ", ".join(f"{d*1e3:.1f} mm {need_level(d, ta, tr, k, harm=HARM_SAW):.1f}-{need_level(d, ta, tr, k):.1f}" for d in SIZES) + " dB")

# Gradient force across a focus with Gaussian intensity profile exp(-2 x^2 / w^2), small-sphere (Gorkov) potential in a travelling wave
W3 = 5.4e-3                                            # -3 dB width of the spot across the beams, 7 x 7 layout, m
w = (W3 / 2) / math.sqrt(math.log(2) / 2)
print(f"Gradient force across the spot (-3 dB width {W3*1e3:.1f} mm), against the push, coated glass:")
for d in SIZES:
    rs = r_image(d)
    E = intensity(L_77) / C_A
    f_lat = 0.5 * (4 / 3 * math.pi * rs ** 3) * E * 2 * math.exp(-0.5) / w / 4
    f_push, f_hi = drop_push(d, intensity(L_77)), drop_push(d, intensity(L_77), harm=HARM_77)
    print(f"  {d*1e3:.1f} mm at {L_77} dB: lateral up to {f_lat*1e6:.2f} uN, push {f_push*1e6:.2f} to {f_hi*1e6:.2f} uN, ratio {f_lat/f_push:.1f} to {f_lat/f_hi:.1f}")

# Air stream along the beams (B161): the sound lost before the focus leaves its momentum in the air; speed of an air stream whose drag on the drop equals the push, and the pinning force
from common import L_77_LIN, CD
e_lin, e_nl = (P_REF * 10 ** (L_77_LIN / 20)) ** 2 / (RHO_A * C_A ** 2), (P_REF * 10 ** (L_77 / 20)) ** 2 / (RHO_A * C_A ** 2)
print(f"Air stream: momentum flux at the focus {e_lin:.0f} Pa in linear acoustics, {e_nl:.0f} Pa in the fundamental after the loss; if the difference were all dynamic pressure of a stream: {math.sqrt(2*(e_lin-e_nl)/RHO_A):.0f} m/s (upper bound)")
for d in SIZES:
    Fr, _, A = retention(d, ta, tr)
    v = [math.sqrt(2 * f / (RHO_A * CD * A)) for f in (drop_push(d, intensity(L_77)), drop_push(d, intensity(L_77), harm=HARM_77), Fr)]
    print(f"  {d*1e3:.1f} mm: air speed at the drop whose drag equals the push at {L_77} dB {v[0]:.1f} to {v[1]:.1f} m/s, the pinning force {v[2]:.1f} m/s")

# Standing wave of two opposing beams along the glass (Gorkov, small rigid sphere): peak force (5/6) pi R^3 k p0^2 / (rho c^2) on the cap plus image, half on the drop
print("Standing wave of two opposing beams, coated glass:")
for d in (1e-3, 2e-3):
    Fr, _, _ = retention(d, ta, tr); rs = r_image(d)
    p0 = math.sqrt(Fr / (0.5 * 5 / 6 * math.pi * rs ** 3 * K_US / (RHO_A * C_A ** 2)))
    print(f"  {d*1e3:.0f} mm: antinode {20*math.log10(p0/math.sqrt(2)/P_REF):.1f} dB rms, each beam {20*math.log10(p0/2/math.sqrt(2)/P_REF):.1f} dB at the glass")

print("Bead pendulum in a free travelling focus (water-density bead on a thread): deflection, mirror law / series / series with absorption:")
for d in (1e-3, 2e-3, 3e-3):
    a = d / 2; m = RHO_W * math.pi * d ** 3 / 6
    for L in (150, 160):
        I = intensity(L)
        fp = 2 * I * math.pi * a * a / C_A; fs = push_eff(K_US * a) * I * math.pi * a * a / C_A; fa = drop_eff(a, K_US) * I * math.pi * a * a / C_A
        print(f"  {d*1e3:.0f} mm at {L} dB: {math.degrees(math.atan(fp/(m*G_ACC))):.1f} / {math.degrees(math.atan(fs/(m*G_ACC))):.1f} / {math.degrees(math.atan(fa/(m*G_ACC))):.1f} deg ({fp*1e6:.2f} / {fs*1e6:.3f} / {fa*1e6:.3f} uN)")
