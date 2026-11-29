# Generates wheel-motor.html (published page) from template.html.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
CX, CY = 430, 380
def X(x): return CX + x
def Y(r): return CY - r
def R(x0, x1, r0, r1, cls, extra=""):
    return f'<rect x="{X(x0)}" y="{Y(r1)}" width="{x1-x0}" height="{r1-r0}" class="{cls}"{extra}/>'

half = []
# car's rear hub carrier (not ours) -- moved ~26 mm outboard: brake no longer between hub carrier and motor
half.append(R(-152, -126, 0, 150, "p-knuckle"))
half.append(R(-152, -126, 0, 150, "p-hatch"))
# hub-carrier adapter
half.append(R(-126, -112, 0, 120, "p-static"))
# spindle tube (hollow)
half.append(R(-112, 86, 38, 60, "p-static"))
# spider
half.append(R(-8, 8, 60, 108, "p-static"))
# stator rows
half.append(R(-72, -3, 108, 165, "p-stator"))
half.append(R(3, 72, 108, 165, "p-stator"))
for (a, b) in ((-66, -9), (9, 66)):
    half.append(R(a, b, 128, 160, "p-copper"))
half.append(R(-82, -72, 130, 158, "p-copper"))
half.append(R(72, 82, 130, 158, "p-copper"))
half.append(R(-3, 3, 130, 158, "p-copper"))
half.append(R(-66, 66, 112, 120, "p-cool"))
# gap stop rings
half.append(R(-79, -73, 160, 166, "p-stop"))
half.append(R(73, 79, 160, 166, "p-stop"))
# magnets
half.append(R(-72, -3, 167, 176, "p-magnet"))
half.append(R(3, 72, 167, 176, "p-magnet"))
# rotor can: drum + outboard face (one piece); inboard cover bolted on (split joint)
half.append(R(-84, 92, 176, 188, "p-rot"))
half.append(R(84, 92, 75, 188, "p-rot"))
half.append(R(68, 92, 75, 86, "p-rot"))
half.append(R(-92, -84, 75, 188, "p-rot"))
half.append(R(-98, -74, 75, 86, "p-rot"))
half.append(R(-97, -79, 180, 185, "p-bolt"))
# enclosed disc brake cassette inside stator bore
# rotating basket on inboard cover; lined discs keyed to it
half.append(R(-84, -42, 100, 104, "p-rot"))
for (a, b) in ((-78, -73), (-69, -64), (-60, -55), (-51, -46)):
    half.append(R(a, b, 72, 100, "p-ring"))
    half.append(R(a, a + 1, 72, 100, "p-pad"))
    half.append(R(b - 1, b, 72, 100, "p-pad"))
# static carrier, end plate, cooled static plates, annular piston, backing plate
half.append(R(-82, -36, 60, 66, "p-static"))
half.append(R(-82, -78, 66, 96, "p-static"))
for (a, b) in ((-73, -69), (-64, -60), (-55, -51), (-46, -42)):
    half.append(R(a, b, 66, 96, "p-static"))
    half.append(R(a + 1, b - 1, 70, 92, "p-cool"))
half.append(R(-42, -36, 70, 96, "p-caliper"))
half.append(R(-36, -30, 60, 100, "p-static"))
half.append(R(-35, -31, 66, 94, "p-cool"))
# bearings
for (a, b) in ((-96, -78), (70, 88)):
    half.append(R(a, b, 60, 75, "p-bearing"))
    for i in range(3):
        cx = X(a) + 3 + i * (b - a - 6) / 2
        half.append(f'<circle cx="{cx:.1f}" cy="{Y(67.5)}" r="3.6" class="p-ball"/>')
# rim: barrel, flanges, centre disc, bolt
half.append(R(-89, 89, 190, 203, "p-rim"))
half.append(f'<path d="M{X(-89)} {Y(190)} L{X(-89)} {Y(203)} Q{X(-92)} {Y(214)} {X(-99)} {Y(222)} L{X(-95)} {Y(190)} Z" class="p-rim"/>')
half.append(f'<path d="M{X(89)} {Y(190)} L{X(89)} {Y(203)} Q{X(92)} {Y(214)} {X(99)} {Y(222)} L{X(95)} {Y(190)} Z" class="p-rim"/>')
half.append(R(92, 102, 150, 190, "p-rim"))
half.append(R(80, 108, 158, 164, "p-bolt"))
# tyre (rubber shell) 225/60 R16
outer = (f'M{X(-89)} {Y(203)} C{X(-104)} {Y(240)} {X(-118)} {Y(270)} {X(-114)} {Y(300)} '
         f'C{X(-112)} {Y(326)} {X(-100)} {Y(338)} {X(-80)} {Y(338)} L{X(80)} {Y(338)} '
         f'C{X(100)} {Y(338)} {X(112)} {Y(326)} {X(114)} {Y(300)} C{X(118)} {Y(270)} {X(104)} {Y(240)} {X(89)} {Y(203)} '
         f'L{X(77)} {Y(207)} C{X(92)} {Y(240)} {X(102)} {Y(272)} {X(100)} {Y(298)} '
         f'C{X(98)} {Y(316)} {X(90)} {Y(323)} {X(72)} {Y(323)} L{X(-72)} {Y(323)} '
         f'C{X(-90)} {Y(323)} {X(-98)} {Y(316)} {X(-100)} {Y(298)} C{X(-102)} {Y(272)} {X(-92)} {Y(240)} {X(-77)} {Y(207)} Z')
half.append(f'<path d="{outer}" class="p-tyre"/>')
for i in range(-70, 71, 20):
    half.append(f'<rect x="{X(i)-4}" y="{Y(338)}" width="8" height="6" class="p-groove"/>')
# cables + coolant through hollow spindle
half.append(f'<polyline points="{X(-175)},{Y(18)} {X(-6)},{Y(18)} {X(-6)},{Y(124)}" class="p-cable"/>')
half.append(f'<polyline points="{X(-175)},{Y(28)} {X(4)},{Y(28)} {X(4)},{Y(114)}" class="p-coolline"/>')

half_svg = "\n".join(half)

labels_right = [
  ((60, 330), 58,  "Tyre 225/60 R16", "taller sidewall for comfort"),
  ((97, 214), 104, "Rim", "car's own rim, bolts to the rotor"),
  ((92, 182), 150, "Rotor carrier", "turns with the wheel"),
  ((40, 172), 192, "Magnets", "two rows, on the inside of the rotor"),
  ((30, 166), 234, "Air gap", "1–2 mm, drawn wider here"),
  ((76, 163), 276, "Gap stop ring", "last-resort contact if the gap closes"),
  ((45, 144), 318, "Stator, 2 rows", "segmented 3-phase windings, water-cooled"),
  ((80, 68), 360, "Bearings", "rotor runs on the static centre"),
]
labels_left = [
  ((-88, 183), 150, "Split joint", "bolted; static centre slides out"),
  ((-140, 140), 192, "Car's hub carrier", "rear axle, unchanged; ~26 mm closer"),
  ((-119, 100), 234, "Hub-carrier adapter", "one per car model"),
  ((-57, 96), 276, "Brake discs", "turn with the rotor, sealed cassette"),
  ((-62, 80), 318, "Cooled brake plates", "static, water-cooled, hydraulic piston"),
  ((-140, 23), 360, "Cables &amp; coolant", "through the hollow spindle"),
]
lab = []
for (x, r), ly, name, sub in labels_right:
    ax, ay = X(x), Y(r)
    lab.append(f'<circle cx="{ax}" cy="{ay}" r="2.6" class="l-dot"/>')
    lab.append(f'<polyline points="{ax},{ay} {600},{ly} {612},{ly}" class="l-line"/>')
    lab.append(f'<text x="618" y="{ly-2}" class="l-name">{name}</text>')
    lab.append(f'<text x="618" y="{ly+14}" class="l-sub">{sub}</text>')
for (x, r), ly, name, sub in labels_left:
    ax, ay = X(x), Y(r)
    lab.append(f'<circle cx="{ax}" cy="{ay}" r="2.6" class="l-dot"/>')
    lab.append(f'<polyline points="{ax},{ay} {236},{ly} {224},{ly}" class="l-line"/>')
    lab.append(f'<text x="218" y="{ly-2}" class="l-name" text-anchor="end">{name}</text>')
    lab.append(f'<text x="218" y="{ly+14}" class="l-sub" text-anchor="end">{sub}</text>')
lab_svg = "\n".join(lab)

# braking split bar (to scale: 0..0.8 g -> 0..600 px)
def gx(g): return 40 + g / 0.8 * 600
brake = f'''
<rect x="{gx(0)}" y="40" width="{gx(0.37)-gx(0)}" height="34" class="b-motor"/>
<rect x="{gx(0.37)}" y="40" width="{gx(0.8)-gx(0.37)}" height="34" class="b-fric"/>
<text x="{(gx(0)+gx(0.37))/2}" y="62" text-anchor="middle" class="b-in">Motors brake and recover energy</text>
<text x="{(gx(0.37)+gx(0.8))/2}" y="62" text-anchor="middle" class="b-in">Friction brake adds the rest</text>
''' + "".join(f'<line x1="{gx(g)}" y1="74" x2="{gx(g)}" y2="80" class="b-tick"/><text x="{gx(g)}" y="96" text-anchor="middle" class="b-lab">{g:.1f} g</text>' for g in (0, 0.2, 0.4, 0.6, 0.8)) + f'''
<line x1="{gx(0.37)}" y1="30" x2="{gx(0.37)}" y2="80" class="b-mark"/>
<text x="{gx(0.37)}" y="24" text-anchor="middle" class="b-lab">0.37 g at 2.6 t</text>
<line x1="{gx(0.15)}" y1="104" x2="{gx(0.15)}" y2="112" class="b-tick"/>
<text x="{gx(0.15)}" y="128" text-anchor="middle" class="b-lab">normal city stop ≈ 0.15 g</text>
'''

html = open(os.path.join(HERE, 'template.html')).read()
html = html.replace('%%HALF%%', half_svg).replace('%%LABELS%%', lab_svg).replace('%%BRAKE%%', brake)
open(os.path.join(HERE, 'wheel-motor.html'), 'w').write(html)
print("ok")
