"""Compare as-exported Rev G fabrication data with the local Rev H update.
Requires the Gerbonara and Shapely environment used by compare_rebuild.py.
The layer XOR calculation is a geometric audit, not a factory CAM review.
"""
from compare_rebuild import geom
from pathlib import Path
from collections import Counter
import shapely as s
import sys
root=Path(__file__).resolve().parents[1]
hist=Path(sys.argv[1])
before=hist/'outputs/prototype-fab'
after=root/'outputs/prototype-fab'
def payload(p):
    return [u for u in p.read_text().splitlines() if 'CreationDate' not in u and ' date ' not in u]
print('Gerber comparison against Rev G 20f178e. Origin NW, units mm and mm^2.')
print('Polarity-aware XOR after curve polygonization; independent of graphic ordering.')
print('Changed region for C1, C2 and local returns: x=7.2..15.2, y=0..5.')
roi=s.box(7.2,-5,15.2,0)
plots=sorted(after.glob('*.gbr'))
assert len(plots)==9
for f in plots:
    g=before/f.name
    if payload(g)==payload(f):
        print(f.name,'identical except export time');continue
    a,b=geom(g,-120,80),geom(f,-120,80)
    d=a.symmetric_difference(b)
    e=d.difference(roi)
    print('%s: XOR %.8f; outside %.8f'%(f.name,d.area,e.area),flush=True)
    assert e.area < .00001, (f.name,e.bounds)
    if f.name.endswith(('B_Mask.gbr','B_Silkscreen.gbr','Edge_Cuts.gbr')):
        assert d.area < .00001
assert payload(before/'Blackbox-NPTH.drl')==payload(after/'Blackbox-NPTH.drl')
print('NPTH: unchanged.')
a,b=[Counter(u for u in payload(d/'Blackbox-PTH.drl') if u.startswith('X')) for d in [before,after]]
print('PTH: removed',sorted((a-b).elements()),'added',sorted((b-a).elements()))
assert sum((a-b).values())==2 and sum((b-a).values())==3
assert all('G85' not in line for line in list(a-b)+list(b-a))
print('PASS: no changed geometry outside the local window above the numeric tolerance.')
