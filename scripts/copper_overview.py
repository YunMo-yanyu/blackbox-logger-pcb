#!/usr/bin/python3
"""Build a layer-styled visual guide from the actual KiCad file. Not for production."""
import pcbnew as k
import tempfile,sys,subprocess,re
from pathlib import Path
from xml.etree import ElementTree as ET

def mm(n):return k.ToMM(n)
pcb=Path(sys.argv[1]).resolve()
target=Path(sys.argv[2]).resolve()
rev=sys.argv[3]
board=k.LoadBoard(str(pcb))
outline=[]
for d in board.GetDrawings():
 if d.GetLayer()==k.Edge_Cuts:
  outline.extend((d.GetStart(),d.GetEnd()))
x0,y0=min(v.x for v in outline),min(v.y for v in outline)
# Board plot is exported without plane fills solely to expose otherwise obscured tracks.
holes=[]
for f in board.GetFootprints():
 for p in f.Pads():
  drill=p.GetDrillSize()
  if drill.x==0 or drill.y==0: continue
  o=p.GetPosition()
  pos=mm(o.x-x0),mm(o.y-y0)
  a,b=mm(drill.x),mm(drill.y)
  if a!=b:
   holes.append(f'<rect x="{pos[0]-a/2:.4f}" y="{pos[1]-b/2:.4f}" width="{a:.4f}" height="{b:.4f}" rx="{min(a,b)/2:.4f}" transform="rotate({-p.GetOrientationDegrees():.3f} {pos[0]:.4f} {pos[1]:.4f})" fill="#071b26"/>')
  else:
   holes.append(f'<circle cx="{pos[0]:.4f}" cy="{pos[1]:.4f}" r="{a/2:.4f}" fill="#071b26"/>')
for z in list(board.Zones()): board.Remove(z)
ns="http://www.w3.org/2000/svg"
ET.register_namespace("",ns)
with tempfile.TemporaryDirectory(prefix="bb-layer-preview-") as td:
 tmp=Path(td)
 copy=tmp/'View.kicad_pcb'
 k.SaveBoard(str(copy),board)
 subprocess.run(["kicad-cli","pcb","export","svg","--output",str(tmp),"--layers","F.Cu,B.Cu,F.Silkscreen","--mode-multi","--fit-page-to-board","--exclude-drawing-sheet",str(copy)],check=True,stdout=subprocess.DEVNULL)
 def show(layer,col,opacity):
  root=ET.parse(tmp/f"View-{layer}.svg").getroot()
  chosen=[]
  for e in root:
   if e.tag!="{"+ns+"}g":continue
   t=ET.tostring(e,encoding="unicode")
   chosen.append(re.sub(r"#[a-fA-F0-9]{6}",col,t))
  return f'<g opacity="{opacity}">'+"".join(chosen)+'</g>'
 w,h=[float(s) for s in ET.parse(tmp/"View-F_Cu.svg").getroot().attrib["viewBox"].split()][2:]
 layers=[show("B_Cu","#5cbfd2",.66),show("F_Cu","#e9a365",1),show("F_Silkscreen","#ddeae6",.9)]
x,y=3,9
f='Inter, sans-serif'
caption='Copper view · plane fills hidden · not fabrication data'
xml=f'''<svg xmlns="{ns}" viewBox="0 0 {w+6:.4f} {h+16:.4f}" width="1600" height="{(h+16)*1600/(w+6):.4f}">
<title>Blackbox Rev {rev} copper overview</title>
<rect width="100%" height="100%" fill="#081923"/>
<text x="3" y="4.3" fill="#eff8f5" font-family="{f}" font-size="2.55" font-weight="bold" letter-spacing=".33">BLACKBOX</text>
<text x="3" y="6.7" fill="#93b4b6" font-family="{f}" font-size="1.2">{caption}</text>
<text x="{w+3:.4f}" y="4.3" text-anchor="end" fill="#f0b277" font-family="{f}" font-weight="bold" font-size="1.58">REV {rev} / TOP</text>
<path transform="translate({x} {y})" d="M0 0 H49.9 V13.15 L48.85 14.20 V27.45 L49.9 28.50 V43.5 H0Z" fill="#154548" stroke="#68939a" stroke-width=".10"/>
<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" overflow="hidden">
{''.join(layers)}{''.join(holes)}
</svg>
<g font-family="{f}" font-size="1.24" fill="#cedcd9">
<circle cx="3.52" cy="{h+12.2}" r=".36" fill="#e9a365"/><text x="4.5" y="{h+12.6}">F.Cu</text>
<circle cx="11.52" cy="{h+12.2}" r=".36" fill="#5cbfd2"/><text x="12.5" y="{h+12.6}">B.Cu (seen through)</text>
<circle cx="30.52" cy="{h+12.2}" r=".36" fill="#ddeae6"/><text x="31.5" y="{h+12.6}">F.Silkscreen</text>
<text x="{w+3:.4f}" y="{h+12.6}" text-anchor="end">49.9 × 43.5 mm</text>
</g></svg>'''
target.write_text(xml)
