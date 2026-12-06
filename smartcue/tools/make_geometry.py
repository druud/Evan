# SmartCue shot geometry: how precisely the cue must be aimed to pot, how well a rangefinder in
# the butt (Basic) and a camera at eye level (headset) can check the aim, and the pace a shot
# needs. Distances in m, angles in degrees.
import math
import make_budget as b

M_CUE = b.smartcue()[1][0]

R_BALL    = 0.02625                 # m, ball radius
W_POCKET  = 0.020                   # m, object-ball centre may miss the pocket line by this, assumed
E_BALLS   = 0.93                    # ball-ball restitution, assumed
PAST      = 0.30                    # m the object ball would roll past the pocket, wanted
D1S       = (0.5, 1.0, 2.0)         # cue ball to object ball
D2S       = (0.5, 1.0, 2.0)         # object ball to pocket
CUTS      = (0.0, 30.0, 60.0)

YAW_LIMIT = 0.1                     # deg, sideways threshold of the stroke detector

# Rangefinder (pointed from the hand above the cue ball), assumed
RF_OFFSET = 0.04                    # m, hand off the cue ball's vertical
RF_RANGE  = 0.003                   # m, range error
GYRO      = (0.2, 1.0)              # deg, heading drift between measuring and the shot

# Headset camera, assumed
CAM_FOV   = 70.0                    # deg over CAM_PX pixels
CAM_PX    = 1000
CENTRE_PX = 1.0                     # px, error of a ball centre
LINE_DEG  = 0.2                     # deg, error of the cue line in the image
EYE_H     = 0.35                    # m, eyes above the ball centres in the stance
EYE_BACK  = 0.50                    # m, eyes behind the cue ball along the shot

def aim_tolerance(d1, d2, cut):     # deg of cue heading that still pots
    dphi = math.atan(W_POCKET / d2)
    return math.degrees(2 * R_BALL * math.cos(math.radians(cut)) * dphi / d1)

def rangefinder_error(d1):          # deg: hand offset seen over d1, gyro drift (low, high)
    off = math.degrees(math.atan(RF_OFFSET / d1))
    return off, tuple(math.hypot(off, g) for g in GYRO)

def point_error(r, side):           # m, error of a point at range r on the table; side: share
    px = math.radians(CENTRE_PX * CAM_FOV / CAM_PX)  # of the error across the view (1) or in
    across = r * px                                   # depth (0), depth foreshortened
    depth = across / math.sin(math.atan2(EYE_H, r))
    return math.hypot(side * across, math.sqrt(max(0.0, 1 - side ** 2)) * depth)

def headset_error(d1, d2=1.0, cut=30.0):   # deg of aim: ball centres, ghost ball, cue line
    c = math.radians(cut)
    r_cb, r_ob = EYE_BACK, EYE_BACK + d1
    r_pk = math.hypot(r_ob + d2 * math.cos(c), d2 * math.sin(c))
    cb, ob = point_error(r_cb, 1.0), point_error(r_ob, 1.0)        # across the aim line
    dphi = math.hypot(point_error(r_ob, math.cos(c)), point_error(r_pk, math.cos(c))) / d2
    ghost = math.hypot(ob, 2 * R_BALL * dphi * math.cos(c))
    return math.hypot(math.degrees(math.hypot(cb, ghost) / d1), LINE_DEG)

def ball_px(d):                     # ball diameter in pixels at distance d
    return math.degrees(2 * math.atan(R_BALL / d)) * CAM_PX / CAM_FOV

def needed_cue_speed(d1, d2, cut, m_cue):   # m/s; both balls slide, then roll
    v_ob = b.v_start(d2 + PAST)
    v_cb_contact = v_ob / (math.cos(math.radians(cut)) * (1 + E_BALLS) / 2)
    return b.v_start(d1, v_cb_contact) / b.ratio(m_cue)

def level(v_cue):                   # pace level whose band holds v_cue; 0 below level 1
    levels, _ = b.pace(M_CUE)
    for k, lv in levels.items():
        if lv[2] * b.PACE_BAND[0] <= v_cue <= lv[2] * b.PACE_BAND[1] \
                or (b.N_LEVELS == k and v_cue > lv[2]):
            return k
    return 0

def main():
    m_cue = M_CUE
    print("Aim tolerance (deg of cue heading) | needed cue speed m/s (pace level)")
    print("%-6s %-6s " % ("d1 m", "d2 m") + " ".join("%-22s" % ("cut %d deg" % c) for c in CUTS))
    for d1 in D1S:
        for d2 in D2S:
            cells = []
            for c in CUTS:
                v = needed_cue_speed(d1, d2, c, m_cue)
                cells.append("%5.2f | %4.2f (%d)" % (aim_tolerance(d1, d2, c), v, level(v)))
            print("%-6.1f %-6.1f " % (d1, d2) + " ".join("%-22s" % s for s in cells))
    print("Aim error of the check, deg:")
    print("%-6s %-26s %-28s %s" % ("d1 m", "rangefinder (offset; +gyro)",
                                    "headset (d2 1 m; cut 0/30/60)", "ball px"))
    for d1 in D1S:
        off, (lo, hi) = rangefinder_error(d1)
        hs = "/".join("%.2f" % headset_error(d1, 1.0, c) for c in CUTS)
        print("%-6.1f %4.2f; %4.2f-%4.2f%13s %-28s %.0f" % (d1, off, lo, hi, "", hs, ball_px(d1)))
    n_ok = sum(aim_tolerance(d1, d2, c) >= YAW_LIMIT for d1 in D1S for d2 in D2S for c in CUTS)
    print("Shots with a tolerance of at least %.2f deg: %d of %d"
          % (YAW_LIMIT, n_ok, len(D1S) * len(D2S) * len(CUTS)))
    d = 1.0
    print("Distance from ball size at %.1f m: %.1f %% per pixel; rangefinder %.1f %%"
          % (d, 100 / ball_px(d), 100 * RF_RANGE / d))

if "__main__" == __name__:
    main()
