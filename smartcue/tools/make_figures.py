# SmartCue paper figures: writes ../fig/*.pdf (cutaways via rsvg-convert).
# Colours: Okabe-Ito; every coloured item also carries a label.
import os
import subprocess
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle, Polygon
import make_budget as b
import make_stroke as st
import make_haptics as hp
import make_geometry as ge
import make_cost as co
import make_insole as ins
import make_scan as sc

OI = {"orange": "#E69F00", "sky": "#56B4E9", "green": "#009E73", "yellow": "#F0E442",
      "blue": "#0072B2", "red": "#D55E00", "purple": "#CC79A7", "black": "#000000"}
TEXT_DARK = {"orange": "#8a5f00", "sky": "#1f6f99", "green": "#006b4f", "blue": "#0072B2",
             "red": "#a84400", "purple": "#8f4f78", "black": "#000000"}
HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "fig")
plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "font.family": "DejaVu Sans",
                     "pdf.fonttype": 42})

def save(fig, name):
    fig.savefig(os.path.join(FIG, name), bbox_inches="tight")
    plt.close(fig)
    print("wrote fig/%s" % name)

def box(ax, x, y, w, h, text, colour, size=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", fc=colour, ec="black",
                                lw=0.6, alpha=0.9))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size)

def cue(ax, x0, y, length, butt_colour, label):
    ax.add_patch(Polygon([(x0, y - 0.09), (x0 + length, y - 0.03), (x0 + length, y + 0.03),
                          (x0, y + 0.09)], fc="#d9b98a", ec="black", lw=0.6))
    ax.add_patch(Polygon([(x0, y - 0.09), (x0 + 0.25 * length, y - 0.075),
                          (x0 + 0.25 * length, y + 0.075), (x0, y + 0.09)],
                         fc="#3b2a20", ec="black", lw=0.6))
    ax.add_patch(Rectangle((x0 + 0.04 * length, y - 0.085), 0.11 * length, 0.17, fc=butt_colour,
                           ec="black", lw=0.6))
    ax.text(x0 + 0.095 * length, y - 0.17, label, ha="center", va="top", fontsize=7)

def designs():
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.6))
    titles = ["(a) SmartCue", "(b) SmartCue Basic", "(c) Headset with a SmartCue"]
    for ax, t in zip(axs, titles):
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 3)
        ax.axis("off")
        ax.set_title(t)
    a = axs[0]
    cue(a, 0.2, 0.7, 3.4, OI["yellow"], "grip: 2 LRAs,\npressure, touch")
    box(a, 0.2, 1.5, 1.3, 0.6, "phone app:\ndiagrams", OI["sky"])
    box(a, 2.2, 1.5, 1.6, 0.6, "club: table\ndevice, rack", OI["orange"])
    a.annotate("", xy=(0.85, 1.5), xytext=(0.6, 0.85), arrowprops=dict(arrowstyle="<->", lw=0.8))
    a.text(0.1, 1.15, "BLE", fontsize=7)
    a.text(0.2, 2.5, "IMU, haptics, BLE", fontsize=7)
    a = axs[1]
    cue(a, 0.2, 0.7, 3.4, OI["yellow"], "grip: 1 LRA,\nLED ring")
    a.add_patch(Rectangle((0.0, 0.62), 0.2, 0.16, fc=OI["purple"], ec="black", lw=0.6))
    a.text(0.1, 1.0, "rangefinder\n(option)", fontsize=7, ha="left")
    a.text(0.2, 2.5, "IMU, haptics, no radio", fontsize=7)
    box(a, 1.6, 1.5, 2.2, 0.6, "pace by roll or taps;\nUSB drive with a log", "#eeeeee")
    a = axs[2]
    cue(a, 0.2, 0.7, 3.4, OI["yellow"], "SmartCue")
    a.add_patch(Circle((1.0, 2.05), 0.35, fc="#f6dcc7", ec="black", lw=0.6))
    a.add_patch(Rectangle((0.62, 2.12), 0.76, 0.1, fc=OI["blue"], ec="black", lw=0.6))
    a.add_patch(Circle((1.0, 2.17), 0.07, fc="black"))
    a.text(1.5, 2.2, "camera, IMU\nat eye level", fontsize=7)
    box(a, 2.3, 1.2, 1.5, 0.6, "phone in\npocket", OI["sky"])
    a.annotate("", xy=(2.3, 1.5), xytext=(1.3, 1.95), arrowprops=dict(arrowstyle="->", lw=0.8))
    a.text(1.75, 1.85, "Wi-Fi", fontsize=7)
    save(fig, "designs.pdf")

def cutaways():
    for svg in ("smartcue_butt", "smartcue_axial_butt", "basic_butt", "basic_rf_butt"):
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", os.path.join(FIG, svg + ".pdf"),
                        os.path.join(FIG, svg + ".svg")], check=True)
        print("wrote fig/%s.pdf" % svg)

class Quiet:                        # nominal stroke: middle of every range, no noise
    def uniform(self, a, z):
        return (a + z) / 2

    def normal(self, a, z, n):
        return np.zeros(n)

def true_accel(fault, size=None):   # axial acceleration and yaw without noise, bias, tilt or clipping
    *_, tr = st.synth(fault, 3, Quiet(), size)
    return tr["acc"], tr["yaw"]

def stroke():
    fig, axs = plt.subplots(3, 1, figsize=(7.2, 4.8), sharex=True)
    for fault, colour, ls, name in (("good", OI["blue"], "-", "good stroke"),
                                    ("decelerate", OI["red"], "--", "slowing before the ball")):
        a, yaw = true_accel(fault)
        t = np.arange(len(a)) * st.DT
        clip = st.FULL_G * st.G
        axs[0].plot(t, np.clip(a, -clip, clip), color=colour, ls=ls, lw=0.8, label=name)
        axs[1].plot(t, np.cumsum(a) * st.DT, color=colour, ls=ls, lw=0.8, label=name)
        axs[2].plot(t, yaw, color=colour, ls=ls, lw=0.8, label=name)
    for fault, colour, ls, name in (("wobble", OI["orange"], ":", "sideways in the delivery"),
                                    ("off line", OI["purple"], "-.", "off the line in the backswing")):
        _, yaw = true_accel(fault)
        t = np.arange(len(yaw)) * st.DT
        axs[2].plot(t, yaw, color=colour, ls=ls, lw=1.2, label=name)
    axs[2].axhline(st.YAW_MAX, color="grey", lw=0.6)
    axs[2].text(4.45, st.YAW_MAX + 0.015, "threshold 0.1 deg", fontsize=7)
    a, _ = true_accel("good")
    t_imp = np.argmin(a) * st.DT
    edges = [0.0, st.T_ADDR]
    edges.append(edges[-1] + st.FEATHER_N / st.FEATHER_F)
    edges.append(edges[-1] + st.T_STILL)
    edges.append(edges[-1] + np.mean(st.T_BACK))
    edges.append(edges[-1] + np.mean(st.T_PAUSE))
    edges += [t_imp, t_imp + 0.9]
    names = ["address", "feathering", "", "backswing", "pause", "delivery", "follow-through"]
    for ax in axs:
        for e in edges[1:-1]:
            ax.axvline(e, color="grey", lw=0.4, ls=":")
    for k, s in enumerate(names):
        if s:
            axs[0].text((edges[k] + edges[k + 1]) / 2, 1.04, s, fontsize=6.5, ha="center",
                        va="bottom", transform=axs[0].get_xaxis_transform())
    axs[0].set_ylabel("axial accel.\nm/s$^2$")
    axs[1].set_ylabel("axial speed\nm/s")
    axs[2].set_ylabel("yaw deg")
    axs[2].set_xlabel("time s (pace level 3)")
    axs[0].text(t_imp + 0.05, -250, "impact, clipped\nat 32 g", fontsize=7)
    for ax in axs:
        ax.legend(fontsize=7, loc="upper left")
        ax.grid(alpha=0.3)
    save(fig, "stroke.pdf")

def sweep():
    seeds = 4
    fig, axs = plt.subplots(2, 3, figsize=(7.2, 4.0))
    for ax, (fault, (sizes, unit, thr, good)) in zip(axs.flat, st.SWEEP.items()):
        rates = st.sweep_rates(fault, sizes, seeds)
        zs = list(rates)
        if "pace" == fault:
            for name, colour, mk in (("soft", OI["sky"], "o"), ("hard", OI["red"], "s")):
                ax.plot(zs, [100 * np.mean([name == g for g in rates[z] if "-" != g]) for z in zs],
                        color=colour, marker=mk, ms=1.5, lw=0.8, label=name)
            ax.axvline(st.PACE_BAND[0], color="grey", lw=0.6)
            ax.axvline(st.PACE_BAND[1], color="grey", lw=0.6)
            ax.legend(fontsize=7)
        else:
            ax.plot(zs, [100 * np.mean(rates[z]) for z in zs], color=OI["blue"], marker="o",
                    ms=1.5, lw=0.8)
            ax.axvline(thr, color="grey", lw=0.6)
        ax.axvline(good, color=OI["green"], lw=0.8, ls="--")
        ax.set_title(fault)
        ax.set_xlabel(unit)
        ax.set_ylim(-5, 105)
        ax.grid(alpha=0.3)
    axs[0, 0].set_ylabel("% named")
    axs[1, 0].set_ylabel("% named")
    fig.tight_layout()
    save(fig, "sweep.pdf")

def haptics():
    pats = hp.patterns("two coin")
    names = ["ready", "deliver", "good", "wobble", "no pause", "decelerate", "raised",
             "pace hard", "pace soft", "pace right", "hand back", "roll", "pace rhythm 3"]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for k, name in enumerate(names):
        steps = hp.render(pats[name], "two coin")
        t = np.arange(len(steps)) * hp.STEP
        y = len(names) - k
        ax.fill_between(t, y, y + 0.4 * steps[:, 0], step="post", color=OI["red"], lw=0)
        ax.fill_between(t, y, y - 0.4 * steps[:, 1], step="post", color=OI["blue"], lw=0)
        ax.text(-30, y, name, ha="right", va="center", fontsize=7.5)
    ax.text(1000, len(names) - 0.2, "up: rear LRA", color=TEXT_DARK["red"], fontsize=7.5)
    ax.text(1000, len(names) - 0.8, "down: front LRA", color=TEXT_DARK["blue"], fontsize=7.5)
    ax.set_xlim(0, 1500)
    ax.set_ylim(0.3, len(names) + 0.6)
    ax.set_yticks([])
    ax.set_xlabel("ms")
    ax.grid(axis="x", alpha=0.3)
    save(fig, "haptics.pdf")

def pace():
    levels, ratio = b.pace(b.smartcue()[1][0])
    ks = list(levels)
    fig, ax = plt.subplots(figsize=(4.6, 2.6))
    ax.plot(ks, [levels[k][2] for k in ks], color=OI["blue"], marker="o",
            label="cue at impact m/s, band \"right\"")
    ax.plot(ks, [levels[k][1] for k in ks], color=OI["green"], marker="s",
            label="cue ball m/s")
    ax2 = ax.twinx()
    ax2.plot(ks, [levels[k][3] for k in ks], color=OI["orange"], marker="^", ls="--",
             label="backswing mm")
    ax.set_xlabel("pace level")
    ax.set_ylabel("m/s")
    ax.set_ylim(0, 3.6)
    ax2.set_ylim(0, 360)
    ax2.set_ylabel("backswing mm")
    for k in ks:
        ax.fill_between([k - 0.12, k + 0.12], levels[k][2] * b.PACE_BAND[0],
                        levels[k][2] * b.PACE_BAND[1], color=OI["blue"], alpha=0.18, lw=0)
        ax.text(k + 0.14, levels[k][2] * b.PACE_BAND[0] - 0.05,
                "%.0f m" % levels[k][0] + ("+" if b.N_LEVELS == k else ""), fontsize=7,
                ha="left", va="top", color=TEXT_DARK["green"])
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=7, loc="upper left")
    ax.grid(alpha=0.3)
    save(fig, "pace.pdf")

def geometry_sketch():
    fig, ax = plt.subplots(figsize=(6.0, 3.0))
    ax.set_aspect("equal")
    ax.axis("off")
    cb = np.array([0.0, 0.0])
    ob = np.array([1.2, 0.3])
    pk = np.array([2.0, 1.05])
    u = (pk - ob) / np.linalg.norm(pk - ob)
    gb = ob - 2 * 0.06 * u
    ax.add_patch(Rectangle((-0.45, -0.35), 2.55, 1.5, fc="#e6f2ea", ec="black", lw=0.6))
    ax.add_patch(Circle(pk, 0.09, fc="black"))
    ax.text(pk[0] - 0.13, pk[1], "pocket", ha="right", va="center", fontsize=7.5)
    ax.plot([ob[0], pk[0]], [ob[1], pk[1]], color="black", lw=0.6, ls=":")
    ax.plot([cb[0], gb[0]], [cb[1], gb[1]], color=OI["blue"], lw=1.2)
    ax.plot([-0.4, cb[0] - 0.07], [-0.1, cb[1] - 0.017], color="#3b2a20", lw=2.5)
    ax.add_patch(Circle(cb, 0.06, fc="white", ec="black", lw=0.8))
    ax.add_patch(Circle(ob, 0.06, fc=OI["red"], ec="black", lw=0.8))
    ax.add_patch(Circle(gb, 0.06, fc="none", ec="black", ls="--", lw=0.8))
    ax.text(cb[0], cb[1] - 0.1, "cue ball", ha="center", va="top", fontsize=7.5)
    ax.text(-0.4, -0.16, "cue", va="top", fontsize=7.5)
    ax.text(ob[0] + 0.09, ob[1] - 0.05, "object ball", va="top", fontsize=7.5,
            color=TEXT_DARK["red"])
    ax.text(gb[0] - 0.08, gb[1] + 0.05, "ghost ball", ha="right", va="bottom", fontsize=7.5)
    ax.text(0.55, 0.06, "aim line, d1", ha="center", va="top", fontsize=7.5,
            color=TEXT_DARK["blue"])
    ax.text(1.66, 0.62, "d2", fontsize=8)
    ax.text(2.25, 0.5, "cut angle: between the aim line and d2\n"
            "rangefinder (Basic): measures d1\n"
            "headset: sees balls, pocket and cue\nfrom eye level", fontsize=7, va="center")
    save(fig, "geometry_sketch.pdf")

def geometry():
    d1s = np.linspace(0.3, 2.5, 60)
    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    for d2, cut, colour, ls in ((0.5, 0, OI["green"], "-"), (1.0, 30, OI["blue"], "--"),
                                (2.0, 60, OI["red"], ":")):
        ax.plot(d1s, [ge.aim_tolerance(d, d2, cut) for d in d1s], color=colour, ls=ls,
                label="pot tolerance, d2 %.1f m, cut %d deg" % (d2, cut))
    ax.plot(d1s, [ge.rangefinder_error(d)[1][0] for d in d1s], color=OI["purple"], lw=1.6,
            label="rangefinder aim error")
    ax.plot(d1s, [ge.headset_error(d) for d in d1s], color=OI["orange"], lw=1.6, ls="-.",
            label="headset aim error")
    ax.axhline(st.YAW_MAX, color="grey", lw=0.6)
    ax.text(2.0, st.YAW_MAX * 1.15, "sideways threshold", fontsize=7)
    ax.set_yscale("log")
    ax.set_xlabel("cue ball to object ball d1, m")
    ax.set_ylabel("deg of cue heading")
    ax.legend(fontsize=6.5, loc="upper right")
    ax.grid(alpha=0.3, which="both")
    save(fig, "geometry.pdf")

def battery_cost():
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 0.9 + 0.2 * max(len(b.VARIANTS), len(co.BOM))))
    names = list(b.VARIANTS)
    y = np.arange(len(names))
    for k, (mode, colour, hatch) in enumerate((("Learn", OI["blue"], ""),
                                               ("Practice", OI["sky"], "//"))):
        h = [b.battery(n)[mode][1] for n in names]
        axs[0].barh(y + 0.38 * k - 0.19, h, 0.36, color=colour, hatch=hatch, ec="black",
                    lw=0.4, label=mode)
    axs[0].set_yticks(y)
    axs[0].set_yticklabels(names, fontsize=7.5)
    axs[0].invert_yaxis()
    axs[0].set_xlabel("hours of practice per charge")
    axs[0].legend(fontsize=7)
    axs[0].grid(axis="x", alpha=0.3)
    names = list(co.BOM)
    y = np.arange(len(names))
    axs[1].barh(y - 0.19, [co.total(co.BOM[n], 0)[0] for n in names], 0.36,
                color=OI["orange"], ec="black", lw=0.4, label="one unit")
    axs[1].barh(y + 0.19, [co.total(co.BOM[n], 1)[0] for n in names], 0.36,
                color=OI["green"], hatch="//", ec="black", lw=0.4, label="per unit at 1000")
    axs[1].set_yticks(y)
    axs[1].set_yticklabels(names, fontsize=7.5)
    axs[1].invert_yaxis()
    axs[1].set_xlabel("parts cost $, without the cue blank")
    axs[1].legend(fontsize=7)
    axs[1].grid(axis="x", alpha=0.3)
    fig.tight_layout()
    save(fig, "battery_cost.pdf")

def club():
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.2, 3.6)
    ax.axis("off")
    ax.plot([0.75, 8.55], [0.75, 0.75], color="grey", lw=0.8)
    for k in range(3):
        x = 0.3 + 2.6 * k
        ax.add_patch(Rectangle((x, 1.5), 2.0, 1.0, fc="#e6f2ea", ec="black", lw=0.6))
        ax.text(x + 1.0, 2.0, "table %d" % (k + 1), ha="center", va="center", fontsize=8)
        box(ax, x, 2.75, 0.9, 0.5, "table\ndevice", OI["sky"], 7)
        box(ax, x + 1.1, 2.75, 0.9, 0.5, "cue rack\n%d" % (k + 1), OI["yellow"], 7)
        ax.plot([x + 0.45, x + 0.45], [0.75, 1.5], color="grey", lw=0.8)
        ax.plot([x + 0.45, x + 0.45], [2.5, 2.75], color="grey", lw=0.8)
        ax.text(x + 0.55, 1.15, "BLE: cues of rack %d" % (k + 1), fontsize=6.5, va="center")
    ax.plot([8.55, 8.55], [0.75, 0.6], color="grey", lw=0.8)
    box(ax, 8.0, 0.05, 1.8, 0.55, "club server:\ncoach view, progress", OI["orange"], 7)
    ax.text(5.2, 0.62, "Wi-Fi", fontsize=7, va="top")
    ax.text(0.3, 0.3, "Players log in by QR on the table device.\n"
            "In the rack the cues charge and sync over Wi-Fi.", fontsize=7, va="center")
    save(fig, "club.pdf")

def insole():
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={"width_ratios": [1, 1.5]})
    a = axs[0]
    a.set_aspect("equal")
    a.axis("off")
    t = np.linspace(0, 2 * np.pi, 200)
    a.fill(0.42 * np.cos(t) * (1 + 0.15 * np.sin(t)), 1.35 * np.sin(t), fc="#eeeeee", ec="black",
           lw=0.6)
    zones = [("heel", 0.0, -0.95, -0.95), ("ball, inner", 0.17, 0.55, 0.62),
             ("ball, outer", -0.2, 0.42, 0.3), ("toe", 0.14, 1.05, 1.1)]   # medial side right
    for name, x, y, ly in zones:
        a.add_patch(Circle((x, y), 0.12, fc=OI["orange"], ec="black", lw=0.5))
        a.text(0.62, ly, name, fontsize=7, va="center")
        a.plot([x + 0.12, 0.6], [y, ly], color="grey", lw=0.4)
    a.add_patch(Rectangle((0.08, -0.15), 0.2, 0.2, fc=OI["red"], ec="black", lw=0.5))
    a.text(0.62, -0.05, "LRA under the arch", fontsize=7, va="center", color=TEXT_DARK["red"])
    a.plot([0.28, 0.6], [-0.05, -0.05], color="grey", lw=0.4)
    a.add_patch(Rectangle((-0.58, -1.45), 0.25, 0.35, fc=OI["yellow"], ec="black", lw=0.5))
    a.text(-0.6, -1.52, "pod, outside of the heel counter", fontsize=7, va="top")
    a.set_xlim(-0.65, 2.0)
    a.set_ylim(-1.8, 1.5)
    a.set_title("(a) left insole, from above")
    a = axs[1]
    rises = np.linspace(0.0, 0.2, 50)
    fast = [100 * ins.COVER * ins.load_change(r, ins.RISE_T[0], ins.COM_SHARE[1]) for r in rises]
    slow = [100 * ins.COVER * ins.load_change(r, ins.RISE_T[1], ins.COM_SHARE[0]) for r in rises]
    a.fill_between(100 * rises, slow, fast, color=OI["blue"], alpha=0.3, lw=0,
                   label="change on the four zones")
    a.plot(100 * rises, fast, color=OI["blue"], lw=0.8)
    a.plot(100 * rises, slow, color=OI["blue"], lw=0.8)
    noise = 100 * ins.NOISE * ins.FS_ZONE * np.sqrt(2 * len(ins.ZONES)) / (ins.M_BODY * ins.G) \
        / np.sqrt(ins.WIN_N)
    a.axhspan(0, noise, color=OI["sky"], alpha=0.35, lw=0, label="noise, 1 sigma")
    a.axhline(100 * ins.STAY_MAX, color="grey", lw=0.8)
    a.text(1, 100 * ins.STAY_MAX + 0.4, "threshold %.1f %%" % (100 * ins.STAY_MAX), fontsize=7)
    a.set_xlabel("head rises, cm, in %.1f-%.1f s" % ins.RISE_T)
    a.set_ylabel("% of body weight")
    a.set_title("(b) getting up on the shot")
    a.legend(fontsize=7, loc="upper left")
    a.grid(alpha=0.3)
    fig.tight_layout()
    save(fig, "insole.pdf")

def places():
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0))
    a = axs[0]
    a.set_aspect("equal")
    a.axis("off")
    a.add_patch(Circle((0, 0), 1.0, fc="#eeeeee", ec="black", lw=0.6))
    a.add_patch(Circle((0, 0), 16 / 28, fc="white", ec="black", lw=0.5))
    a.text(0, 0, "bore:\nboard,\nrear and\nfront LRA", fontsize=6.5, ha="center", va="center")
    for name, ang in (("top", 90), ("right", 0), ("bottom", 270), ("left", 180)):
        th = np.radians(np.linspace(ang - 22, ang + 22, 30))
        a.fill(np.concatenate([1.0 * np.cos(th), 1.12 * np.cos(th[::-1])]),
               np.concatenate([1.0 * np.sin(th), 1.12 * np.sin(th[::-1])]),
               fc=OI["orange"], ec="black", lw=0.5)
        r = 1.32
        a.text(r * np.cos(np.radians(ang)), r * np.sin(np.radians(ang)), name, fontsize=7.5,
               ha="center", va="center")
    th = np.radians(np.linspace(60, 30, 20))
    a.annotate("", xy=(1.55 * np.cos(th[-1]), 1.55 * np.sin(th[-1])),
               xytext=(1.55 * np.cos(th[0]), 1.55 * np.sin(th[0])),
               arrowprops=dict(arrowstyle="->", color=TEXT_DARK["blue"], lw=0.9,
                               connectionstyle="arc3,rad=-0.3"))
    a.text(1.25, 1.35, "roll: around", fontsize=7, color=TEXT_DARK["blue"])
    a.text(0, -1.75, "piezo patches under the sleeve", fontsize=7, ha="center",
           color=TEXT_DARK["orange"])
    a.set_xlim(-1.9, 2.1)
    a.set_ylim(-1.95, 1.75)
    a.set_title("(a) butt, seen from its end")
    a = axs[1]
    a.set_aspect("equal")
    a.axis("off")
    t = np.linspace(0, 2 * np.pi, 200)
    a.fill(0.42 * np.cos(t) * (1 + 0.15 * np.sin(t)), 1.35 * np.sin(t), fc="#eeeeee", ec="black",
           lw=0.6)
    spots = [("big toe", 0.2, 1.08, 1.25), ("toes 2-4", -0.05, 1.12, 0.95),
             ("little toe", -0.27, 0.95, 0.65), ("arch, LRA", 0.18, -0.05, 0.0),
             ("heel", 0.0, -1.05, -0.75)]   # left foot, medial side right
    for name, x, y, ly in spots:
        a.add_patch(Circle((x, y), 0.1, fc=OI["red"], ec="black", lw=0.5))
        a.text(0.65, ly, name, fontsize=7, va="center", color=TEXT_DARK["red"])
        a.plot([x + 0.1, 0.63], [y, ly], color="grey", lw=0.4)
    a.add_patch(Rectangle((-0.2, -0.85), 0.4, 0.45, fc=OI["yellow"], ec="black", lw=0.5))
    a.text(0.65, -1.2, "heel shell: battery, board\n(inlay sole, B205)", fontsize=7, va="center")
    a.plot([0.2, 0.63], [-0.62, -1.15], color="grey", lw=0.4)
    a.set_xlim(-0.65, 2.3)
    a.set_ylim(-1.6, 1.5)
    a.set_title("(b) left foot, five places")
    fig.tight_layout()
    save(fig, "places.pdf")

def scan():
    r = np.linspace(15, 250, 200)
    fig, ax = plt.subplots(figsize=(5.6, 2.9))
    styles = [(OI["red"], "-"), (OI["blue"], "--"), (OI["green"], ":")]
    for (name, (d, t)), (c, ls) in zip(sc.MAGNETS.items(), styles):
        m = sc.moment(d, t)
        ax.plot(r, [sc.field(m, x) for x in r], color=c, ls=ls, label=name)
    ax.axhline(sc.EARTH, color="grey", lw=0.8)
    ax.text(160, sc.EARTH * 1.15, "Earth's field", fontsize=7)
    ax.axhline(sc.DETECT, color="black", lw=0.8, ls="-.")
    ax.text(160, sc.DETECT * 1.15, "a find (10 x noise)", fontsize=7)
    ax.axvspan(sc.R_CUE + sc.GAP[0], sc.R_CUE + sc.GAP[1], color=OI["yellow"], alpha=0.5, lw=0)
    ax.text(sc.R_CUE + sc.GAP[1] + 2, 3000, "phone on\nthe butt", fontsize=7, va="top")
    ax.set_yscale("log")
    ax.set_xlabel("distance from the magnet, mm")
    ax.set_ylabel("field, uT")
    ax.legend(fontsize=7, loc="lower left")
    ax.grid(alpha=0.3, which="both")
    save(fig, "scan.pdf")

def main():
    os.makedirs(FIG, exist_ok=True)
    designs()
    cutaways()
    stroke()
    sweep()
    haptics()
    pace()
    geometry_sketch()
    geometry()
    battery_cost()
    club()
    insole()
    places()
    scan()

if "__main__" == __name__:
    main()
