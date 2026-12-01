# Stored patterns taken in turn (B102): four foci at once against one focus per time slot; pedestrian zone over the sequence; element ring-up per burst; burst rates per base rhythm.
# Prints the numbers used in the text. Foci and element selection: make_field.py, up to its sweep.
import math
import os
import numpy as np

SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_field.py")).read()
exec(SRC[:SRC.index("f0 = db(A_F @ w0)")])

Q_EL = float(os.environ.get("SEQ_Q", 20))              # quality factor of an element (verify against a data sheet)
TAU = Q_EL / (math.pi * F)                             # amplitude time constant of the element, s
R_ZONE, GROUND = 4.0, -1.1                             # pedestrian zone as in make_model.py

phi = np.linspace(-math.pi, math.pi, 720, endpoint=False); z = np.linspace(GROUND + 0.5, GROUND + 2.0, 31)
PH, ZZ = np.meshgrid(phi, z)
PZ = np.stack([R_ZONE * np.sin(PH), R_ZONE * np.cos(PH), ZZ], -1).reshape(-1, 3)

def zone_int(w):                                       # intensity in the zone, relative units
    return np.abs(field(PZ, w, None, onglass=False, chunk=400)) ** 2

def zdb(i):
    return 10 * math.log10(i.mean()) - 20 * math.log10(P_REF), 10 * math.log10(i.max()) - 20 * math.log10(P_REF)

once = zone_int(w0)
print(f"Sequence: {len(EP)} elements, {len(FOCI)} foci, element Q {Q_EL:.0f} (time constant {TAU*1e3:.2f} ms)")
f_once = db(A_F @ w0)
print(f"  four at once, phase-only at rated drive: foci {f_once.min():.1f}-{f_once.max():.1f} dB; zone mean {zdb(once)[0]:.0f} dB, max {zdb(once)[1]:.0f} dB")

acc, fl = np.zeros(len(PZ)), []
for i in range(len(FOCI)):
    wi = np.conj(A_F[i]) / np.maximum(np.abs(A_F[i]), 1e-30) * (np.abs(A_F[i]) > 0)
    fl.append(db(A_F[i] @ wi)); acc += zone_int(wi) / len(FOCI)
print(f"  in turn: foci {min(fl):.1f}-{max(fl):.1f} dB in their slots, {min(fl)-6.02:.1f}-{max(fl)-6.02:.1f} dB on average; zone mean {zdb(acc)[0]:.0f} dB, max {zdb(acc)[1]:.0f} dB over the sequence")

for slot in (1e-3, 0.75e-3, 0.5e-3, 0.25e-3):         # mean intensity of a burst of this length after switching, re steady state
    t = np.linspace(0, slot, 2001); a = 1 - np.exp(-t / TAU)
    print(f"  burst {slot*1e3:.2f} ms: mean focus intensity {10*math.log10(np.trapezoid(a**2, t)/slot):+.1f} dB re steady state")
for base in (1e3, 4e3):
    rates = sorted({round(base / n) for n in range(len(FOCI), 41) if 150 <= base / n <= 500})
    print(f"  burst rates with {len(FOCI)} foci in turn at a {base/1e3:.0f} kHz rhythm, 150-500 Hz: " + ", ".join(str(r) for r in rates[::-1]) + " Hz")
