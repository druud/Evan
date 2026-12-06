# Integrity scan of a cue: static magnetic field of a haptic actuator's magnet in the butt, as seen
# by a phone magnetometer swept along the cue, against Earth's field and the sensor's noise.
# Magnets as axial dipoles; distances in mm, fields in microtesla.
import math

MU0      = 4e-7 * math.pi
BR       = 1.2                      # T, remanence of sintered NdFeB, assumed
MAGNETS  = {                        # actuator: (magnet diameter mm, thickness mm), assumed
    "coin LRA, 10 mm":          (6.0, 1.0),
    "axial actuator, 10 x 32 mm": (8.0, 3.0),
    "ERM coin motor, 8 mm":     (5.0, 1.0),
}
R_CUE    = 14.75                    # mm, butt radius (29.5 mm diameter)
GAP      = (5.0, 10.0)              # mm, cue surface to the phone's sensor
EARTH    = 50.0                     # uT, Earth's field, for scale
NOISE    = 0.5                      # uT rms, phone magnetometer noise, assumed
DETECT   = 10 * NOISE               # uT, change counted as a find
DISTS    = (20.0, 30.0, 50.0, 100.0, 200.0)

def moment(d, t):                   # A m^2
    vol = math.pi * (d * 1e-3 / 2) ** 2 * t * 1e-3
    return BR * vol / MU0

def field(m, r_mm, axial=False):    # uT at distance r: on the dipole axis, or at its side
    r = r_mm * 1e-3
    return MU0 / (4 * math.pi) * m * (2.0 if axial else 1.0) / r ** 3 * 1e6

def reach(m):                       # mm at which the side field falls to DETECT
    return (MU0 / (4 * math.pi) * m / (DETECT * 1e-6)) ** (1 / 3) * 1e3

def main():
    print("Earth's field about %.0f uT; magnetometer noise %.1f uT; a find at %.0f uT"
          % (EARTH, NOISE, DETECT))
    print("%-26s %7s  %s" % ("magnet", "A m^2", "  ".join("%6.0f mm" % r for r in DISTS)))
    for name, (d, t) in MAGNETS.items():
        m = moment(d, t)
        print("%-26s %7.4f  %s" % (name, m, "  ".join("%6.1f uT" % field(m, r) for r in DISTS)))
    print("At the phone (magnet on the cue axis, sensor %.0f-%.0f mm off the surface):" % GAP)
    for name, (d, t) in MAGNETS.items():
        m = moment(d, t)
        lo, hi = (field(m, R_CUE + g) for g in reversed(GAP))
        print("  %-26s %5.0f-%5.0f uT, %4.0f-%4.0f x Earth; found up to %3.0f mm away"
              % (name, lo, hi, lo / EARTH, hi / EARTH, reach(m)))

if "__main__" == __name__:
    main()
