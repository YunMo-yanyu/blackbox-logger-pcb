"""Run in a copy of Rev G: /usr/bin/python3 scripts/verify_delta.py /path/to/RevF"""
from pathlib import Path
import sys,hashlib,collections,math
from math import dist,hypot,ceil
old=Path(sys.argv[1]).resolve()
sys.argv=sys.argv[:1]
from layout_metrics import *
print("=== Rev F to Rev G comparison ===")
ff=old/'hardware'/'Blackbox.kicad_pcb'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
print('Rev F CAD SHA256:',sha(ff))
print('Rev G CAD SHA256:',sha(fn))
bf=k.LoadBoard(str(ff)); ffps={f.GetReference():f for f in bf.GetFootprints()}
assert set(ffps)<set(fp) and set(fp)-set(ffps)=={'R24','R25'}
assert len(ffps)==71
for r,f in ffps.items():
    if r!='L1':
        assert at(fp[r])==at(f) and f.GetFPID().GetLibItemName()==fp[r].GetFPID().GetLibItemName(),r
    else:
        assert at(f)==(20.525,24.1) and at(fp[r])==(20.55,24.1)
    assert f.GetOrientationDegrees()==fp[r].GetOrientationDegrees() and f.GetLayer()==fp[r].GetLayer()
    assert bool(f.IsDNP())!=bool(fp[r].IsDNP()) if r=='R13' else bool(f.IsDNP())==bool(fp[r].IsDNP())
print('PASS: all 71 existing component rotations unchanged, 70 origins and footprints identical; L1 +0.025 mm in X, R13 fitted, R24/R25 added.')
def pn(x):
    return {f.GetReference()+'.'+p.GetNumber():('NC' if name(p).startswith('unconnected-') else name(p)) for f in x.GetFootprints() for p in f.Pads() if p.GetNumber()}
f,g=pn(bf),pn(b)
assert set(f)<set(g)
changes={q:(f.get(q),v) for q,v in g.items() if f.get(q)!=v}
print('Changed unique ref/pins:',sorted(changes.items()))
assert changes=={'U1.22':('LOG_TX','NC'),'U1.25':('NC','CAN_TX'),'U1.28':('NC','LOG_TX'),'U1.29':('NC','CAN_STB'),'U3.1':('+3V3','CAN_TX'),'U3.8':('+3V3','CAN_STB'),'R24.1':(None,'+3V3'),'R24.2':(None,'CAN_TX'),'R25.1':(None,'+3V3'),'R25.2':(None,'CAN_STB')}
print('PASS: all remaining pin assignments unchanged, including both connector pinouts.')
def routes(x):
    return collections.Counter((name(e),e.GetLayer(),*sorted(seg(e)),e.GetWidth()) if not isinstance(e,k.PCB_VIA) else (name(e),'via',at(e),e.GetDrillValue(),e.GetWidth()) for e in x.GetTracks())
a,c=routes(bf),routes(b)
d=(a-c)+(c-a)
print('Changed segment/via counts (removed and added):',sorted(collections.Counter(q[0] for q in d.elements()).items()))
assert {q[0] for q in d}=={'+3V3','CAN_TX','CAN_STB','LOG_TX'}
print('PASS: only +3V3 / CAN_TX / CAN_STB / LOG_TX track and via changes. All other discrete routes, including SW and CAN_H/L, unchanged. Copper fills are regenerated.')
art=old/'scripts/rear.inc'
assert sha(art)==sha(Path(__file__).resolve().parent/'rear.inc')
print('PASS: rear artwork source preserved, SHA256',sha(art))
print('Logic tracks: point coverage over L2 under front and L3 above bottom. 25 um nominal steps, +/-0.10 and +/-0.20 mm; omit own vias inside 0.54 mm. No SI or impedance inference.')
def route(from_,to_,net,layer):
    print('path',from_,to_,net,'length',path(net,from_,to_,layer))
route('U1.25','U3.1','CAN_TX',k.F_Cu)
for nm in ['LOG_TX','CAN_TX','CAN_STB','CAN_RX','LOG_RX','UART_IN']:
    for layer,inner in [(k.F_Cu,k.In1_Cu),(k.B_Cu,k.In2_Cu)]:
        ss=selected(nm,layer)
        if not ss:continue
        g=next(z for z in b.Zones() if z.GetLayer()==inner and not z.GetIsRuleArea()).GetFilledPolysList(inner)
        vv=[at(v) for v in vias if name(v)==nm]
        n=0;errs=[]
        for e in ss:
            a,c=seg(e);dx=c[0]-a[0];dy=c[1]-a[1];d=hypot(dx,dy);steps=ceil(d/.025)
            for i in range(steps+1):
                for w in (-.2,-.10,0,.10,.2):
                    x=a[0]+dx*i/steps-dy*w/d;y=a[1]+dy*i/steps+dx*w/d
                    if any(dist((x,y),q)<.54 for q in vv):continue
                    n+=1
                    if not g.Contains(vec(x,y)):errs.append((nm,round(x,2),round(y,2),w))
        print(nm,b.GetLayerName(layer),n,'samples; misses',len(errs))
        assert not errs,errs[:3]

print('PASS: delta and logic checks.')

