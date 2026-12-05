# SmartCue shot geometry: how precisely the cue must be aimed to pot, how well a rangefinder in
# the butt (Basic) and a camera at eye level (headset) can check the aim, and the pace a shot
# needs. Distances in m, angles in degrees.
import math
import make_budget as b

R_BALL    = 0.02625                 # m, ball radius
W_POCKET  = 0.020                   # m, object-ball centre may miss the pocket line by this, assumed
E_BALLS   = 0.93                    # ball-ball restitution, assumed
PAST      = 0.30                    # m the object ball would roll past the pocket, wanted
D1S       = (0.5, 1.0, 2.0)         # cue ball to object ball
D2S       = (0.5, 1.0, 2.0)         # object ball to pocket
CUTS      = (0.0, 30.0, 60.0)

# Rangefinder (pointed from the hand above the cue ball), assumed
RF_OFFSET = 0.04                    # m, hand off the cue ball's vertical
RF_RANGE  = 0.003                   # m, range error
GYRO      = (0.2, 1.0)              # deg, heading drift between measuring and the shot

# Headset camera, assumed
CAM_FOV   = 70.0                    # deg over CAM_PX pixels
CAM_PX    = 1000
CENTRE_PX = 1.0                     # px, error of a ball centre
LINE_DEG  = 0.2                     # deg, error of the cue line in the image

def aim_tolerance(d1, d2, cut):     # deg of cue heading that still pots
    dphi = math.atan(W_POCKET / d2)
    return math.degrees(2 * R_BALL * math.cos(math.radians(cut)) * dphi / d1)

def rangefinder_error(d1):          # deg: hand offset seen over d1, gyro drift (low, high)
    off = math.degrees(math.atan(RF_OFFSET / d1))
    return off, tuple(math.hypot(off, g) for g in GYRO)

def headset_error(d1):              # deg: ball centres and cue line in one image
    px = CAM_FOV / CAM_PX
    centre = math.hypot(CENTRE_PX * px, CENTRE_PX * px)
    return math.hypot(centre, LINE_DEG)

def ball_px(d):                     # ball diameter in pixels at distance d
    return math.degrees(2 * math.atan(R_BALL / d)) * CAM_PX / CAM_FOV

def needed_cue_speed(d1, d2, cut, m_cue):   # m/s
    g = b.G_ACC
    v_ob = math.sqrt(2 * b.MU_ROLL * g * (d2 + PAST)) / b.F_ROLL
    v_cb_contact = v_ob / (math.cos(math.radians(cut)) * (1 + E_BALLS) / 2)
    v_cb0 = math.sqrt(v_cb_contact ** 2 + 2 * b.MU_ROLL * g * d1)
    ratio = (1 + b.E_TIP) * m_cue / (m_cue + b.M_BALL)
    return v_cb0 / ratio

def level(v_cue, m_cue):            # nearest pace level by cue speed
    levels, _ = b.pace(m_cue)
    return min(levels, key=lambda k: abs(levels[k][2] - v_cue))

def main():
    m_cue = b.plain()[0]
    print("Aim tolerance (deg of cue heading) | needed cue speed m/s (pace level)")
    print("%-6s %-6s " % ("d1 m", "d2 m") + " ".join("%-22s" % ("cut %d deg" % c) for c in CUTS))
    for d1 in D1S:
        for d2 in D2S:
            cells = []
            for c in CUTS:
                v = needed_cue_speed(d1, d2, c, m_cue)
                cells.append("%5.2f | %4.2f (%d)" % (aim_tolerance(d1, d2, c), v, level(v, m_cue)))
            print("%-6.1f %-6.1f " % (d1, d2) + " ".join("%-22s" % s for s in cells))
    print("Aim error of the check, deg:")
    print("%-6s %-26s %-10s %s" % ("d1 m", "rangefinder (offset; +gyro)", "headset", "ball px"))
    for d1 in D1S:
        off, (lo, hi) = rangefinder_error(d1)
        print("%-6.1f %4.2f; %4.2f-%4.2f%13s %-10.2f %.0f"
              % (d1, off, lo, hi, "", headset_error(d1), ball_px(d1)))
    d = 1.0
    print("Distance from ball size at %.1f m: %.1f %% per pixel; rangefinder %.1f %%"
          % (d, 100 / ball_px(d), 100 * RF_RANGE / d))

if "__main__" == __name__:
    main()
