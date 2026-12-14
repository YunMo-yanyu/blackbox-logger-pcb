"""Draw independent XUNPU TF-115-BCP9 land pattern. Dimension source:
https://static.chipdip.ru/lib/994/DOC041994999.pdf p1, top view; +Y = insertion edge.
Datum = DAT2 (contact 1). Body extremities are envelope estimates; measure sample.
"""
from design import *
p=HW/'Blackbox.pretty'/'TF-115-BCP9.kicad_mod'
s=['(footprint "TF-115-BCP9" (version 20241229) (generator "pcbnew") (layer "F.Cu")',
   '(descr "XUNPU TF-115-BCP9 / push-push microSD") (attr smd)',
   '(property "Reference" "REF**" (at -3.3 -2) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness .15))))',
   '(property "Value" "TF-115-BCP9" (at -3.3 8) (layer "F.Fab") (effects (font (size .85 .85) (thickness .14))))',
   '(fp_text user "${REFERENCE}" (at -3.3 5) (layer "F.Fab") (effects (font (size 1 1) (thickness .15))))']
def line(l,x,y,a,b):
    w={'F.Fab':.10,'F.CrtYd':.05,'F.SilkS':.15,'Dwgs.User':.10}[l]
    s.append(f'(fp_line (start {x} {y}) (end {a} {b}) (stroke (width {w}) (type default)) (layer "{l}"))')
def path(l,*pts):
    for a,b in zip(pts,pts[1:]):line(l,*a,*b)
path('F.CrtYd',(-10.85,-1.05),(.6,-1.05),(.6,0),(5.65,0),(5.65,2.05),(5.50,2.05),(5.5,9.25),(6.35,9.25),(6.35,11.95),(5.5,11.95),(5.5,15.25),(-10.05,15.25),(-10.05,11.95),(-10.85,11.95),(-10.85,-1.05))
path('F.Fab',(-9.5,.5),(5.25,.5),(5.25,15),(-9.5,15),(-9.5,.5))
path('F.Fab',(-8.625,15),(-8.625,17.5),(2.375,17.5),(2.375,15))
path('Dwgs.User',(-8.625,17.5),(-8.625,20.6),(2.375,20.6),(2.375,17.5))
for x in (-9.65,5.40):
    line('F.SilkS',x,2.10,x,9.22);line('F.SilkS',x,12,x,14.4)
line('F.SilkS',.68,.4,3.52,.4)
for x in (-7.2,.80):
    s.append(f'(pad "" np_thru_hole circle (at {x} 11) (size 1 1) (drill 1) (layers "*.Cu" "*.Mask"))')
def sp(n,x,y,w,h):
    s.append(f'(pad "{n}" smd rect (at {x:.3f} {y}) (size {w} {h}) (layers "F.Cu" "F.Paste" "F.Mask"))')
for i in range(9):sp(i+1,-i*1.1,0,.70,1.60)
for x,y,w,h in [(-10,1,1.2,1.5),(4.6,1,1.6,1.5),(-10,10.6,1.2,2.2),(5.5,10.6,1.2,2.2)]:sp('SH',x,y,w,h)
s.append('(model "${KIPRJMOD}/models/TF-115-BCP9-envelope.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0))))')
p.write_text('\n'.join(s)+'\n')
