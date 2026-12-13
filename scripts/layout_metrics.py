"""Measure both USB-C plug orientations on a saved Rev B/C KiCad board.

PCB track centerlines only: nominal path length without device internal delays.
Call with no args for C, or pass a Rev B board filename to reproduce the baseline.
"""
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
rev='C' if 'D5' in fp else 'B'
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
print('USB copper lengths: U1 pad center to resistor + resistor to switch + switch to J4.')
print('No package, via barrel, field, connector-contact or transmission-line delay model.')
skews=[]
for side in 'AB':
    lens=[]
    for sign,letter,u,r,ic,j,clamp in [('+','P',14,15,4,6,'D4.2'),('-','M',13,16,6,7,'D5.2' if rev=='C' else 'D4.1')]:
        n='USB_D'+letter
        a=path(n+'_SRC','U1.'+str(u),f'R{r}.1')
        c=path(n+'_SW',f'R{r}.2',f'U4.{ic}')
        d=path(n,'U4.2' if sign=='+' else 'U4.8',f'J4.{side}{j}')
        e=path(n,clamp,f'J4.{side}{j}')
        lens.append(a+c+d)
        print(f'J4.{side}{j} D{sign}: {a:.3f} + {c:.3f} + {d:.3f} = {sum((a,c,d)):.3f}  |  connector to ESD: {e:.3f}')
    skews.append(abs(lens[0]-lens[1]));print(f'{side} orientation: absolute trace mismatch {skews[-1]:.3f}')
print(f'Maximum of the two orientation mismatches: {max(skews):.3f}')
def flat(net,x):
    ts=[seg(t) for t in selected(net)]
    return next(a[1] for a,c in ts if min(a[0],c[0])<=x<=max(a[0],c[0]) and a[1]==c[1])
bench=[abs(flat('USB_DP',i/100)-flat('USB_DM',i/100)) for i in range(3700,3951)]
print(f'Common x=37.00..39.50 corridor: center spacing {min(bench):.3f}..{max(bench):.3f}')
print('Center spacing at clamp signal pads: %.3f'%pairs_dist('D4.2','D5.2' if rev=='C' else 'D4.1'))
for pad in (['D4.1','D5.1'] if rev=='C' else ['D4.3']):
    near=sorted(dist(at(v),pads[pad]) for v in vias if name(v)=='GND')
    print(f'{pad} ground pad to nearest GND via: {near[0]:.3f}; vias <=0.85: {sum(d<=.85 for d in near)}')
    if rev=='C' and near[1]>.85:raise ValueError('Each USB clamp needs two near GND vias')
print('SW switch-node track length %.3f; segments %d'%(path('SW','U2.3','L1.1'),len(selected('SW'))))
for l,r in [('U2.4','C4.1'),('L1.2','C5.1'),('U3.3','C7.1'),('J3.4','C8.1'),('U4.10','C10.1')]:
    print('%s to %s direct pad-center distance: %.3f'%(l,r,pairs_dist(l,r)))
print('U1 power pad incoming track width: %.3f'%next(k.ToMM(t.GetWidth()) for t in selected('+3V3') if pads['U1.1'] in seg(t)))
grounds=next(z for z in b.Zones() if z.GetLayer()==k.In1_Cu and not z.GetIsRuleArea())
g=grounds.GetFilledPolysList(k.In1_Cu)
# Include both physical edges, and the area directly alongside each USB trace.
miss=[];samples=0
for e in tracks:
    if not name(e).startswith(('USB_DP','USB_DM')):continue
    a,c=seg(e);dx=c[0]-a[0];dy=c[1]-a[1];d=hypot(dx,dy)
    steps=ceil(d/.05)
    for i in range(steps+1):
        for w in (-.20,-.10,0,.10,.20):
            x=a[0]+dx*i/steps-dy*w/d;y=a[1]+dy*i/steps+dx*w/d
            samples+=1
            if not g.Contains(vec(x,y)):miss.append((name(e),x,y))
print(f'USB L2 copper: {samples} samples at center and +/-0.10, +/-0.20 lateral offsets; {len(miss)} misses.')
if rev=='C':
    if miss or max(skews)>=1.0 or max(bench)>.501 or len(selected('SW'))!=1:raise ValueError('Review USB reference/length or power geometry')
    power=next(z for z in b.Zones() if z.GetLayer()==k.In2_Cu and not z.GetIsRuleArea())
    plane=power.GetFilledPolysList(k.In2_Cu)
    sense=(26.35,24.80);tap=(17.40,22.68)
    if plane.Contains(vec(*sense)) or not plane.Contains(vec(*tap)):raise ValueError('Check FB pickoff keepout')
    if not all(any(at(v)==p and name(v)=='+3V3' for v in vias) for p in [sense,tap]):raise ValueError('Missing sense vias')
    print('Sense-side via isolated from L3 pour; C5-side tap connected to L3. B.Cu dedicated route: %.3f'%path('+3V3',tap,sense,k.B_Cu))
    print('PASS  Rev C geometry limits. Confirm stackup, ESD and full-speed operation on hardware.')
