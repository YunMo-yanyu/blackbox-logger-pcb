"""Native KiCad schematic, with a self-contained symbol library. Units are 100 mil."""
from design import *
import json,math
def q(s):return json.dumps(s,ensure_ascii=False)
def mm(a):return str(round(a*2.54,5))
def point(x,y):return mm(x)+' '+mm(y)
def fx(size=1.1,j='',hide=False,b=False):
    return f'(effects (font (size {size} {size}) {"(bold yes)" if b else ""}) '+(f'(justify {j})' if j else '')+(' (hide yes)' if hide else '')+')'
def prop(k,v,x,y,h=False,j='',f=1.14):
    return f'(property "{k}" {q(v)} (at {point(x,y)} 0) {fx(f,j,h)})'
def rect(x1,y1,x2,y2,w=.254,fill='background'):
    return f'(rectangle (start {point(x1,y1)}) (end {point(x2,y2)}) (stroke (width {w}) (type default)) (fill (type {fill})))'
def poly(*pts,w=.254):
    return '(polyline (pts '+''.join('(xy '+point(x,y)+')' for x,y in pts)+f') (stroke (width {w})(type default))(fill(type none)))'
def circ(x,y,r,w=.23):
    return f'(circle (center {point(x,y)})(radius {mm(r)})(stroke(width {w})(type default))(fill (type none)))'
lib={};pins={};refs={}
def symbol(kind,prefix,art,ports,small=False,power=False):
    lib[kind]=f'''(symbol "%%%{kind}" (pin_numbers {"(hide yes)" if small else ""}) (pin_names (offset 0.76) {"(hide yes)" if small else ""})
      (exclude_from_sim no)(in_bom {"no" if power else "yes"})(on_board {"no" if power else "yes"})
      {prop('Reference',prefix,0,3)} {prop('Value',kind,0,-3)} {prop('Footprint','',0,0,True)} {prop('Datasheet','',0,0,True)}
      (symbol "{kind}_0_1" {art})
      (symbol "{kind}_1_1" '''
    pins[kind]={}
    for num,name,dx,dy,angle,typ,l in ports:
        lib[kind]+=f'(pin {typ} line (at {point(dx,-dy)} {angle}) (length {mm(l)}) (name {q(name)} {fx(1.12)}) (number "{num}" {fx(1.03)}))\n'
        pins[kind][str(num)]=(dx,dy)
    lib[kind]+= '))'
def ic(kind,r,w,h,L,R):
    ports=[]
    for side,group in [(-1,L),(1,R)]:
        for a in group:
            num,name,dy,*kindpin=a
            ports.append((num,name,side*(w+2),dy,0 if side<0 else 180,kindpin[0] if kindpin else 'passive',2))
    symbol(kind,r,rect(-w,h,w,-h),ports)
pi='power_in';ai='input';ao='output';io='bidirectional'
ic('WROOM','U',8,10,
 [(1,'3V3',-8,pi),(2,'EN',-6,ai),(3,'IO4',-4,io),(4,'IO5',-2,io),(5,'IO6',0,io),(6,'IO7',2,io),(7,'IO8',4,io),(8,'IO9',6,io),(9,'GND',8,pi)],
 [(18,'IO0',-8,io),(17,'IO1',-6,io),(16,'IO2',-4,io),(15,'IO3',-2,io),(14,'IO19',0,io),(13,'IO18',2,io),(12,'IO21_TX0',4,ao),(11,'IO20_RX0',6,ai),(10,'IO10',8,io),(19,'GND_EP',9,pi)])
ic('Buck','U',6,4,[(4,'VIN',-2,pi),(1,'EN',0,ai),(2,'GND',2,pi)],[(3,'SW',-2,'power_out'),(5,'FB',2,ai)])
ic('CAN','U',6,5,[(1,'D',-3,ai),(2,'GND',-1,pi),(3,'VCC',1,pi),(4,'R',3,ao)],[(8,'Rs',-3,ai),(7,'CANH',-1),(6,'CANL',1),(5,'Vref',3,ao)])
ic('SD','J',5,8,[(1,'DAT2',-7),(2,'DAT3 / CS',-5),(3,'CMD / DI',-3),(4,'VDD',-1,pi),(5,'CLK',1),(6,'VSS',3,pi),(7,'DAT0 / DO',5),(8,'DAT1',7)],[(9,'CD-A',-4),(10,'CD-B',-2),('SH','SHELL',3)])
ic('GH4','J',4,5,[],[(1,'+5V',-4),(2,'GND',-2),(3,'TX',0),(4,'RX',2),('MP','TAB',4)])
ic('GH2','J',3,3,[],[(1,'L',-2),(2,'H',0),('MP','TAB',2)])
ic('TVS','D',4,2,[(1,'IO1',-1),(2,'IO2',1)],[(3,'COM',0)])
ic('ESD1','D',3,1.5,[(2,'IO',0)],[(1,'GND',0)])
ic('USB_C','J',6,9,
 [(p,t,y) for p,t,y in [('A1','GND',-7),('A4','VBUS',-5),('A5','CC1',-3),('A6','D+',-1),('A7','D-',1),('A8','SBU1',3),('A9','VBUS',5),('A12','GND',7)]],
 [(p,t,y) for p,t,y in [('B1','GND',-7),('B4','VBUS',-5),('B5','CC2',-3),('B6','D+',-1),('B7','D-',1),('B8','SBU2',3),('B9','VBUS',5),('B12','GND',7),('SH','SHIELD',8)]])
ic('USB_Switch','U',6,6,[(4,'D+',-4),(6,'D-',-2),(1,'S',0,ai),(9,'OE_N',2,ai),(5,'GND',4,pi)],[(2,'D1+',-4),(8,'D1-',-2),(3,'D2+',0),(7,'D2-',2),(10,'VCC',4,pi)])
ic('AutoMux','U',5,5,[(3,'VIN1',-3,pi),(5,'MODE',-1,ai),(4,'PR1',1,ai),(6,'VIN2',3,pi)],[(2,'OUT',-3,'power_out'),(7,'OUT',-1),(8,'ST',1,'open_collector'),(1,'GND',3,pi)])
ic('PortLimit','U',5,4,[(1,'IN',-2,pi),(3,'EN',0,ai),(2,'GND',2,pi)],[(6,'OUT',-2,'power_out'),(5,'ILIM',0),(4,'FAULT_N',2,'open_collector')])
ic('NMOS','Q',3,3,[(1,'G',0,ai)],[(3,'D',-2),(2,'S',2)])
symbol('Button','SW',circ(-.95,0,.13)+circ(.95,0,.13)+poly((-.95,.38),(.95,.38))+poly((0,.38),(0,.95)),[(1,'~',-2,0,0,'passive',.9),(2,'~',2,0,180,'passive',.9)],True)
vp=[(1,'~',0,-2,270,'passive',1),(2,'~',0,2,90,'passive',1)]
hp=[(1,'~',-2,0,0,'passive',1),(2,'~',2,0,180,'passive',1)]
symbol('R','R',rect(-.39,1,.39,-1,.25,'none'),vp,True)
symbol('C','C',poly((-.72,.18),(.72,.18),w=.42)+poly((-.72,-.18),(.72,-.18),w=.42)+poly((0,1),(0,.18),(0,1))+poly((0,-1),(0,-.18),(0,-1)),vp,True)
symbol('L','L',''.join(f'(arc (start {point(x,0)})(mid {point(x+.25,.25)})(end {point(x+.5,0)})(stroke(width .24)(type default))(fill(type none)))' for x in [-1,-.5,0,.5]),hp,True)
symbol('Schottky','D',poly((-1,0),(1,0))+poly((-.55,.64),(.55,0),(-.55,-.64),(-.55,.64))+poly((.9,.45),(.9,.65),(.55,.65),(.55,-.65),(.2,-.65),(.2,-.45)),[(1,'K',2,0,180,'passive',1),(2,'A',-2,0,0,'passive',1)],True)
symbol('TP','TP',circ(0,.36,.36),[(1,'~',0,1,90,'passive',1)],True)
symbol('Hole','H',circ(0,0,.88,.7)+circ(0,0,.4),[],True)
symbol('Supply','\x23FLG',poly((0,0),(-.9,.48),(0,.96),(.9,.48),(0,0)),[(1,'~',0,0,90,'power_out',0)],True,True)
(HW/'Blackbox.kicad_sym').write_text('(kicad_symbol_lib (version 20231120)(generator "kicad_symbol_editor")\n'+'\n'.join(v.replace('%%%','') for v in lib.values())+'\n)\n')
(HW/'sym-lib-table').write_text('(sym_lib_table\n (version 7) (lib (name "Blackbox")(type "KiCad")(uri "${KIPRJMOD}/Blackbox.kicad_sym")(options "")(descr "Blackbox hardware symbols"))\n)\n')
out=[];put=out.append
put(f'''(kicad_sch (version 20231120) (generator "eeschema")
 (uuid {sch_id}) (paper "A2")
 (title_block (title "BLACKBOX  /  UART + CAN data logger") (date "2026-12-14") (rev "C") (company "Hardware prototype  |  49.9 x 37.5 mm  |  4 layers")
 (comment 1 "Bench verification pending. Not a production release.") (comment 2 "MC02 cable: check P13 against your actual board before power."))
 (lib_symbols '''+'\n'.join(v.replace('%%%','Blackbox:') for v in lib.values())+')')
def uid2():return uid('s'+str(len(out)))
def text(s,x,y,h=1.24,b=False):
    put(f'(text {q(s)} (exclude_from_sim no)(at {point(x,y)} 0) {fx(h,"left",b=b)} (uuid {uid2()}))')
def panel(x,y,r,b,title):
    put(f'(rectangle (start {point(x,y)})(end {point(r,b)})(stroke(width .24)(type solid)(color 108 141 153 1))(fill(type none))(uuid {uid2()}))')
    put(f'(rectangle (start {point(x,y)})(end {point(r,y+3.6)})(stroke(width .22)(type solid)(color 108 141 153 1))(fill(type color)(color 228 240 242 1))(uuid {uid2()}))')
    text(title,x+1.6,y+1.8,1.64,True)
def wire(*points):
    for a,b in zip(points,points[1:]):
        if a==b:continue
        put(f'(wire (pts (xy {point(*a)})(xy {point(*b)}))(stroke(width 0)(type default))(uuid {uid2()}))')
def dot(*pts):
    for x,y in pts:put(f'(junction (at {point(x,y)})(diameter 0)(color 0 0 0 0)(uuid {uid2()}))')
def lab(n,x,y,d=1):
    if n is None:
        put(f'(no_connect(at {point(x,y)})(uuid {uid2()}))');return
    tag='global_label' if n in (P,G) else 'label'
    shape='(shape bidirectional)' if tag=='global_label' else ''
    a={1:0,-1:180,2:90,-2:270}[d]
    just=('left' if d>0 else 'right')+(' bottom' if tag=='label' else '')
    put(f'({tag} {q(n)} {shape}(at {point(x,y)} {a}) {fx(1.14,just)} (uuid {uid2()}))')
def part(ref,x,y,a=0,off=None,hide=False):
    isflag=ref[0]=='#'
    d=components[ref] if not isflag else dict(kind='Supply',val='PWR_FLAG',nets={'1':None},fp='',mpn='',source='')
    kind=d['kind']
    assert ref not in refs
    refs[ref]={}
    for num,(dx,dy) in pins[kind].items():
        X,Y={0:(dx,dy),90:(dy,-dx),-90:(-dy,dx),180:(-dx,-dy)}[a]
        refs[ref][num]=(x+X,y+Y)
    if off is None:
        if kind in ('C','R') and a==0:off=(1.1,-.55,'left')
        else:off=(0,-2.8,'')
    xx,yy,j=off;xx+=x;yy+=y
    props=prop('Reference',ref,xx,yy,hide,j,1.19)+prop('Value',d['val'],xx,yy+1.15,hide,j,1.15)+prop('Footprint',d['fp'],x,y,True)+prop('Datasheet',d['source'],x,y,True)
    if not isflag and d['mpn']!='—':props+=prop('MPN',d['mpn'],x,y,True)
    if a==90:props=props.replace(' 0) (effects',' 90) (effects')
    ports=' '.join(f'(pin "{z}" (uuid {uid(ref+":"+z)}))' for z in pins[kind])
    assert set(d['nets'])==set(pins[kind]),(ref,d['nets'],pins[kind])
    put(f'''(symbol (lib_id "Blackbox:{kind}") (at {point(x,y)} {a%360})(unit 1)(exclude_from_sim no)
    (in_bom {"no" if isflag or ref.startswith(("H","TP")) else "yes"})(on_board {"no" if isflag else "yes"})(dnp no)(uuid {uid(ref)}) {props}
    {ports}
    (instances (project "Blackbox" (path "/{sch_id}" (reference "{ref}")(unit 1)))) )''')
def fan(ref,l=1.5):
    for n,(x,y) in refs[ref].items():
        s=components[ref]['nets'][n]
        if not s:lab(None,x,y);continue
        d=-1 if pins[components[ref]['kind']][n][0]<0 else 1
        wire((x,y),(x+d*l,y));lab(s,x+d*l,y,d)
def row(prefs,xs,y,top,bottom):
    for k,x in zip(prefs,xs):
        part(k,x,y)
        wire((x,top),(x,y-2));wire((x,y+2),(x,bottom))
    wire(*[(x,top) for x in xs]);wire(*[(x,bottom) for x in xs])
    for x in xs[1:-1]:dot((x,top),(x,bottom))
    lab(P,xs[0],top,-1);lab(G,xs[0],bottom,-1)
text('BLACKBOX    /    03',5,8.65,3.0,True)
text('PASSIVE CAN   +   UART   /   MICROSD   /   2.4 GHz   /   USB-C DATA',53,8.6,1.95,True)
text('REV C     •     HARDWARE ONLY     •     EVT SAMPLE',177,8.6,1.65,True)
panel(5,13,98,44,'01    /    5 V INPUT   +   3.3 V SYNCHRONOUS BUCK')
part('U2',42,29,off=(0,-7,''))
part('D1',14,27);part('L1',57,27);part('C4',26,33);part('C5',87,33)
part('R11',68,31);part('R12',68,37);part('C6',78,31)
wire((11,27),(12,27));lab(V5,11,27,-1)
wire((16,27),(17,27),(18,27));lab('GH_PROT',18,27)
wire((17,27),(17,24));part('#FLG01',17,24,hide=True);dot((17,27))
wire((25,27),(26,27),(32,27),(34,27));lab(V,25,27,-1)
wire((32,27),(32,29),(34,29));wire((26,27),(26,31));wire((34,31),(32,31),(32,39))
wire((50,27),(55,27));lab('SW',51,27)
wire((59,27),(68,27),(78,27),(87,27),(92,27));lab(P,92,27)
wire((68,27),(68,29));wire((78,27),(78,29));wire((87,27),(87,31))
wire((87,27),(87,24));part('#FLG02',87,24,hide=True)
wire((50,31),(54,31),(54,34),(68,34),(78,34),(78,33));lab('FB',56,34)
wire((68,33),(68,34),(68,35))
wire((26,35),(26,39),(32,39),(45,39),(68,39),(87,39),(87,35))
wire((45,39),(45,37));part('#FLG03',45,37,hide=True)
lab(G,26,39,-1)
dot((26,27),(32,27),(68,27),(78,27),(87,27),(68,34),(32,39),(45,39),(68,39))
text('VOUT = 0.6 x (1 + 453k / 100k) = 3.318 V nominal',57,21,1.32,True)
text('D1 protects GH polarity. U5 selects GH_PROT or USB_LIM to drive VIN. Buck rating is not the connector budget.',8,42,1.15)
panel(99,13,160,44,'02    /    POWER + TELEMETRY     •     3.3 V TTL')
part('J1',111,29,off=(0,-8,''));fan('J1')
for n,y in [(13,24),(14,30)]:
    r='R'+str(n);part(r,140,y,90)
    wire((135,y),(138,y));lab(components[r]['nets']['1'],135,y,-1)
    wire((142,y),(146,y));lab(components[r]['nets']['2'],146,y)
part('D3',140,38,off=(0,-5,''));fan('D3')
text('J1  /  TOP VIEW, PORT FACING YOU',102,37,1.21,True);text('5V    GND    TX    RX     →',102,39,1.32)
text('TX/RX are logger directions.',102,41.3,1.12)
panel(5,45,71,86,'03    /    ESP32-C3     •     MODULE, RESET & BOOT STRAPS')
part('U1',23,64,off=(0,-13,''));fan('U1',2)
for i,x,n in [(1,43,'EN'),(2,49,'STRAP8'),(3,56,'BOOT'),(4,63,'STRAP2')]:
    part('R'+str(i),x,57)
    wire((x,53),(x,55));wire((x,59),(x,61))
    lab(n,x+1.5 if i==1 else x,61);
    if i==1:wire((x,61),(x+1.5,61));dot((x,61))
wire((43,53),(49,53),(56,53),(63,53));dot((49,53),(56,53));lab(P,43,53,-1)
part('C3',43,65);wire((43,61),(43,63));wire((43,67),(43,69));lab(G,43,69,-1)
text('IO9 low on reset: ROM loader',49,65,1.18,True)
text('IO8 and IO2 remain pulled high.',49,67,1.13)
text('IO18 = USB D-; IO19 = USB D+.',49,69,1.13)
row(['C1','C2'],[45,54],77,74,80)
text('Local bypass',44,72,1.2,True)
text('PCB ANTENNA',8,79,1.3,True)
text('Overhang 6 mm north. No enclosure metal, cables or copper over antenna.',8,81.5,1.14)
text('EPAD is GND. Hand build: solder perimeter and pin 9; EPAD optional per Espressif.',8,83.6,1.13)
panel(72,45,118,86,'04    /    MICROSD     •     SPI MODE')
part('J3',103,61,off=(0,-11,''));fan('J3',1)
row(['C8','C9'],[78,84],57,53,61)
part('R5',83,66,90)
wire((80,66),(81,66));lab('SCK_SRC',80,66,-1)
wire((85,66),(86,66));lab('SD_CLK',86,66)
xs=[78,86,94,102,110]
wire(*[(x,73) for x in xs]);lab(P,78,73,-1)
for i,x in enumerate(xs,6):
    r='R'+str(i)
    part(r,x,76);wire((x,73),(x,74));wire((x,78),(x,80))
    if i not in (6,10):dot((x,73))
    lab(components[r]['nets']['2'],x,80)
text('CMD and all four DAT lines biased. Detect contacts unused.',75,83.5,1.16)
panel(119,45,160,86,'05    /    CLASSICAL CAN     •     RX ONLY')
part('U3',139,57,off=(0,-8,''));fan('U3')
part('J2',126,71,off=(0,-6,''));fan('J2',1)
part('D2',147,71,off=(0,-5,''));fan('D2',1)
row(['C7'],[127],80,77,83)
text('Rs = HIGH disables the driver.',134,77,1.22,True)
text('D = HIGH. No TX path. No termination.',134,79.2,1.14)
text('J2: L then H. Use a common reference',134,81.4,1.14)
text('through J1. Not galvanically isolated.',134,83.5,1.14)
panel(5,87,71,110,'06    /    PROGRAM & TEST     •     3.3 V UART0')
for i,x in enumerate([11,24,37,50],1):
    r='TP'+str(i);part(r,x,97,off=(0,-3.5,''));wire((x,98),(x,100));lab(components[r]['nets']['1'],x,100)
text('Cross adapter TX/RX to U0_RX/U0_TX. Common GND. TP2 is a sense point, not an input.',8,104,1.2)
text('For download, hold BOOT low and pulse EN low. Release BOOT after reset. Power is automatic.',8,107,1.2)
panel(72,87,108,110,'07    /    MECHANICAL')
for i,x in enumerate((79,89,99),1):part('H'+str(i),x,97,off=(0,-3.5,''))
text('3 x Ø2.2 mm NPTH. Nylon fasteners.',75,102,1.25,True)
text('49.9 x 37.5 mm PCB  /  49.9 x 43.5 mm with antenna.',75,104.5,1.1)
text('Port access on south side; allow card eject travel.',75,107,1.1)
panel(109,87,160,110,'08    /    AUTOMATIC PRIORITY     •     GH FIRST')
part('U5',124,101,off=(0,-8,''));fan('U5',1)
for ref,x,start,end in [('R21',140,'GH_PROT','PR1'),('R22',147,'PR1',G),('R24',154,P,'GH_STAT')]:
    part(ref,x,100)
    wire((x,95),(x,98));lab(start,x,95)
    wire((x,102),(x,104));lab(end,x,104)
text('PR1 threshold ~3.74 V on GH_PROT. ST high = primary selected.',111,108,1.10)
panel(161,13,228,44,'09    /    USB-C     •     USB 2.0 DEVICE, SINK ONLY')
part('J4',179,30,off=(0,-12,''));fan('J4',1.5)
for ref,x,name in [('R17',204,'CC1'),('R18',215,'CC2')]:
    part(ref,x,24)
    wire((x,20),(x,22));lab(name,x,20)
    wire((x,26),(x,28));lab(G,x,28)
for ref,y in [('D4',33),('D5',39)]:
    part(ref,210,y,off=(10,-.6,'left'));fan(ref,1)
text('Device only. No PD or VBUS sourcing.',198,41.6,1.18,True)
panel(161,45,228,86,'10    /    USB PATH     •     HARDWARE DISCONNECT WITH VBUS ABSENT')
part('U4',206,60,off=(0,-9,''));fan('U4')
for ref,x,y,start,end in [('R15',175,55,'USB_DP_SRC','USB_DP_SW'),('R16',175,61,'USB_DM_SRC','USB_DM_SW')]:
    part(ref,x,y,90);wire((x-4,y),(x-2,y));wire((x+2,y),(x+4,y));lab(start,x-4,y,-1);lab(end,x+4,y)
part('Q1',185,75,off=(0,-6,''))
wire((170,75),(174,75),(180,75));lab('VBUS',170,75,-1);dot((174,75))
part('R20',174,79);wire((174,75),(174,77));wire((174,81),(174,83));lab(G,174,83,-1)
wire((190,73),(196,73),(200,73));lab('USB_OE_N',200,73);dot((196,73))
wire((190,77),(196,77));lab(G,196,77)
part('R19',196,70);wire((196,72),(196,73));lab(P,196,68,-1)
row(['C10'],[217],76,72,80)
text('S = 0.    OE_N = 0: pass D1.    OE_N = 1: isolate both conductors.',184,83,1.22,True)
panel(161,87,228,110,'11    /    BOOT CONTROL     •     NORMALLY OPEN')
for i,x,n in [(1,177,'EN'),(2,207,'BOOT')]:
    part('SW'+str(i),x,97,off=(0,-4,''))
    wire((x-6,97),(x-2,97));lab(n,x-6,97,-1);wire((x+2,97),(x+6,97));lab(G,x+6,97)
text('Enter ROM: hold BOOT, tap RESET, release BOOT.  After flashing: tap RESET alone.',164,103,1.28,True)
text('EN is active high; BOOT = IO9. Native USB is fixed-function Serial/JTAG, not USB mass storage.',164,106.5,1.19)
panel(5,112,71,158,'12    /    CABLE MAP     •     LOGGER VIEW')
text('TOP SIDE     /     BOTH GH OPENINGS TOWARDS YOU',8,120,1.45,True)
for i,st in enumerate(['J1.1     +5 V in       —     P13.1     5 V shared supply','J1.2     GND           —     P13.2     GND','J1.3     TX            →     P13.3     UART7 RX / PE07','J1.4     RX            ←     P13.4     UART7 TX / PE08']):
    text(st,8,125+4*i,1.48)
text('Verify by function and continuity, not wire colors or plug orientation.',8,142,1.25,True)
text('J2.1     CAN L         /         J2.2     CAN H',8,147,1.44,True)
text('Existing terminated bus, short stub. J2 has no ground.',8,151,1.25)
text('Shared reference via J1 required even on USB power.',8,154,1.25)
panel(72,112,160,158,'13    /    USB INPUT LIMIT     •     MUX DECOUPLING AND PROBES')
part('U6',86,128,off=(0,-7,''))
wire((79,126),(77,126),(76,126));lab(VB,76,126,-1)
wire((77,126),(77,128),(79,128));wire((77,126),(77,123));part('#FLG04',77,123,hide=True);dot((77,126))
wire((79,130),(77,130));lab(G,77,130,-1)
wire((93,126),(95,126));lab('USB_LIM',95,126)
wire((93,128),(96,128),(96,130));lab('ILIM',94,128)
part('R23',96,132);wire((96,134),(96,135));lab(G,96,135)
lab(None,93,130)
for i,x,n in [(14,106,VB),(12,119,'USB_LIM'),(11,132,'GH_PROT'),(13,145,V)]:
    part('C'+str(i),x,128)
    wire((x,123),(x,126));lab(n,x,123)
    wire((x,130),(x,133));lab(G,x,133)
for i,x in [(5,111),(6,127),(7,142)]:
    ref='TP'+str(i);part(ref,x,140,off=(0,-3,''));wire((x,141),(x,143));lab(components[ref]['nets']['1'],x,143)
text('VBUS only',75,139,1.3,True)
text('R23: 397 mA nominal',75,142,1.16)
text('No CC current negotiation. USB for flashing / light loads only. Confirm allowed current before enabling loads.',75,148,1.18)
text('GH primary: D1 → U5. USB backup: U6 → U5. U5 output: C13 + C4. Both paths share GND.',75,151.5,1.18)
text('No promise of uninterrupted transfer. Probe VIN and 3V3 during hot plug and stored-data writes.',75,155,1.18)
panel(161,112,228,133,'14    /    BRING-UP     •     UNTESTED HARDWARE')
text('Inspect fine-pitch pads and check source separation first.',164,120,1.3,True)
text('Validate the buck rail and reset with a current-limited supply.',164,124,1.24)
text('Then verify USB both ways, UART loopback fixture and passive CAN.',164,128,1.24)
assert not set(components)-set(refs)
put(f'(sheet_instances(path "/" (page "1"))))')
(HW/(NAME+'.kicad_sch')).write_text('\n'.join(out)+'\n')
