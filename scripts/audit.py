"""Read back manufacturing outputs, the actual board, and the exported schematic.
Independent of the construction dictionary: checks requirements, not only parity.
"""
from pathlib import Path
import csv, collections, hashlib, math, re, sys, xml.etree.ElementTree as ET
import pcbnew as k
root=Path(__file__).resolve().parents[1]
pcb=root/'hardware'/'Blackbox.kicad_pcb'
board=k.LoadBoard(str(pcb))
doc=ET.parse(sys.argv[1])
def check(ok,msg):
    if not ok: raise ValueError(msg)
    print('PASS  '+msg)
def norm(s):return s.removeprefix('/')
def n(pin):return norm(pads[pin].GetNetname())
def at(obj):return tuple(round(x-y,5) for x,y in zip(k.ToMM(obj.GetPosition()),(120.,80.)))
def netpins(name):return {s for s,p in pads.items() if n(s)==name}
def test(name,expected):check(netpins(name)==set(expected.split()),name+': '+expected)
def near(a,b):return math.dist(at(pads[a]),at(pads[b]))
print('BLACKBOX  /  Rev C     Design verification  •  no physical test\n')
print('PCB SHA256: '+hashlib.sha256(pcb.read_bytes()).hexdigest())
print('SCH SHA256: '+hashlib.sha256(pcb.with_suffix('.kicad_sch').read_bytes()).hexdigest())
print()
fps={f.GetReference():f for f in board.GetFootprints()}
pads={f.GetReference()+'.'+p.GetNumber():p for f in board.GetFootprints() for p in f.Pads() if p.GetNumber()}
sch={p.get('ref')+'.'+p.get('pin'):norm(net.get('name')) for net in doc.findall('nets/net') for p in net.findall('node')}
check(set(sch)==set(pads) and all(n(s)==v for s,v in sch.items()),str(len(pads))+' unique ref/pin assignments agree with schematic, including NC and MP/SH')
check(all(norm(p.GetNetname())==sch[f.GetReference()+'.'+p.GetNumber()] for f in fps.values() for p in f.Pads() if p.GetNumber()),'Duplicate numbered electrical pads and shell connections also agree')
print('INFO  Footprints:',len(fps))
check(all(f.GetLayer()==k.F_Cu for f in fps.values()),'All footprints front-side')
edges=board.GetBoardEdgesBoundingBox()
edgepts=[k.ToMM(p) for s in board.GetDrawings() if s.GetLayer()==k.Edge_Cuts for p in (s.GetStart(),s.GetEnd())]
dims=[round(max(axis)-min(axis),3) for axis in zip(*edgepts)]
check(dims==[49.9,37.5],f'Edge.Cuts {dims[0]} x {dims[1]} mm; dimension convention = contour centerline')
check(board.GetCopperLayerCount()==4 and all(z.GetIsRuleArea() or (z.GetLayer(),z.GetNetname()) in [(k.F_Cu,'GND'),(k.B_Cu,'GND'),(k.In1_Cu,'GND'),(k.In2_Cu,'+3V3')] for z in board.Zones()),'4 copper layers: top, GND, +3V3, bottom')
check(round(at(fps['U1'])[1]-13.1,3)==-6 and board.GetCopperLayerCount()==4,'Module extends 6.0 mm beyond north edge; board + module envelope 49.9 x 43.5 mm (not cable/card protrusion)')
check(not any('0201' in str(f.GetFPID().GetLibItemName()).split('_')[:2] or '0402' in str(f.GetFPID().GetLibItemName()).split('_')[:2] for f in fps.values()),'No 0201 or 0402 passives; 0603 or larger')
for j,seq in [('J1',['+5V_IN','GND','TX','RX']),('J2',['CAN_L','CAN_H'])]:
    keys=sorted([f'{j}.{i}' for i in range(1,len(seq)+1)],key=lambda s:at(pads[s])[0])
    check([n(s) for s in keys]==seq and abs(fps[j].GetOrientationDegrees())<.0001 and at(pads[j+'.MP'])[1]>at(pads[keys[0]])[1],j+' top, port facing you: '+' | '.join(f'{n(s)} @ x={at(pads[s])[0]}' for s in keys))
test('+5V_IN','J1.1 D1.2 TP5.1')
test('GH_PROT','D1.1 U5.3 U5.5 R21.1 C11.1')
test('PR1','U5.4 R21.2 R22.1')
test('GH_STAT','U5.8 R24.2')
test('USB_LIM','U6.6 U5.6 C12.1')
test('VBUS','J4.A4 J4.B4 J4.A9 J4.B9 U6.1 U6.3 C14.1 TP7.1 Q1.1 R20.1')
test('ILIM','U6.5 R23.1')
test('CC1','J4.A5 R17.1');test('CC2','J4.B5 R18.1')
check('J5' not in fps and fps['U5'].GetValue()=='TPS2116DRLR' and fps['U6'].GetValue()=='TPS2553DBVR','No jumper; GH first, USB current-limited backup, raw VBUS still gates data')
check(all(n(p)=='GND' for p in 'U5.1 U6.2 R22.2 R23.2 C11.2 C12.2 C13.2 C14.2'.split()) and n('R24.1')=='+3V3','Power-path returns and primary-status pullup')
check([fps[x].GetValue() for x in 'R21 R22 R23 C11 C12 C13 C14'.split()]==['27.4k','10k','66.5k','1uF','1uF','100uF','1uF'],'PR1 divider, ILIM and bypass values')
check(all(n(p)=='GND' for p in ['R17.2','R18.2','J4.A1','J4.A12','J4.B1','J4.B12','J4.SH','D4.1','D5.1','Q1.2','U4.1','U4.5','R20.2','SW1.2','SW2.2']) and all(fps[r].GetValue()=='5.1k' for r in ['R17','R18']),'Independent 5.1k Rd and common USB returns')
test('USB_DP_SRC','U1.14 R15.1');test('USB_DM_SRC','U1.13 R16.1')
test('USB_DP_SW','R15.2 U4.4');test('USB_DM_SW','R16.2 U4.6')
test('USB_DP','J4.A6 J4.B6 D4.2 U4.2');test('USB_DM','J4.A7 J4.B7 D5.2 U4.8')
test('USB_OE_N','R19.2 Q1.3 U4.9')
check(n('U4.10')==n('R19.1')==n('C10.1')=='+3V3' and all(fps[r].GetValue()=='22R' for r in ['R15','R16']),'USB switch powered from +3V3; 22R on both lanes')
test('U0_TX','U1.12 TP3.1');test('U0_RX','U1.11 TP4.1')
test('VIN','U5.2 U5.7 U2.4 U2.1 C4.1 C13.1 TP6.1')
test('FB','U2.5 R11.2 R12.1 C6.2')
test('SW','U2.3 L1.1')
check(n('L1.2')==n('R11.1')==n('C6.1')==n('C5.1')=='+3V3' and n('R12.2')==n('U2.2')=='GND','Buck feedback orientation, output cap and ground')
test('TX','J1.3 D3.1 R13.1');test('RX','J1.4 D3.2 R14.1')
test('LOG_TX','R13.2 U1.17');test('LOG_RX','R14.2 U1.15')
test('CAN_RX','U3.4 U1.10');test('CAN_L','J2.1 D2.1 U3.6');test('CAN_H','J2.2 D2.2 U3.7')
check(n('U3.1')==n('U3.8')==n('U3.3')=='+3V3' and n('U3.2')=='GND' and fps['U3'].GetValue()=='SN65HVD230DR','SN65HVD230 D and Rs HIGH; no TX path or bus terminator')
check(n('D2.3')==n('D3.3')==n('J1.MP')==n('J2.MP')==n('J3.SH')=='GND','ESD and shunt returns')
for name,expected in [('SD_DO','J3.7 U1.3 R7.2'),('SCK_SRC','U1.4 R5.1'),('SD_CLK','J3.5 R5.2'),('SD_DI','J3.3 U1.5 R8.2'),('SD_CS','J3.2 U1.6 R9.2'),('SD_D1','J3.8 R6.2'),('SD_D2','J3.1 R10.2'),('STRAP2','U1.16 R4.2'),('STRAP8','U1.7 R2.2'),('BOOT','U1.8 SW2.1 R3.2'),('EN','U1.2 SW1.1 R1.2 C3.1')]:test(name,expected)
check(all(n(f'R{i}.1')=='+3V3' and fps['R'+str(i)].GetValue()=='10k' for i in [1,2,3,4,6,7,8,9,10]),'Five SD lines, three boot straps, and EN all have separate 10k pull-ups')
check(n('J3.4')=='+3V3' and n('J3.6')=='GND','microSD power polarity')
tracks=[t for t in board.GetTracks() if not isinstance(t,k.PCB_VIA)]
vias=[t for t in board.GetTracks() if isinstance(t,k.PCB_VIA)]
check(all(t.GetLayer() in (k.F_Cu,k.B_Cu) for t in tracks),'No routed tracks through internal planes')
check(all(abs((t.GetEnd()-t.GetStart()).x)<3 or abs((t.GetEnd()-t.GetStart()).y)<3 or abs(abs((t.GetEnd()-t.GetStart()).x)-abs((t.GetEnd()-t.GetStart()).y))<3 for t in tracks),'Every routed segment is H/V/45 degrees')
gnd_plane=next(z for z in board.Zones() if z.GetLayer()==k.In1_Cu)
polys=gnd_plane.GetFilledPolysList(k.In1_Cu)
check(polys.OutlineCount()==1,'Reference GND plane filled as one outline (local antipads may exist)')
usb=['USB_DP_SRC','USB_DP_SW','USB_DP','USB_DM_SRC','USB_DM_SW','USB_DM']
for name in usb+['CAN_L','CAN_H','SCK_SRC','SD_CLK','SD_DO','SD_DI','SD_CS','SW']:
    ts=[t for t in tracks if norm(t.GetNetname())==name]
    length=sum(k.ToMM(t.GetLength()) for t in ts)
    check(len(ts)>0 and all(t.GetLayer()==k.F_Cu for t in ts) and not any(norm(t.GetNetname())==name for t in vias),f'{name} F.Cu only / no vias / segment sum {length:.2f} mm (incl. branches)')
    if name in usb+['SCK_SRC','SD_CLK','SD_DI','SD_DO','SD_CS','CAN_L','CAN_H']:
        count=0
        for t in ts:
            a,b=t.GetStart(),t.GetEnd(); steps=math.ceil(t.GetLength()/50000)
            for i in range(steps+1):
                p=k.VECTOR2I(round(a.x+(b.x-a.x)*i/steps),round(a.y+(b.y-a.y)*i/steps))
                if not polys.Contains(p):count+=1
        check(count==0,f'{name} L2 copper under track centerlines, sample step <=0.05 mm ({count} misses)')
for a,b,lim in [('U1.14','R15.1',1.85),('U1.13','R16.1',1.85),('U4.10','C10.1',2.0),('U1.1','C1.1',2.1),('U2.4','C4.1',2.0),('U3.3','C7.1',3),('J3.4','C8.1',2.75),('U1.4','R5.1',2.25)]:
    check(near(a,b)<lim,f'{a} to {b}, pad centers: {near(a,b):.2f} mm')
def separation(v,p):
    x,y=at(v);X,Y=at(p);w,h=k.ToMM(p.GetSize())
    if round(p.GetOrientationDegrees()/90)%2:w,h=h,w
    return math.hypot(max(0,abs(X-x)-w/2),max(0,abs(Y-y)-h/2))-.30
gap=min(separation(v,p) for v in vias for p in board.GetPads() if p.IsOnLayer(k.F_Cu))
check(gap>=.09999,f'Via copper to front pad bounding-box gap >= {gap:.3f} mm (all board vias)')
print(f'INFO  Routed vias {len(vias)}; thinnest track {min(k.ToMM(t.GetWidth()) for t in tracks):.2f} mm; track segments {len(tracks)}')
rootout=root/'outputs'
with open(rootout/'BOM.csv',encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
    check(all(r['MPN'] for r in rows) and sum(int(r['Qty']) for r in rows)==57,'BOM: 57 fitted components, all with MPN (test pads and NPTH not purchased)')
d=rootout/'prototype-fab'
gs=sorted(d.glob('*.gbr')); ds=sorted(d.glob('*.drl'))
check(len(gs)==9 and all('%TF.FileFunction,' in g.read_text() and 'M02*' in g.read_text() for g in gs),'9 X2 Gerbers (4 copper, 2 silk, 2 mask, 1 outline); function metadata and end markers present')
check(len(ds)==2 and all('M30' in x.read_text() for x in ds),'Separate plated and non-plated Excellon files')
# Standard through-drill audit: distinguish plated slots from ordinary vias.
pth=(d/'Blackbox-PTH.drl').read_text()
npth=(d/'Blackbox-NPTH.drl').read_text()
def drill_data(txt):
    tools={k:float(v) for k,v in re.findall(r'^T(\d+)C([0-9.]+)$',txt,re.M)}
    holes=[]
    for line in txt.splitlines():
        if re.fullmatch('T[0-9]+',line):size=tools[line[1:]]
        elif line.startswith('X'):
            path=[(float(x),float(y)) for x,y in re.findall(r'X([-0-9.]+)Y([-0-9.]+)',line)]
            assert len(path)==1 or ('G85' in line and len(path)==2)
            x,y=path[0]; a,b=path[-1]
            assert x==a or y==b
            holes.append((min(x,a),max(x,a),min(y,b),max(y,b),size,round(size+math.dist(path[0],path[-1]),3)))
    return holes
ph=drill_data(pth);nh=drill_data(npth)
vholes=[h for h in ph if h[4]==h[5]]
slots=[h for h in ph if h[4]!=h[5]]
check(len(vholes)==len(vias) and all(h[4]==.30 for h in vholes) and all(k.ToMM(v.GetWidth())==.60 and k.ToMM(v.GetDrillValue())==.30 for v in vias),f'All {len(vias)} round PTH are vias, 0.60/0.30 mm; no drilled EPAD')
check(sorted(h[4:] for h in slots)==[(.6,1.4)]*2+[(.6,1.7)]*2,'J4 plated slots (G85): 2 x 0.60 by 1.40 and 2 x 0.60 by 1.70 mm')
check(sorted(h[4:] for h in nh)==[(.65,.65)]*2+[(2.2,2.2)]*3,'Non-plated: two 0.65 mm locating holes, three 2.20 mm mount holes; no non-plated slots')
def bore(a,b):
    return math.hypot(max(a[0]-b[1],b[0]-a[1],0),max(a[2]-b[3],b[2]-a[3],0))-(a[4]+b[4])/2
for label,a,b,threshold in [('via-via',vholes,vholes,.254),('via-component',vholes,slots+nh,.254),('component-component',slots+nh,slots+nh,.45)]:
    clearance=min(bore(h,k) for h in a for k in b if h is not k)
    check(clearance>=threshold,f'Minimum drill-edge distance {label}: {clearance:.3f} mm')
ep=pads['U1.19']
epvias=[v for v in vias if separation(v,ep)<.31]
check(n('U1.19')=='GND' and ep.GetDrillSize().x==0 and len(epvias)==8 and all(norm(v.GetNetname())=='GND' and separation(v,ep)>.299 for v in epvias),'U1.19 solid SMD GND: eight surrounding GND vias; annulus-to-EPAD gap 0.30 mm')
labels={'5V','G','T','R','L','H','UART','CAN','SD','RESET','BOOT','USB-C DATA'}
functional=[x for x in board.GetDrawings() if isinstance(x,k.PCB_TEXT) and x.GetLayer()==k.F_SilkS and x.GetText() in labels and (x.GetText()!='G' or at(x)[1]>30)]
check({x.GetText() for x in functional}==labels and all(k.ToMM(x.GetTextHeight())>=1 and k.ToMM(x.GetTextThickness())>=.15 for x in functional),'Front GH pin, UART, CAN, SD, USB-C, BOOT and RESET legends >= 1 mm / 0.15 mm; secondary legends smaller')
for g in gs:print('      '+g.name+' : '+g.read_text().split('%TF.FileFunction,')[1].split('*')[0])
for a in sorted(d.iterdir()):print('      '+hashlib.sha256(a.read_bytes()).hexdigest()+'  '+a.name)
print('\nNot a substitute for supplier CAM/DFM, assembly, SI/PI, RF, EMC or full-load bench tests.')
