"""Rev H copper path measurements; excludes devices and flight time."""
from pathlib import Path
from math import dist,hypot,ceil
import hashlib,sys,collections,heapq
import pcbnew as k
fn=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'hardware/Blackbox.kicad_pcb'
b=k.LoadBoard(str(fn)); fp={f.GetReference(): f for f in b.GetFootprints()}
def point(p):return tuple(round(x-y,5) for x,y in zip(k.ToMM(p),(120,80)))
def vec(x,y):return k.VECTOR2I(round((x+120)*1e6),round((y+80)*1e6))
def at(p):return point(p.GetPosition())
pads={f.GetReference()+'.'+p.GetNumber():at(p) for f in fp.values() for p in f.Pads() if p.GetNumber()}
rev='H'
def name(e):return e.GetNetname().removeprefix('/')
vias=[e for e in b.GetTracks() if isinstance(e,k.PCB_VIA)]
tracks=[e for e in b.GetTracks() if not isinstance(e,k.PCB_VIA)]
def seg(e):return point(e.GetStart()),point(e.GetEnd())
def selected(net,layer=k.F_Cu):
    return [e for e in tracks if name(e)==net and e.GetLayer()==layer]
def path(net,src,dst,layer=k.F_Cu):
    # Split at real T-junctions. Duplicate/overlapping track portions are counted once.
    ss=[seg(e) for e in selected(net,layer)]
    def resolve(t):return pads[t] if isinstance(t,str) else t
    a,c=resolve(src),resolve(dst)
    nodes={a,c}|{p for pair in ss for p in pair}
    edges=collections.defaultdict(set)
    for x,y in ss:
        mid=sorted(p for p in nodes if abs(dist(x,p)+dist(p,y)-dist(x,y))<1e-6)
        for l,r in zip(mid,mid[1:]):edges[l].add(r);edges[r].add(l)
    q=[(0,a)];seen=set()
    while q:
        d,p=heapq.heappop(q)
        if p==c:return d
        if p in seen:continue
        seen.add(p)
        for r in edges[p]-seen:heapq.heappush(q,(d+dist(p,r),r))
    raise ValueError((net,src,dst))
def pairs_dist(a,b):return dist(pads[a],pads[b])
print('BLACKBOX Rev '+rev+'  /  Geometry read back from saved PCB')
print('SHA256: '+hashlib.sha256(fn.read_bytes()).hexdigest())
print('Units: mm. Not simulated or measured electrical performance.')
print('USB copper lengths: U1 pin center to J4 (excludes 22 ohm resistor body).')
print('No package, via barrel, field, connector-contact or transmission-line delay model.')
skews=[]
for side in 'AB':
    lens=[]
    for sign,letter,u,r,j,clamp in [('+','P',14,16,6,'D4.2'),('-','M',13,15,7,'D5.2')]:
        n='USB_D'+letter
        d=path(n,f'R{r}.1',f'J4.{side}{j}')
        e=path(n,clamp,f'J4.{side}{j}')
        d+=path('D'+letter+'_IO',f'U1.{u}',f'R{r}.2');lens.append(d)
        print(f'J4.{side}{j} D{sign}: {d:.3f}  |  connector to ESD: {e:.3f}')
    skews.append(abs(lens[0]-lens[1]));print(f'{side} orientation: absolute trace mismatch {skews[-1]:.3f}')
print(f'Maximum of the two orientation mismatches: {max(skews):.3f}')
for net,source,dest in [('CAN_L','J2.1','U3.6'),('CAN_H','J2.2','U3.7')]:
    print(f'{net} end-to-end length: {path(net,source,dest):.4f}')
print('Center spacing at clamp signal pads: %.3f'%pairs_dist('D4.2','D5.2'))
for pad in ['D4.1','D5.1']:
    near=sorted(dist(at(v),pads[pad]) for v in vias if name(v)=='GND')
    print(f'{pad} ground pad to nearest GND via: {near[0]:.3f}; vias <=0.90: {sum(d<=.901 for d in near)}')
    if rev=='H' and near[0]>.91:raise ValueError('Each USB clamp needs a near GND via')
print('SW switch-node track length %.3f; segments %d'%(path('SW','U2.3','L1.1'),len(selected('SW'))))
for l,r in [('U2.4','C4.1'),('L1.2','C5.1'),('U3.3','C7.1'),('J3.4','C8.1'),('U1.2','C1.1'),('U8.1','C22.1'),('U9.5','C24.1')]:
    print('%s to %s direct pad-center distance: %.3f'%(l,r,pairs_dist(l,r)))
print('U1 power pad track widths:',sorted(k.ToMM(t.GetWidth()) for t in selected('+3V3') if pads['U1.2'] in seg(t)))
# Explicit F.Cu copper, not an inference from a zone or from via spacing.
for net,src,dst,pt,lim in [('GND','C1.2','U1.1',(12.885,1.49),2.18),
                           ('+3V3','C1.1','U1.2',(12.885,2.76),2.06)]:
    length=path(net,src,dst)
    assert length < lim and any(at(v)==pt and name(v)==net for v in vias)
    rails=[t for t in selected(net) if min(x for x,y in seg(t))>=12.0 and
           max(x for x,y in seg(t))<=14.05 and max(y for x,y in seg(t))<=2.76]
    assert rails and all(k.ToMM(t.GetWidth())==.60 for t in rails)
    assert abs(sum(dist(*seg(t)) for t in rails)-length)<1e-6
    print(f'{src} to {dst} on F.Cu: {length:.3f} mm centerline, width 0.60; via {pt}, {dist(pt,pads[src]):.3f} mm from {src} center.')
print('Local GND and 3V3 via spacing: 1.270 mm. No inner-layer transition required for the direct C1 to U1 loop.')
grounds=next(z for z in b.Zones() if z.GetLayer()==k.In1_Cu and not z.GetIsRuleArea())
g=grounds.GetFilledPolysList(k.In1_Cu)
# Include both physical edges, and the area directly alongside each USB trace.
miss=[];samples=0
for e in tracks:
    if not name(e).startswith(('USB_DP','USB_DM','DP_IO','DM_IO','SD_CLK','SCK_SRC','SD_CS','SD_DO','SD_DI','CAN_L','CAN_H')):continue
    a,c=seg(e);dx=c[0]-a[0];dy=c[1]-a[1];d=hypot(dx,dy)
    steps=ceil(d/.025)
    for i in range(steps+1):
        for w in (-.20,-.10,0,.10,.20):
            x=a[0]+dx*i/steps-dy*w/d;y=a[1]+dy*i/steps+dx*w/d
            samples+=1
            if not g.Contains(vec(x,y)):miss.append((name(e),x,y))
print(f'USB, card and CAN L2 copper: {samples} samples at center and +/-0.10, +/-0.20 lateral offsets; {len(miss)} misses.')
if rev=='H':
    if miss:print(miss[:5],miss[-5:])
    if miss or max(skews)>=1.0 or len(selected('SW'))!=1:raise ValueError('Review USB reference/length or power geometry')
    power=next(z for z in b.Zones() if z.GetLayer()==k.In2_Cu and not z.GetIsRuleArea())
    plane=power.GetFilledPolysList(k.In2_Cu)
    sense=(26.55,30.80);tap=(17.90,28.68)
    if plane.Contains(vec(*sense)) or not plane.Contains(vec(*tap)):raise ValueError('Check FB pickoff keepout')
    if not all(any(at(v)==p and name(v)=='+3V3' for v in vias) for p in [sense,tap]):raise ValueError('Missing sense vias')
    print('Sense-side via isolated from L3 pour; C5-side tap connected to L3. B.Cu dedicated route: %.3f'%path('+3V3',tap,sense,k.B_Cu))
    print('PASS  Rev H geometry limits. Confirm stackup, ESD and full-speed operation on hardware.')
