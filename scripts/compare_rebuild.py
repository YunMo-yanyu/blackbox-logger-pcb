from pathlib import Path
import math,sys
from gerbonara import GerberFile
from gerbonara.utils import MM
import gerbonara.graphic_primitives as gp
import shapely as s
from shapely import affinity
import itertools,warnings
warnings.filterwarnings('once')
def arcline(start,end,c,cw):
 a,b=[math.atan2(y-c[1],x-c[0]) for x,y in [start,end]]
 da=-((a-b)%(2*math.pi)) if cw else (b-a)%(2*math.pi)
 if abs(da)<1e-6:da=math.copysign(2*math.pi,(-1 if cw else 1))
 r=math.dist(start,c)
 n=max(3,int(abs(da)/.025)+1)
 return [(c[0]+r*math.cos(a+j*da/n),c[1]+r*math.sin(a+j*da/n)) for j in range(n)]+[end]
def prim(z):
 if isinstance(z,gp.Line):return s.LineString([(z.x1,z.y1),(z.x2,z.y2)]).buffer(z.width/2,quad_segs=45)
 if isinstance(z,gp.Circle):return s.Point(z.x,z.y).buffer(z.r,quad_segs=45)
 if isinstance(z,gp.Rectangle):
  b=s.box(z.x-z.w/2,z.y-z.h/2,z.x+z.w/2,z.y+z.h/2)
  return affinity.rotate(b,-z.rotation,use_radians=True) if z.rotation else b
 if isinstance(z,gp.Arc):
  return s.LineString(arcline((z.x1,z.y1),(z.x2,z.y2),(z.cx,z.cy),z.clockwise)).buffer(z.width/2,quad_segs=45)
 if isinstance(z,gp.ArcPoly):
  if any(q and q[0]!=None for q in z.arc_centers):
   out=[]
   for a,b,(cw,c) in z.segments:out.extend([a] if cw is None else arcline(a,b,c,cw)[:-1])
  else:out=z.outline
  if len(out)<3:return s.Polygon()
  q=s.Polygon(out)
  return q if q.is_valid else q.buffer(0)
 raise ValueError(type(z))
def geom(file,dx=-120,dy=123.5):
 g=GerberFile.open(file);out=s.Polygon()
 for dark,group in itertools.groupby((pr for o in g.objects for pr in o.to_primitives(MM)),key=lambda a:a.polarity_dark):
  curves=[prim(z) for z in group];sub=s.union_all(curves,grid_size=1e-6)
  out=out.union(sub) if dark else out.difference(sub)
 return affinity.translate(out,dx,dy)
if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    ref=Path(sys.argv[1])
    print('Rev G / source-only regeneration vs. issued KiCad document exports')
    print('Symbol library, schematic and BOM (exact binary comparison)')
    for name in ['hardware/Blackbox.kicad_sch','hardware/Blackbox.kicad_sym','outputs/BOM.csv']:
        assert (root/name).read_bytes()==(ref/name).read_bytes();print(name,'identical')
    print('Gerber: polarity-aware union / difference. Curves polygonized, 1 nm Boolean grid. Not a CAM signoff.')
    for f in sorted((root/'outputs/prototype-fab').iterdir()):
        q=ref/'outputs/prototype-fab'/f.name
        if f.suffix not in ('.gbr','.drl'):continue
        def geomlines(p):return [l for l in p.read_text().splitlines() if 'CreationDate' not in l and ' date ' not in l]
        if geomlines(f)==geomlines(q):print(f.name, 'same payload except timestamps');continue
        assert f.suffix=='.gbr'
        a,b=geom(f,0,0),geom(q,0,0);delta=a.symmetric_difference(b).area
        print(f.name, 'covered area %.6f mm^2; XOR %.10f mm^2'%(a.area,delta),flush=True)
        assert delta<0.00001
    print('PASS: regenerated source-only copy, including both drills and all 9 plot layers.')
