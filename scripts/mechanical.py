"""Optional, not included in KiCad command suite. Requires cadquery, sexpdata, KICAD10_3DMODEL_DIR."""
from pathlib import Path
import re,functools,os,sys,math,itertools,hashlib,sexpdata as sx
import cadquery as cq
board=Path(__file__).resolve().parents[1]/'hardware'/'Blackbox.kicad_pcb'
lib=Path(os.environ['KICAD10_3DMODEL_DIR'])
def children(x,k):return [e for e in x if isinstance(e,list) and str(e[0])==k]
def child(x,k):return children(x,k)[0]
@functools.lru_cache(maxsize=None)
def shape(f):
    return cq.importers.importStep(str(f)).val()
print('Blackbox Rev F / simplified STEP envelopes, component-to-component only')
print('SHA256 PCB',hashlib.sha256(board.read_bytes()).hexdigest())
aa={};boxes={}
for fp in children(sx.loads(board.read_text()),'footprint'):
    ref=next(q[2] for q in children(fp,'property') if q[1]=='Reference')
    if ref.startswith('H') or ref.startswith('TP') or ref=='R13':continue
    a=child(fp,'at');x,y=a[1]-120,a[2]-80;theta=0 if len(a)==3 else a[3]
    md=child(fp,'model')
    for p,wanted in [('rotate',[0,0,0]),('scale',[1,1,1]),('offset',[0,0,0])]:assert child(child(md,p),'xyz')[1:]==wanted
    fn=Path(md[1].replace('${KIPRJMOD}',str(board.parent)).replace('${KICAD10_3DMODEL_DIR}',str(lib)))
    sh=shape(fn).rotate((0,0,0),(0,0,1),theta).translate((x,-y,0))
    aa[ref]=sh;boxes[ref]=sh.BoundingBox()
    if ref.startswith('J') or ref=='U1':
        b=boxes[ref];print(f'{ref} XY projected NW-origin extents {b.xmin:.3f}..{b.xmax:.3f} x {-b.ymax:.3f}..{-b.ymin:.3f}')
assert len(aa)==60
print(f'{len(aa)} fitted components, {shape.cache_info().misses} STEP files')
near=[]
for a,b in itertools.combinations(aa,2):
    p=boxes[a];q=boxes[b];d=math.hypot(max(p.xmin-q.xmax,q.xmin-p.xmax,0),max(p.ymin-q.ymax,q.ymin-p.ymax,0))
    if d<1.20:near.append((aa[a].distance(aa[b]),a,b))
print('Nearest 12 solid pair clearances (mm), OCC exact distance on projected-rectangle candidates <1.20 mm:')
for d,a,b in sorted(near)[:12]:print(f'{a:6} {b:6} {d:.4f}')
if min(near)[0]<0.001:raise ValueError('Review modeled body collision.')
print('No touching component pair detected in the loaded preview models. J3/J4 are simplified housing envelopes.')
print('Does not include card, antenna environment, screws, board fit, mating plug, tolerances or hand soldering.')

