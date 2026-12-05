# SmartCue butt cutaway: longitudinal section to scale, from the numbers of make_budget.py.
# Writes one SVG per drawn variant into ../fig/.
import os
import make_budget as b

S      = 4.0                        # px per mm
X_END  = 420.0                      # mm drawn from the butt end
MARGIN = 40.0
Y0     = 300.0                      # px, cue axis
W      = 2 * MARGIN + (X_END + 60.0) * S
H      = 560.0
FONT   = "font-family='Helvetica, Arial, sans-serif'"

C_EBONY  = "#3b2a20"
C_ASH    = "#d9b98a"
C_BORE   = "#f1f1f1"
C_SLEEVE = "#F0E442"                # Okabe-Ito yellow
C_FLEX   = "#E69F00"                # Okabe-Ito orange
C_BRASS  = "#c9a227"
C_LINE   = "#333333"
C_TEXT   = "#111111"
KINDS = [                           # keyword in the part name: (colour, drawn diameter mm)
    ("cap",         ("#999999", 22.0)),
    ("cell",        ("#009E73", 14.0)),    # Okabe-Ito bluish green
    ("PCB",         ("#0072B2", 12.0)),    # Okabe-Ito blue
    ("axial",       ("#D55E00", 10.0)),    # Okabe-Ito vermillion
    ("LRA",         ("#D55E00", 12.0)),
    ("rangefinder", ("#CC79A7", 25.0)),    # Okabe-Ito reddish purple
    ("slug",        (C_BRASS, 16.0)),
]
DRAWN = {"Plain cue": None,
         "SmartCue": "smartcue_butt.svg",
         "SmartCue, axial LRA": "smartcue_axial_butt.svg",
         "Basic": "basic_butt.svg",
         "Basic + rangefinder": "basic_rf_butt.svg"}
LABEL_W  = 66.0                     # mm of drawing per label
Y_ABOVE = Y0 - 140.0
Y_BELOW = Y0 + 150.0

X0 = -60.0                          # mm drawn behind the butt end, for an extension

def px(x):
    return MARGIN + (x - X0) * S

def radius(x):
    return b.diameter(x) / 2 * S

def outline(x0, x1, inset=0.0, n=60):   # polygon points of the cue surface between x0 and x1
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    top = ["%.1f,%.1f" % (px(x), Y0 - radius(x) + inset * S) for x in xs]
    bot = ["%.1f,%.1f" % (px(x), Y0 + radius(x) - inset * S) for x in reversed(xs)]
    return " ".join(top + bot)

def text(x, y, s, size=13, anchor="start", weight="normal"):
    return ("<text x='%.1f' y='%.1f' %s font-size='%d' fill='%s' text-anchor='%s' "
            "font-weight='%s'>%s</text>" % (x, y, FONT, size, C_TEXT, anchor, weight, s))

def line(x0, y0, x1, y1, width=1.0, dash=""):
    d = " stroke-dasharray='%s'" % dash if dash else ""
    return ("<line x1='%.1f' y1='%.1f' x2='%.1f' y2='%.1f' stroke='%s' stroke-width='%.1f'%s/>"
            % (x0, y0, x1, y1, C_LINE, width, d))

def rect(x0, x1, d, color):         # part centred on the axis, x in mm, d in mm
    return ("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' fill='%s' stroke='%s' "
            "stroke-width='0.8'/>" % (px(x0), Y0 - d / 2 * S, (x1 - x0) * S, d * S, color,
                                      C_LINE))

def dimension(x0, x1, y, s):        # horizontal dimension line with end ticks and label
    out = [line(px(x0), y, px(x1), y), line(px(x0), y - 5, px(x0), y + 5),
           line(px(x1), y - 5, px(x1), y + 5)]
    out.append(text((px(x0) + px(x1)) / 2, y - 6, s, 12, "middle"))
    return out

def kind(name):
    return next((v for k, v in KINDS if k in name), None)

def labels(parts):                  # part name: (label x mm, side), spread left to right
    out = {}
    last = {"above": -1e9, "below": -1e9}
    for k, p in enumerate(sorted(parts, key=lambda p: (p[2] + p[3]) / 2)):
        side = "above" if 0 == k % 2 else "below"
        lx = max(0.0, (p[2] + p[3]) / 2 - 20.0, last[side] + LABEL_W)
        last[side] = lx
        out[p[0]] = (lx, side)
    return out

def draw(name, path):
    parts, (m_s, mx_s), _ = b.build(name)
    m_p, mx_p = b.plain()
    bal_p = mx_p / m_p
    bal_s = mx_s / m_s
    lab = labels(parts)
    flex = any("flex" in p[0] for p in parts)
    out = ["<svg xmlns='http://www.w3.org/2000/svg' width='%d' height='%d' "
           "viewBox='0 0 %d %d'>" % (W, H, W, H),
           "<rect width='100%' height='100%' fill='#ffffff'/>",
           text(MARGIN, 34, "%s butt: longitudinal section, to scale" % name, 18, weight="bold"),
           text(MARGIN, 56, "Positions in mm from the butt end; %d g, balance %d mm "
                "(plain cue %d g, %d mm). From make_budget.py."
                % (round(m_s * 1e3), round(bal_s), round(m_p * 1e3), round(bal_p)), 13)]
    out.append("<polygon points='%s' fill='%s'/>" % (outline(0.0, b.X_JOINT), C_EBONY))
    out.append("<polygon points='%s' fill='%s'/>" % (outline(b.X_JOINT, X_END), C_ASH))
    x0, x1 = b.SLEEVE
    n = 40
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for sign in (-1, 1):
        outer = ["%.1f,%.1f" % (px(x), Y0 + sign * radius(x)) for x in xs]
        inner = ["%.1f,%.1f" % (px(x), Y0 + sign * (radius(x) - b.T_SLEEVE * S))
                 for x in reversed(xs)]
        out.append("<polygon points='%s' fill='%s'/>" % (" ".join(outer + inner), C_SLEEVE))
    out.append("<polyline points='%s' fill='none' stroke='#000000' stroke-width='3'/>"
               % " ".join("%.1f,%.1f" % (px(x), Y0 - radius(x)) for x in xs))
    f0, f1 = b.HAND_BAND
    for sign in ((-1, 1) if flex else ()):
        fx = [f0 + (f1 - f0) * i / n for i in range(n + 1)]
        out.append("<polyline points='%s' fill='none' stroke='%s' stroke-width='2'/>"
                   % (" ".join("%.1f,%.1f" % (px(x), Y0 + sign * (radius(x) - b.T_SLEEVE * S
                                                                 - 1.0)) for x in fx), C_FLEX))
    out.append(rect(b.BORE_X0, b.BORE_X0 + b.BORE_L, b.BORE_D, C_BORE))
    collar = 6.0
    out.append(rect(b.X_JOINT - collar, b.X_JOINT + collar, b.D_JOINT, C_BRASS))
    for pn, _, a, z in parts:
        if kind(pn):
            out.append(rect(a, z, kind(pn)[1], kind(pn)[0]))
    out.append(line(px(0.0), Y0, px(X_END), Y0, 0.6, "6,4"))
    for pn, mass, a, z in parts:
        lx, side = lab[pn]
        xc = px((a + z) / 2)
        ly = Y_ABOVE if "above" == side else Y_BELOW
        if kind(pn):
            yp = Y0 + (-1 if "above" == side else 1) * kind(pn)[1] / 2 * S
        else:
            yp = Y0 + (-1 if "above" == side else 1) * (radius((a + z) / 2) - 2 * S)
        ty = ly - 8 if "above" == side else ly + 18
        out.append(line(xc, yp, px(lx) + 4, ly, 0.8))
        out.append(line(px(lx), ly, px(lx) + 190, ly, 0.8))
        ty2 = ty + (16 if "below" == side else -16)
        out.append(text(px(lx), ty if "below" == side else ty2, pn, 13))
        out.append(text(px(lx), ty2 if "below" == side else ty,
                        "%d g, %d-%d mm" % (round(mass * 1e3), a, z), 12))
    out += dimension(f0, f1, Y0 - 95, "hand band %d-%d mm" % (f0, f1))
    out += dimension(x0, x1, Y0 - 68, "sleeve %d-%d mm, %.0f mm flush, black top line"
                     % (x0, x1, b.T_SLEEVE))
    z = b.BORE_X0 + b.BORE_L
    out += dimension(b.BORE_X0, z, Y0 + 85, "bore %d mm diameter, %d-%d mm"
                     % (b.BORE_D, b.BORE_X0, z))
    out.append(text(px(b.X_JOINT), Y0 - radius(b.X_JOINT) - 10, "joint %d mm" % b.X_JOINT, 12,
                    "middle"))
    out.append(text(px(X_END) - 4, Y0 - radius(X_END) - 10, "shaft (ash)", 12, "end"))
    tri = 10.0
    for bal, s, dy in ((bal_s, "balance %d" % round(bal_s), 0.0),
                       (bal_p, "plain %d" % round(bal_p), 22.0)):
        yb = Y0 + radius(bal) + 6 + dy
        out.append("<polygon points='%.1f,%.1f %.1f,%.1f %.1f,%.1f' fill='%s'/>"
                   % (px(bal), yb, px(bal) - tri / 2, yb + tri, px(bal) + tri / 2, yb + tri,
                      C_LINE if 0.0 == dy else "#9e9e9e"))
        out.append(text(px(bal) + 8, yb + tri, s, 12))
    wall_end = (b.D_BUTT - b.BORE_D) / 2
    wall_min = (b.diameter(x1) - 2 * b.T_SLEEVE - b.BORE_D) / 2
    out.append(text(px(b.BORE_X0), Y0 + 125, "wall %.1f mm at the butt end, %.1f mm under the "
                    "sleeve at %d mm" % (wall_end, wall_min, x1), 12))
    for mm in range(0, int(X_END) + 1, 50):
        out.append(line(px(mm), H - 40, px(mm), H - 32))
        out.append(text(px(mm), H - 16, "%d" % mm, 11, "middle"))
    out.append(line(px(0.0), H - 36, px(X_END), H - 36))
    out.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")
    print("wrote %s" % path)

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    for name, fn in DRAWN.items():
        if fn:
            draw(name, os.path.join(here, "..", "fig", fn))

if "__main__" == __name__:
    main()
