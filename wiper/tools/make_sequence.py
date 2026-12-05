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
on = np.abs(w0) > 0
print(f"  four at once, summed per-focus phases, strongest element at rated drive (rms drive {np.sqrt(np.mean(np.abs(w0[on])**2)):.2f} of rated): foci {f_once.min():.1f}-{f_once.max():.1f} dB; zone mean {zdb(once)[0]:.0f} dB, max {zdb(once)[1]:.0f} dB")
wp = np.exp(1j * np.angle(w0)) * on
f_po = db(A_F @ wp); po = zone_int(wp)
print(f"  four at once, phase-only (every element in use at rated drive): foci {f_po.min():.1f}-{f_po.max():.1f} dB; zone mean {zdb(po)[0]:.0f} dB, max {zdb(po)[1]:.0f} dB")
use = np.abs(A_F) > 0
shared = use.sum(0) > 1
dt = []
for e in np.where(shared)[0]:                         # spread of the travel times from a shared element to the foci it serves
    r = [np.linalg.norm(surf(*FOCI[i]) - EP[e]) for i in range(len(FOCI)) if use[i, e]]
    dt.append((max(r) - min(r)) / C_A)
print(f"  elements serving more than one focus: {shared.sum()} of {use.any(0).sum()}; travel-time spread to their foci up to {max(dt)*1e3:.2f} ms, median {np.median(dt)*1e3:.2f} ms")

acc, fl = np.zeros(len(PZ)), []
for i in range(len(FOCI)):
    wi = np.conj(A_F[i]) / np.maximum(np.abs(A_F[i]), 1e-30) * (np.abs(A_F[i]) > 0)
    fl.append(db(A_F[i] @ wi)); acc += zone_int(wi) / len(FOCI)
print(f"  in turn: foci {min(fl):.1f}-{max(fl):.1f} dB in their slots, {min(fl)-6.02:.1f}-{max(fl)-6.02:.1f} dB on average; zone mean {zdb(acc)[0]:.0f} dB, max {zdb(acc)[1]:.0f} dB over the sequence")

# Non-linear loss of both ways (B161): each speaker's beam distorts on its own along its ray to each focus, as nl_check of make_model.py, with all the elements that speaker drives
BETA_NL, RHO_NL, N_RAY = 1.2, 1.2, 400
def fund(sig):                                         # fundamental left after distortion, as make_model.py
    if sig <= 1: return float(2 * j1(np.array(sig)) / sig) if sig > 1e-6 else 1.0
    if sig >= 3: return 2 / (1 + sig)
    a, b = math.log(fund(1.0)), math.log(fund(3.0)); return math.exp(a + (b - a) * (sig - 1) / 2)
def nl_focus(i, w):                                    # level at focus i for the drive w: linear, with the loss; median shock parameter
    pf = surf(*FOCI[i]); lin, nlv, sigs = 0j, 0j, []
    for sp in sorted(set(ESPK[use[i]])):
        m = ESPK == sp
        ray = SP[sp] + np.linspace(0, 1, N_RAY)[1:, None] * (pf - SP[sp])
        pk = np.sqrt(2) * np.abs(field(ray, w[m], m, onglass=False))
        sig = BETA_NL * K / (RHO_NL * C_A ** 2) * pk.sum() * np.linalg.norm(pf - SP[sp]) / (N_RAY - 1)
        c = A_F[i, m] @ w[m]
        lin += c; nlv += fund(sig) * c; sigs.append(sig)
    return db(lin), db(nlv), np.median(sigs)
n_once = np.array([nl_focus(i, wp) for i in range(len(FOCI))])
n_turn = np.array([nl_focus(i, np.conj(A_F[i]) / np.maximum(np.abs(A_F[i]), 1e-30) * use[i]) for i in range(len(FOCI))])
print("  with the non-linear loss, per focus: four at once " + ", ".join(f"{a:.1f}" for a in n_once[:, 1]) + f" dB (loss {(n_once[:,0]-n_once[:,1]).min():.1f}-{(n_once[:,0]-n_once[:,1]).max():.1f} dB, median shock parameter {n_once[:,2].min():.1f}-{n_once[:,2].max():.1f}); "
      "in turn, in the slot " + ", ".join(f"{a:.1f}" for a in n_turn[:, 1]) + f" dB (loss {(n_turn[:,0]-n_turn[:,1]).min():.1f}-{(n_turn[:,0]-n_turn[:,1]).max():.1f} dB, shock parameter {n_turn[:,2].min():.1f}-{n_turn[:,2].max():.1f}), "
      "on average " + ", ".join(f"{a-6.02:.1f}" for a in n_turn[:, 1]) + " dB; in turn on average less at once: " + ", ".join(f"{a-6.02-b:+.1f}" for a, b in zip(n_turn[:, 1], n_once[:, 1])) + " dB")

for slot in (1e-3, 0.75e-3, 0.5e-3, 0.25e-3):         # mean intensity of a burst of this length after switching, re steady state
    t = np.linspace(0, slot, 2001); a = 1 - np.exp(-t / TAU)
    print(f"  burst {slot*1e3:.2f} ms: mean focus intensity {10*math.log10(np.trapezoid(a**2, t)/slot):+.1f} dB re steady state")
for base in (1e3, 4e3):
    rates = sorted({round(base / n) for n in range(len(FOCI), 41) if 150 <= base / n <= 500})
    print(f"  burst rates with {len(FOCI)} foci in turn at a {base/1e3:.0f} kHz rhythm, 150-500 Hz: " + ", ".join(str(r) for r in rates[::-1]) + " Hz")

# Sequence in time (B147): four foci in turn, each element starting its burst for a focus earlier by its travel time to it, so that the bursts arrive in the focus's slot.
# Elements serving several foci then overlap their bursts. Drive rules for an element: "lone" each focus as if the others did not exist (exceeds rated drive where bursts overlap);
# "clip" the sum of its bursts, limited to rated drive with the phase of the sum; "split" the sum divided by the number of its bursts active at that moment; "assign" each shared element serves only the focus it reaches most strongly.
# Element ring-up: first order with time constant TAU on the complex envelope. Square bursts, one slot each; levels are rms over the period and over the focus's own slot.
DT = 5e-6
DLY = np.array([[np.linalg.norm(surf(*FOCI[i]) - EP[e]) / C_A for e in range(len(EP))] for i in range(len(FOCI))])
PH_W = np.where(use, np.conj(A_F) / np.maximum(np.abs(A_F), 1e-30), 0)
strongest = np.argmax(np.abs(A_F), 0)

def seq_levels(slot, rule):
    nf = len(FOCI); n = int(round(nf * slot / DT)); ns = int(round(slot / DT)); t = np.arange(n)
    act = np.zeros((nf, len(EP), n), bool)
    for i in range(nf):
        for e in np.where(use[i])[0]:
            if rule == "assign" and strongest[e] != i: continue
            d = int(round(DLY[i, e] / DT))
            act[i, e] = ((t + d) % n >= i * ns) & ((t + d) % n < (i + 1) * ns)
    comp = act * PH_W[:, :, None]                      # (focus, element, time)
    s = comp.sum(0)
    if rule == "clip": s = np.where(np.abs(s) > 1, s / np.maximum(np.abs(s), 1e-30), s)
    if rule == "split": s = s / np.maximum(act.sum(0), 1)
    a = math.exp(-DT / TAU)
    def ring(x):                                       # first-order ring-up, periodic steady state
        y = np.zeros(x.shape[:-1], complex)
        for _ in range(3):
            out = np.empty_like(x)
            for k in range(x.shape[-1]): y = a * y + (1 - a) * x[..., k]; out[..., k] = y
        return out
    res = []
    for i in range(nf):
        x = ring(comp[i] if rule == "lone" else s)
        p = np.zeros(n, complex)
        for e in np.where(use[i])[0]:
            p += A_F[i, e] * np.roll(x[e], int(round(DLY[i, e] / DT)))
        own = slice(i * ns, (i + 1) * ns)
        res.append((10 * math.log10(np.mean(np.abs(p) ** 2)) - 20 * math.log10(P_REF),
                    10 * math.log10(np.mean(np.abs(p[own]) ** 2)) - 20 * math.log10(P_REF),
                    np.mean(np.abs(p[own]) ** 2) / np.mean(np.abs(p) ** 2) / nf))
    return np.array(res)

print(f"Sequence in time (B147): drive limited to rated per element, element time constant {TAU*1e3:.2f} ms; per focus: mean over the period / mean in its slot (dB)")
for slot in (1.9e-3, 1.0e-3, 0.83e-3, 0.5e-3):
    print(f"  slot {slot*1e3:.2f} ms (burst rate {1/(len(FOCI)*slot):.0f} Hz):")
    got = {}
    for rule in ("lone", "clip", "split", "assign"):
        r = got[rule] = seq_levels(slot, rule)
        print(f"    {rule:6s}: mean {r[:,0].min():.1f}-{r[:,0].max():.1f} dB, in slot {r[:,1].min():.1f}-{r[:,1].max():.1f} dB, share of the energy in the own slot {r[:,2].min():.2f}-{r[:,2].max():.2f}")
    print("    per focus, mean level: clipping costs " + ", ".join(f"{x:.2f}" for x in got["lone"][:, 0] - got["clip"][:, 0]) + " dB; splitting is worse than clipping by " + ", ".join(f"{x:.2f}" for x in got["clip"][:, 0] - got["split"][:, 0]) + " dB")
