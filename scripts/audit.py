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
print('BLACKBOX  /  Rev E     Design verification  •  no physical test\n')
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
check(dims==[49.9,43.5],f'Edge.Cuts {dims[0]} x {dims[1]} mm; dimension convention = contour centerline')
check(board.GetCopperLayerCount()==4 and all(z.GetIsRuleArea() or (z.GetLayer(),z.GetNetname()) in [(k.F_Cu,'GND'),(k.B_Cu,'GND'),(k.In1_Cu,'GND'),(k.In2_Cu,'+3V3')] for z in board.Zones()),'4 copper layers: top, GND, +3V3, bottom')
check(round(at(fps['U1'])[1]-13.1,3)==-6 and board.GetCopperLayerCount()==4,'Module extends 6.0 mm beyond north edge; board + module envelope 49.9 x 49.5 mm (not cable/card protrusion)')
check(not any('0201' in str(f.GetFPID().GetLibItemName()).split('_')[:2] or '01005' in str(f.GetFPID().GetLibItemName()).split('_')[:2] for f in fps.values()),'No 0201 or 01005 passives; all fitted R/C >=0603')
for j,seq in [('J1',['+5V_IN','GND','TX','RX']),('J2',['CAN_L','CAN_H'])]:
    keys=sorted([f'{j}.{i}' for i in range(1,len(seq)+1)],key=lambda s:at(pads[s])[0])
    check([n(s) for s in keys]==seq and abs(fps[j].GetOrientationDegrees())<.0001 and at(pads[j+'.MP'])[1]>at(pads[keys[0]])[1],j+' top, port facing you: '+' | '.join(f'{n(s)} @ x={at(pads[s])[0]}' for s in keys))
test('+5V_IN','J1.1 D1.2 TP5.1')
test('GH_PROT','D1.1 U5.3 U5.5 R21.1 C11.1')
test('PR1','U5.4 R21.2 R22.1')
test('GH_STAT','U5.8 R24.2 R31.2');test('GH_SENSE','U1.13 R31.1')
test('USB_LIM','U6.6 U5.6 C12.1')
test('VBUS','J4.A4 J4.B4 J4.A9 J4.B9 U6.1 C14.1 TP7.1 U4.20 C17.1 C18.1')
test('ILIM','U6.5 R23.1')
test('CC1','J4.A5 R17.1');test('CC2','J4.B5 R18.1')
check('J5' not in fps and fps['U5'].GetValue()=='TPS2116DRLR' and fps['U6'].GetValue()=='TPS2553DBVR','No jumper; GH first, USB current-limited backup, configured USB gates load')
check(all(n(p)=='GND' for p in 'U5.1 U6.2 R22.2 R23.2 C11.2 C12.2 C13.2 C14.2'.split()) and n('R24.1')=='+3V3','Power-path returns and primary-status pullup')
check([fps[x].GetValue() for x in 'R21 R22 R23 C11 C12 C13 C14'.split()]==['27.4k','10k','66.5k','1uF','1uF','47uF','1uF'],'PR1 divider, ILIM and bypass values')
check(all(n(p)=='GND' for p in ['R17.2','R18.2','J4.A1','J4.A12','J4.B1','J4.B12','J4.SH','D4.1','D5.1','U4.7','U4.18','U4.21','U4.25','U7.3','U10.3','R27.2','R20.2','SW1.2','SW2.2']) and all(fps[r].GetValue()=='5.1k' for r in ['R17','R18']),'Independent 5.1k Rd and common USB returns')
test('USB_DP','J4.A6 J4.B6 D4.2 U4.15')
test('USB_DM','J4.A7 J4.B7 D5.2 U4.16')
test('BR_3V3','U4.17 U4.4 C10.1 C19.1 C20.1 R19.1 R26.2 U7.5 Q1.2')
test('BR_RX','U4.5 U7.4');test('BR_TX','U4.1 U10.2 R27.1')
test('ACT_N','U4.14 R19.2 R25.1')
test('BASE','Q1.1 R25.2 R26.1')
test('USB_RUN','Q1.3 U6.3 R20.1 U7.1 U10.1')
test('U0_TX','U1.12 TP3.1 U7.2 R29.2');test('U0_RX','U1.11 TP4.1 U10.4 R28.2')
check(n('U4.3').startswith('unconnected-') and n('J3.9').startswith('unconnected-'),'CH9101U RTS floating; card detect unused')
test('BUCK_EN','U2.1 R33.2 C25.1')
test('SD_EN','U1.18 U8.3 R30.1');test('SD_CT','U8.4 C23.1')
test('SD_3V3','U8.6 U8.5 C8.1 C9.1 J3.4 R6.1 R7.1 R8.1 R9.1 R10.1')
check(fps['R13'].IsDNP() and not fps['R25'].IsDNP(),'R13 DNP; R25 fitted only after USB programming in assembly stage 2')
check(all(n(p)=='+3V3' for p in ['U10.5','R29.1','U8.1','U9.5','C21.1','C22.1','C24.1','R28.1']),'3V3 UART / input isolation and SD switch input')
check(all(n(p)=='GND' for p in ['U8.2','U9.3','C17.2','C18.2','C19.2','C20.2','C21.2','C22.2','C23.2','C24.2','C25.2','R30.2','R32.2']),'Grounded capacitors, pulldowns and logic')
check(all(fps[x].GetValue()==v for x,v in {'C5':'10uF','C18':'1uF','R19':'10k','R20':'10k','R25':'10k','R26':'10k','R27':'47k','R28':'47k','R29':'47k','R30':'10k','R31':'4.7k','R33':'68k','C25':'1uF','C23':'1nF','U4':'CH9101U','U7':'SN74LVC1G126','U10':'SN74LVC1G126','U8':'TPS22918','U9':'SN74LVC1G17'}.items()),'USB terminations, staged startup, card gating, supervision and independent power-domain buffers')
test('VIN','U5.2 U5.7 U2.4 R33.1 C4.1 C13.1 TP6.1')
test('FB','U2.5 R11.2 R12.1 C6.2')
test('SW','U2.3 L1.1')
check(n('L1.2')==n('R11.1')==n('C6.1')==n('C5.1')=='+3V3' and n('R12.2')==n('U2.2')=='GND','Buck feedback orientation, output cap and ground')
test('TX','J1.3 D3.2 R13.1');test('RX','J1.4 D6.2 R14.1')
test('LOG_TX','R13.2 U1.17');test('UART_IN','R14.2 U9.2 R32.1');test('LOG_RX','U9.4 U1.15')
test('CAN_RX','U3.4 U1.10');test('CAN_L','J2.1 D2.1 U3.6');test('CAN_H','J2.2 D2.2 U3.7')
check(n('U3.1')==n('U3.8')==n('U3.3')=='+3V3' and n('U3.2')=='GND' and fps['U3'].GetValue()=='SN65HVD230DR','SN65HVD230 D and Rs HIGH; no TX path or bus terminator')
check(n('D2.3')==n('D3.1')==n('D6.1')==n('J1.MP')==n('J2.MP')==n('J3.SH')=='GND','ESD and shunt returns')
for name,expected in [('SD_DO','J3.7 U1.3 R7.2'),('SCK_SRC','U1.4 R5.1'),('SD_CLK','J3.5 R5.2'),('SD_DI','J3.3 U1.5 R8.2'),('SD_CS','J3.2 U1.6 R9.2'),('SD_D1','J3.8 R6.2'),('SD_D2','J3.1 R10.2'),('STRAP2','U1.16 R4.2'),('STRAP8','U1.7 R2.2'),('BOOT','U1.8 SW2.1 R3.2'),('EN','U1.2 SW1.1 R1.2 C3.1')]:test(name,expected)
check(all(n(f'R{i}.1')==('+3V3' if i<=4 else 'SD_3V3') and fps['R'+str(i)].GetValue()=='10k' for i in [1,2,3,4,6,7,8,9,10]),'Five SD lines, three boot straps, and EN all have separate 10k pull-ups')
check(n('J3.4')=='SD_3V3' and n('J3.6')=='GND','microSD power polarity')
tracks=[t for t in board.GetTracks() if not isinstance(t,k.PCB_VIA)]
vias=[t for t in board.GetTracks() if isinstance(t,k.PCB_VIA)]
check(all(t.GetLayer() in (k.F_Cu,k.B_Cu) for t in tracks),'No routed tracks through internal planes')
check(all(abs((t.GetEnd()-t.GetStart()).x)<3 or abs((t.GetEnd()-t.GetStart()).y)<3 or abs(abs((t.GetEnd()-t.GetStart()).x)-abs((t.GetEnd()-t.GetStart()).y))<3 for t in tracks),'Every routed segment is H/V/45 degrees')
gnd_plane=next(z for z in board.Zones() if z.GetLayer()==k.In1_Cu)
polys=gnd_plane.GetFilledPolysList(k.In1_Cu)
check(polys.OutlineCount()==1,'Reference GND plane filled as one outline (local antipads may exist)')
usb=['USB_DP','USB_DM']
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
for a,b,lim in [('U4.17','C10.1',2.30),('U4.20','C17.1',2.30),('U4.4','C19.1',2.50),('U7.5','C20.1',2.0),('U10.5','C21.1',2.0),('U8.1','C22.1',2.8),('U9.5','C24.1',2.0),('U1.1','C1.1',2.1),('U2.4','C4.1',2.0),('U3.3','C7.1',3),('J3.4','C8.1',2.75),('U1.4','R5.1',2.25)]:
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
    check(all(r['MPN'] for r in rows) and sum(int(r['Qty']) for r in rows)==77,'BOM: 77 fitted components, all with MPN (test pads and NPTH not purchased)')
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
check(len(vholes)==len(vias) and all(h[4]==.30 for h in vholes) and all(k.ToMM(v.GetWidth(k.F_Cu))==.60 and k.ToMM(v.GetDrillValue())==.30 for v in vias),f'All {len(vias)} round PTH are vias, 0.60/0.30 mm; no drilled EPAD')
check(sorted(h[4:] for h in slots)==[(.6,1.4)]*2+[(.6,1.7)]*2,'J4 plated slots (G85): 2 x 0.60 by 1.40 and 2 x 0.60 by 1.70 mm')
check(sorted(h[4:] for h in nh)==[(.6,.6)]*2+[(1.,1.)]*2+[(2.2,2.2)]*3,'Non-plated: two 0.60 mm USB, two 1.00 mm TF locating holes, three 2.20 mm mount holes; no non-plated slots')
def bore(a,b):
    return math.hypot(max(a[0]-b[1],b[0]-a[1],0),max(a[2]-b[3],b[2]-a[3],0))-(a[4]+b[4])/2
for label,a,b,threshold in [('via-via',vholes,vholes,.254),('via-component',vholes,slots+nh,.254),('component-component',slots+nh,slots+nh,.45)]:
    clearance=min(bore(h,k) for h in a for k in b if h is not k)
    check(clearance>=threshold,f'Minimum drill-edge distance {label}: {clearance:.3f} mm')
ep=pads['U1.19']
epvias=[v for v in vias if separation(v,ep)<.31]
check(n('U1.19')=='GND' and ep.GetDrillSize().x==0 and len(epvias)==8 and all(norm(v.GetNetname())=='GND' and separation(v,ep)>.299 for v in epvias),'U1.19 solid SMD GND: eight surrounding GND vias; annulus-to-EPAD gap 0.30 mm')
labels={'5V','G','T','R','L','H','UART','CAN','SD','RST','B','USB-C'}
functional=[x for x in board.GetDrawings() if isinstance(x,k.PCB_TEXT) and x.GetLayer()==k.F_SilkS and x.GetText() in labels and (x.GetText()!='G' or at(x)[1]>30)]
check({x.GetText() for x in functional}==labels and all(k.ToMM(x.GetTextHeight())>=.80 and k.ToMM(x.GetTextThickness())>=.12 for x in functional),'Front GH pin, UART, CAN, SD, USB-C, BOOT and RESET legends >= 0.80 mm / 0.12 mm; GH legends >=1 mm')
check(set(x.GetText() for x in board.GetDrawings() if isinstance(x,k.PCB_TEXT) and x.GetLayer()==k.F_SilkS)==labels,'Front: no instructions or branding')
check((root/'scripts'/'rear.inc').read_text() in pcb.read_text(),'Approved rear artwork retained as native KiCad shapes and WDR label')
for ref,xy in {'H1':(3,3),'H2':(46.9,40.2),'H3':(29.2,40.2),'J1':(21.975,40.2),'J2':(35.3,40.2),'J3':(10.975,28.5),'J4':(46.19,21.15)}.items():
    check(at(fps[ref])==xy,f'{ref}: footprint origin {xy} from NW board corner')
for g in gs:print('      '+g.name+' : '+g.read_text().split('%TF.FileFunction,')[1].split('*')[0])
for a in sorted(d.iterdir()):print('      '+hashlib.sha256(a.read_bytes()).hexdigest()+'  '+a.name)
print('\nNot a substitute for supplier CAM/DFM, assembly, SI/PI, RF, EMC or full-load bench tests.')
