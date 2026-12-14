"""Placed and routed by explicit geometries; auxiliary nets use reviewed path searches. Run from the project root with /usr/bin/python3."""
from design import *
import pcbnew as k
import os,math,collections,json
B=k.BOARD();B.SetCopperLayerCount(4)
MM=k.FromMM
def pt(x,y):return k.VECTOR2I(MM(120+x),MM(80+y))
def xy(p):return tuple(round(a-b,5) for a,b in zip(k.ToMM(p),[120,80]))
F=k.F_Cu;Bk=k.B_Cu
def line(a,b,layer=k.Edge_Cuts,w=.05):
    s=k.PCB_SHAPE(B);s.SetShape(k.SHAPE_T_SEGMENT);s.SetLayer(layer);s.SetStart(pt(*a));s.SetEnd(pt(*b));s.SetWidth(MM(w));B.Add(s)
def label(s,x,y,h=.75,back=False,rot=0):
    t=k.PCB_TEXT(B); t.SetText(s); t.SetLayer(k.B_SilkS if back else k.F_SilkS)
    t.SetTextSize(k.VECTOR2I(MM(h*.89),MM(h)));t.SetTextThickness(MM(max(.115,h*.16)));t.SetTextAngleDegrees(rot);t.SetPosition(pt(x,y));t.SetMirrored(back);B.Add(t)
outline=[(0,0),(W,0),(W,13.15),(48.85,14.20),(48.85,27.45),(W,28.50),(W,H),(0,H),(0,0)]
for a,b in zip(outline,outline[1:]):line(a,b)
N={};pads={};nets={};fps={}
def net(n):
    if n not in N:
        ni=k.NETINFO_ITEM(B,n if n in (G,P) or n.startswith('unconnected-') else '/'+n);B.Add(ni);N[n]=ni
    return N[n]
libroot=HW
for ref,d in components.items():
    l,n=d['fp'].split(':')
    f=k.FootprintLoad(str(libroot/(l+'.pretty')),n)
    assert f,ref
    f.SetFPID(k.LIB_ID(l,n));f.SetReference(ref);f.SetValue(d['val'])
    f.Reference().SetVisible(False);f.Value().SetVisible(False)
    if d['mpn']!='—':
        f.SetField('MPN',d['mpn']);f.GetField('MPN').SetVisible(False)
    if d['source']:f.SetField('Datasheet',d['source'])
    x,y,r=d['xy'];f.SetOrientationDegrees(r);f.SetPosition(pt(x,y))
    path=k.KIID_PATH(); path.push_back(k.KIID(sch_id));path.push_back(k.KIID(uid(ref)));f.SetPath(path)
    f.SetSheetname('');f.SetSheetfile(NAME+'.kicad_sch')
    if ref.startswith(('TP','H')):f.SetExcludedFromBOM(True);f.SetExcludedFromPosFiles(True)
    if d.get('dnp'): f.SetDNP(True)
    B.Add(f);fps[ref]=f
    c=collections.Counter()
    for pad in f.Pads():
        num=pad.GetNumber()
        if not num:continue
        key=ref+'.'+num
        c[key]+=1
        if c[key]>1:key+=chr(95+c[key])
        s=d['nets'][num]
        if s is not None:pad.SetNet(net(s))
        elif s is None:
            pin_name=CH_NAMES[int(num)-1] if ref=='U4' else {'J3.9':'CD','J4.A8':'SBU1','J4.B8':'SBU2','U1.14':'IO19','U9.1':'NC','U3.5':'Vref','U6.4':'FAULT_N'}[key]
            pad.SetNet(net('unconnected-('+ref+'-'+pin_name+'-Pad'+num+')'))
        pads[key]=xy(pad.GetPosition());nets[key]=s
    assert set(d['nets'])=={a.GetNumber() for a in f.Pads() if a.GetNumber()}
if os.getenv('BB_PIN_LOG'): json.dump({s:[nets[s],*p] for s,p in pads.items()},open(os.environ['BB_PIN_LOG'],'w'),indent=1)
def pos(v):return pads[v] if type(v)==str else v
def track(n,*points,w=.2,l=F):
    a=pos(points[0])
    for p in points:
        if isinstance(p,str):assert nets[p]==n,(p,n,nets[p])
        b=pos(p)
        if a==b:continue
        t=k.PCB_TRACK(B);t.SetNet(net(n));t.SetLayer(l);t.SetStart(pt(*a));t.SetEnd(pt(*b));t.SetWidth(MM(w));B.Add(t);a=b
def t(*points,**kw):track(nets[points[0]],*points,**kw)
def via(n,a,d=.6,h=.3):
    v=k.PCB_VIA(B);v.SetPosition(pt(*a));v.SetWidth(MM(d));v.SetDrill(MM(h));v.SetNet(net(n));B.Add(v);return a
def v(*p,**kw):
    n=nets[p[0]]; t(*p,**kw);return via(n,p[-1])
def stitch(*args):
    for a in args:via(G,a)
def plane(n,layer,pri=0,pts=None,clear=.22):
    z=k.ZONE(B);z.SetLayer(layer);z.SetNet(net(n));z.SetAssignedPriority(pri);z.SetPadConnection(k.ZONE_CONNECTION_THERMAL if layer==F else k.ZONE_CONNECTION_FULL)
    z.SetZoneName(n+' / '+B.GetLayerName(layer));z.SetLocalClearance(MM(clear));z.SetMinThickness(MM(.18));z.SetThermalReliefGap(MM(.26));z.SetThermalReliefSpokeWidth(MM(.30))
    z.Outline().NewOutline()
    for x,y in pts or [(0,0),(W,0),(W,H),(0,H)]:z.Outline().Append(pt(x,y))
    B.Add(z)
plane(G,k.In1_Cu);plane(P,k.In2_Cu);plane(G,F);plane(G,Bk)
exec((Path(__file__).parent/'routes.py').read_text())
if os.getenv('BB_QUICK'):
    k.SaveBoard(str(HW/(NAME+'.kicad_pcb')),B)
    exit()
B.BuildConnectivity();k.ZONE_FILLER(B).Fill(B.Zones());k.SaveBoard(str(HW/(NAME+'.kicad_pcb')),B)
conf=json.loads(Path('/usr/share/kicad/template/kicad.kicad_pro').read_text())
conf['meta']['filename']=NAME+'.kicad_pro'
conf['board']['design_settings']['rules']={'min_clearance':0.17,'min_track_width':0.17,'min_via_diameter':0.55,'min_through_hole_diameter':0.2,'min_copper_edge_clearance':0.3,'min_hole_clearance':0.2,'min_hole_to_hole':0.254,'min_silk_clearance':0.15,'min_text_height':0.65,'min_text_thickness':0.1}
conf['net_settings']['classes']=[dict(name='Default',clearance=.17,track_width=.2,via_diameter=.60,via_drill=.3,wire_width=6,bus_width=12)]
conf['net_settings']['meta']['version']=4
conf['sheets']=[[sch_id,'Root']]
(HW/(NAME+'.kicad_pro')).write_text(json.dumps(conf,indent=2)+'\n')

p=HW/(NAME+'.kicad_pcb')
s=p.read_text().rstrip()
p.write_text(s[:-1]+(ROOT/'scripts'/'rear.inc').read_text()+')\n')
