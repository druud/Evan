# Exports the cutaway from wheel-motor.html as a standalone SVG (light colours).
import os,re,sys
HERE=os.path.dirname(os.path.abspath(__file__))
h=open(os.path.join(HERE,'wheel-motor.html')).read()
css=h[h.index('<style>')+7:h.index('</style>')]
tok=dict(re.findall(r'--([\w-]+):\s*([^;]+);',re.search(r':root\{(.*?)\}',css,re.S).group(1)))
part=css[css.index('/* drawing parts */'):css.index('/* braking bar */')]
part=re.sub(r'var\(--([\w-]+)\)',lambda m:tok[m.group(1)],part)
D,B=tok['display'],tok['body']
i=h.index('<svg class="cut"'); svg=h[i:h.index('</svg>',i)+6]
svg=svg.replace('<svg class="cut" viewBox="0 0 960 770"','<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 840" width="960" height="840"')
legend=('<g transform="translate(20,800)">'
 f'<rect width="22" height="14" fill="{tok["static-lt"]}" stroke="{tok["static"]}"/><text x="30" y="12" class="lg">Static: bolted to the car</text>'
 f'<rect x="230" width="22" height="14" fill="{tok["rot-lt"]}" stroke="{tok["rot"]}"/><text x="260" y="12" class="lg">Rotating: turns with the wheel</text>'
 f'<rect x="500" width="22" height="14" fill="{tok["copper"]}"/><text x="530" y="12" class="lg">Copper windings</text>'
 f'<rect x="680" width="22" height="14" fill="{tok["magnet"]}"/><text x="710" y="12" class="lg">Magnets</text></g>'
 '<text x="20" y="832" class="l-sub">Evan in-wheel motor, half-section through the wheel axis, approx. to scale (mm), air gap exaggerated. Concept sketch, not an engineering design.</text>')
style=('<style>@import url("https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&amp;family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&amp;display=swap");'+part+
 f'.l-line{{fill:none;stroke:{tok["ink"]};stroke-width:1}}.l-dot{{fill:{tok["ink"]}}}'
 f'.l-name{{font-family:{D};font-weight:700;font-size:17px;fill:{tok["ink"]}}}.l-sub{{font-family:{B};font-size:12.5px;fill:{tok["muted"]}}}'
 f'.dir{{font-family:{D};font-weight:600;font-size:15px;fill:{tok["muted"]};letter-spacing:.08em}}.lg{{font-family:{D};font-weight:600;font-size:15px;fill:{tok["ink"]}}}'
 f'.axis{{stroke:{tok["muted"]};stroke-width:1;stroke-dasharray:14 4 3 4}}</style><rect width="960" height="840" fill="{tok["paper"]}"/>')
svg=svg.replace('<defs>',style+'<defs>',1).replace('</svg>',legend+'</svg>')
assert 'var(' not in svg
open(sys.argv[1],'w').write('<?xml version="1.0" encoding="UTF-8"?>\n'+svg+'\n')
