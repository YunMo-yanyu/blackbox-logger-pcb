"""Optional local preview models, drawn to key housing/pin dimensions (not tooling).
CadQuery. Orientations are STEP/KiCad axes: Y positive towards board north.
"""
import cadquery as cq
from pathlib import Path
dest=Path(__file__).resolve().parents[1]/'hardware/models';dest.mkdir(exist_ok=True)
steel=(.72,.73,.75);dark=(.12,.14,.17);gold=(.85,.68,.30);grey=(.42,.44,.46)
def box(x,y,z,a,b,c,r=0,ax='Z'):
 w=cq.Workplane('XY').box(a,b,c)
 if r:w=w.edges('|'+ax).fillet(r)
 return w.translate((x,y,z))
def add(obj,color):assembly.add(obj,color=cq.Color(*color))
def save(s):
 f=dest/(s+'-envelope.step');assembly.save(str(f))
 print(f,f.stat().st_size)
assembly=cq.Assembly(name='XUNPU-TF-115')
add(box(-2.125,-7.75,.22,14.75,14.50,.35,.22),dark)
add(box(-2.125,-2.25,.73,14.72,3.50,.92,.12),dark)
for i in range(9):
 add(box(-i*1.1,-.2,.115,.35,1.07,.18),gold)
 add(box(-i*1.1,-.73,.58,.35,.28,1.0),gold)
for x in (-7.20,.80):add(cq.Workplane('XY').circle(.44).extrude(1.25).translate((x,-11,-1.15)),dark)
for x,w in [(-9.1,.75),(4.0,2.45)]:add(box(x,-8.5,.96,w,12.8,1.33,.12),dark)
shield=box(-2.125,-8.17,1.74,14.73,13.61,.17,.20)
for x in [-7.05,-5.95,-4.85,-3.75,-2.65,-1.55,-.45,.65]:
 shield=shield.cut(box(x,-4.25,1.75,.54,1.85,1,.1))
shield=shield.cut(box(-3.08,-14.64,1.75,7.50,2.63,1,.55))
for x in [-8.60,3.10]:
 shield=shield.cut(box(x,-7.53,1.75,.33,3.60,1,.08))
add(shield,steel)
for x,y,w,l in [(-10,-1,1.10,1.25),(4.60,-1,1.45,1.25),(-10,-10.6,1.05,1.8),(5.5,-10.6,1.05,1.8)]:
 add(box(x,y,.115,w,l,.18),steel)
for x in [-9.43,5.18]:add(box(x,-8.18,.91,.14,13.51,1.69),steel)
save('TF-115-BCP9')
assembly=cq.Assembly(name='HRO-16P')
# C165948 lip 6.28 mm ahead of pegs. Shield width 8.94, height 3.26.
add(box(0,.015,1.63,8.94,6.27,3.26,1.38,'Y').cut(box(0,.01,1.63,8.47,6.90,2.82,1.18,'Y')),steel)
add(box(0,3.16,1.56,8.40,1.62,2.6,.24,'Y'),dark)
add(box(0,.02,1.63,6.55,5.28,.7,.18,'Y'),dark)
for x in [-3.325,-3.075,-2.525,-2.275,-1.75,-1.25,-.75,-.25,.25,.75,1.25,1.75,2.275,2.525,3.075,3.325]:
 add(box(x,4.09,.125,.2,.87,.20),gold)
 if abs(x)<2:
  for z in (1.26,2.0):add(box(x,-.55,z,.20,3.33,.06),gold)
for x in (-4.325,4.325):
 for y,b in [(3.63,1.27),(-.55,1.10)]:add(box(x,y,.305,.30,b,2.79,.07),steel)
for x in (-2.89,2.89):add(cq.Workplane('XY').circle(.25).extrude(1.45).translate((x,3.13,-.95)),dark)
save('HRO')
# Fig.2 / nominal 4 x 4, max height 1.80, 3.30 x 0.95 terminations, gap 2.10.
# Local inspection envelope, deliberately not identified as manufacturer's STEP.
assembly=cq.Assembly(name='Sunlord-SWPA4018S')
for x in [-1.525,1.525]:
 add(box(x,0,.05,.95,3.30,.10,.045),steel)
add(box(0,0,.37,4,4,.54,.28),(.16,.17,.18))
add(box(0,0,.95,3.94,3.94,.62,.32),(.24,.24,.25))
add(box(0,0,1.53,4,4,.54,.28),(.19,.20,.21))
save('SWPA4018S')
