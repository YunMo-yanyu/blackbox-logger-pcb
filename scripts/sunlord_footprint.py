"""Sunlord SWPA4018S, Fig 2 bottom and recommended land, 2022 series PDF p.2.
No copper enlargement: a=1.9 (gap), b=1.1 (width), c=3.7 (length), all mm.
"""
from design import *
d=components['L1']
p=HW/'Blackbox.pretty'/'L_Sunlord_SWPA4018S.kicad_mod'
s=['(footprint "L_Sunlord_SWPA4018S" (version 20241229) (generator "pcbnew") (layer "F.Cu")',
   '(descr "Sunlord SWPA4018S 4 x 4 x 1.8 max; Fig 2, a=1.9 b=1.1 c=3.7") (attr smd)',
   '(property "Reference" "REF**" (at 0 3.1) (layer "F.SilkS") (effects (font (size 1 1) (thickness .15))))',
   '(property "Value" "L_Sunlord_SWPA4018S" (at 0 -3.1) (layer "F.Fab") (effects (font (size .85 .85) (thickness .14))))',
   '(fp_text user "${REFERENCE}" (at 0 0) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))']
def line(l,x,y,a,b):
    w={'F.Fab':.10,'F.CrtYd':.05,'F.SilkS':.12}[l]
    s.append(f'(fp_line (start {x} {y}) (end {a} {b}) (stroke (width {w}) (type default)) (layer "{l}"))')
for layer,r in [('F.Fab',2.00),('F.CrtYd',2.35)]:
    for i in [-1,1]:
        line(layer,i*r,-r,i*r,r);line(layer,-r,i*r,r,i*r)
for y in [-2.15,2.15]:line('F.SilkS',-2.05,y,2.05,y)
for i,x in enumerate([-1.50,1.50],1):
    s.append(f'(pad "{i}" smd rect (at {x} 0) (size 1.1 3.7) (layers "F.Cu" "F.Paste" "F.Mask"))')
s.append('(model "${KIPRJMOD}/models/SWPA4018S-envelope.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0))))')
p.write_text('\n'.join(s)+'\n')

