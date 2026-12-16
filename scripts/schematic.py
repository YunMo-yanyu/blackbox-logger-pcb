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
def cpu(i):
    return pi if i in (1,2,40,41) else ai if i in (3,4,16,17,23,24,36) else ao if i in (7,18,19,20,25,28,29,31,37) else io
ic('WROOM','U',8,21,
 [(i,S3_NAMES[i-1],2*i-22,cpu(i)) for i in range(1,22)],[(i,S3_NAMES[i-1],2*(41-i)-19,cpu(i)) for i in range(22,42)])
ic('Buck','U',6,4,[(4,'VIN',-2,pi),(1,'EN',0,ai),(2,'GND',2,pi)],[(3,'SW',-2,'power_out'),(5,'FB',2,ai)])
ic('CAN','U',6,5,[(1,'D',-3,ai),(2,'GND',-1,pi),(3,'VCC',1,pi),(4,'R',3,ao)],[(8,'Rs',-3,ai),(7,'CANH',-1),(6,'CANL',1),(5,'Vref',3,ao)])
ic('SD','J',5,8,[(1,'DAT2',-7),(2,'DAT3 / CS',-5),(3,'CMD / DI',-3),(4,'VDD',-1,pi),(5,'CLK',1),(6,'VSS',3,pi),(7,'DAT0 / DO',5),(8,'DAT1',7)],[(9,'CD',-4),('SH','SHELL',3)])
ic('GH4','J',4,5,[],[(1,'+5V',-4),(2,'GND',-2),(3,'TX',0),(4,'RX',2),('MP','TAB',4)])
ic('GH2','J',3,3,[],[(1,'L',-2),(2,'H',0),('MP','TAB',2)])
ic('TVS','D',4,2,[(1,'IO1',-1),(2,'IO2',1)],[(3,'COM',0)])
ic('ESD1','D',3,1.5,[(2,'IO',0)],[(1,'GND',0)])
ic('USB_C','J',6,9,
 [(p,t,y) for p,t,y in [('A1','GND',-7),('A4','VBUS',-5),('A5','CC1',-3),('A6','D+',-1),('A7','D-',1),('A8','SBU1',3),('A9','VBUS',5),('A12','GND',7)]],
 [(p,t,y) for p,t,y in [('B1','GND',-7),('B4','VBUS',-5),('B5','CC2',-3),('B6','D+',-1),('B7','D-',1),('B8','SBU2',3),('B9','VBUS',5),('B12','GND',7),('SH','SHIELD',8)]])
ic('SD_Switch','U',4,4,[(1,'VIN',-2,pi),(3,'ON',0,ai),(2,'GND',2,pi)],[(6,'VOUT',-2,'power_out'),(5,'QOD',0),(4,'CT',2)])
ic('RX_Buffer','U',5,4,[(5,'VCC',-2,pi),(2,'A',0,ai),(3,'GND',2,pi)],[(4,'Y',-2,ao),(1,'NC',2)])
ic('RET','Q',3,3,[(1,'IN',0,ai)],[(2,'GND',2,pi),(3,'OUT',-2,'open_collector')])
ic('PortLimit','U',5,4,[(1,'IN',-2,pi),(3,'EN',0,ai),(2,'GND',2,pi)],[(6,'OUT',-2,'power_out'),(5,'ILIM',0),(4,'FAULT_N',2,'open_collector')])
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
 (title_block (title "BLACKBOX  /  UART + CAN data logger") (date "2026-12-14") (rev "H") (company "Hardware prototype  |  42.5 x 43.5 mm  |  4 layers")
 (comment 1 "Bench verification pending. Not a production release.") (comment 2 "Verify JST GH harness pin order before power."))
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
    (in_bom {"no" if isflag or ref.startswith(("H","TP")) else "yes"})(on_board {"no" if isflag else "yes"})(dnp {"yes" if d.get("dnp") else "no"})(uuid {uid(ref)}) {props}
    {ports}
    (instances (project "Blackbox" (path "/{sch_id}" (reference "{ref}")(unit 1)))) )''')
def fan(ref,l=1.5):
    for n,(x,y) in refs[ref].items():
        s=components[ref]['nets'][n]
        if not s:lab(None,x,y);continue
        d=-1 if pins[components[ref]['kind']][n][0]<0 else 1
        wire((x,y),(x+d*l,y));lab(s,x+d*l,y,d)
def row(prefs,xs,y,top,bottom,rail=P):
    for k,x in zip(prefs,xs):
        part(k,x,y)
        wire((x,top),(x,y-2));wire((x,y+2),(x,bottom))
    wire(*[(x,top) for x in xs]);wire(*[(x,bottom) for x in xs])
    for x in xs[1:-1]:dot((x,top),(x,bottom))
    lab(rail,xs[0],top,-1);lab(G,xs[0],bottom,-1)
text('BLACKBOX    /    08',5,8.65,3.0,True)
text('CAN + UART   /   TX AND RX   /   MICROSD   /   2.4 GHz   /   USB-C DATA',53,8.6,1.95,True)
text('REV H     •     HARDWARE ONLY     •     EVT SAMPLE',177,8.6,1.65,True)
panel(5,13,98,44,'01    /    5 V INPUT   +   3.3 V SYNCHRONOUS BUCK')
part('U2',42,29,off=(0,-7,''))
part('D1',14,27);part('L1',57,27);part('C4',22,33);part('C5',87,33)
part('R11',68,31);part('R12',68,37);part('C6',78,31)
wire((11,27),(12,27));lab(V5,11,27,-1)
wire((16,27),(17,27),(18,27));lab(V,18,27)
wire((17,27),(17,24));part('#FLG01',17,24,hide=True);dot((17,27))
wire((22,23.5),(22,27),(26,27),(34,27));lab(V,22,23.5)
part('R33',28,30,90,off=(0,-1.98,''));wire((26,27),(26,30));wire((30,30),(30,29),(34,29))
part('C25',30,35,off=(-1.05,-.55,'right'));wire((30,30),(30,33));wire((30,37),(30,39))
lab('BUCK_EN',30,32,-1)
wire((22,27),(22,31));wire((34,31),(32,31),(32,39))
wire((50,27),(55,27));lab('SW',51,27)
wire((59,27),(68,27),(78,27),(87,27),(92,27));lab(P,92,27)
wire((68,27),(68,29));wire((78,27),(78,29));wire((87,27),(87,31))
wire((87,27),(87,24));part('#FLG02',87,24,hide=True)
wire((50,31),(54,31),(54,34),(68,34),(78,34),(78,33));lab('FB',56,34)
wire((68,33),(68,34),(68,35))
wire((22,35),(22,39),(30,39),(32,39),(45,39),(68,39),(87,39),(87,35))
wire((45,39),(45,37));part('#FLG03',45,37,hide=True)
lab(G,22,39,-1)
dot((22,27),(26,27),(30,30),(30,39),(68,27),(78,27),(87,27),(68,34),(32,39),(45,39),(68,39))
text('VOUT = 0.6 x (1 + 453k / 100k) = 3.318 V nominal',57,21,1.32,True)
text('D1 and D7 form a Schottky OR. Source sharing is possible. No fixed priority. Check drop, inrush and heating.',8,42,1.15)
panel(99,13,160,44,'02    /    POWER + TELEMETRY     •     3.3 V TTL')
part('J1',111,29,off=(0,-8,''));fan('J1')
for n,y in [(13,24),(14,30)]:
    r='R'+str(n);part(r,140,y,90)
    wire((135,y),(138,y));lab(components[r]['nets']['1'],135,y,-1)
    wire((142,y),(146,y));lab(components[r]['nets']['2'],146,y)
for r,x in [('D3',135),('D6',151)]:
    part(r,x,38,off=(0,-3.8,''));fan(r,1)
text('J1  /  TOP VIEW, PORT FACING YOU',102,37,1.21,True);text('5V    GND    TX    RX     →',102,39,1.32)
text('TX / RX from logger. R13 fitted.',102,41.3,1.12)
panel(5,45,71,110,'03    /    ESP32-S3     •     MODULE + STRAPS')
part('U1',24,75,off=(0,-23.5,''));fan('U1',1)
part('R1',47,58);part('R3',60,58)
for x,n in [(47,'EN'),(60,'BOOT')]:
    wire((x,54),(x,56));wire((x,60),(x,62));lab(n,x+1,62);wire((x,62),(x+1,62))
wire((47,54),(60,54));lab(P,47,54,-1)
part('C3',47,66);wire((47,62),(47,64));dot((47,62));wire((47,68),(47,70));lab(G,47,70,-1)
row(['C1','C2'],[47,60],80,76,84)
text('BOOT: GPIO0 low at reset.',44,89,1.23,True)
text('IO46 and IO45: default low.',44,91.4,1.16)
text('Keep IO3 free of external drive.',44,93.8,1.12)
text('PCB ANTENNA    /    6 mm north overhang',8,99,1.3,True)
text('No copper, metal parts, case hardware or cable over the antenna.',8,102,1.15)
text('GND: pins 1, 40 and exposed pad 41. Use controlled preheat for the EPAD.',8,105,1.14)
panel(72,45,118,86,'04    /    MICROSD     •     SPI MODE')
part('J3',103,61,off=(0,-11,''));fan('J3',1)
row(['C8','C9'],[80,86],57,53,61,SDV)
part('R5',83,66,90)
wire((80,66),(81,66));lab('SCK_SRC',80,66,-1)
wire((85,66),(86,66));lab('SD_CLK',86,66)
xs=[78,86,94,102,110]
wire(*[(x,73) for x in xs]);lab(SDV,78,73,-1)
for i,x in enumerate(xs,6):
    r='R'+str(i)
    part(r,x,76);wire((x,73),(x,74));wire((x,78),(x,80))
    if i not in (6,10):dot((x,73))
    lab(components[r]['nets']['2'],x,80)
text('CMD and all four DAT lines biased. Card detect unused.',75,83.5,1.16)
panel(119,45,160,86,'05    /    CLASSICAL CAN     •     TX / RX')
part('R25',154,57);wire((154,54),(154,55));lab(P,154,54)
wire((154,59),(154,61));lab('CAN_STB',154,61,-1)
part('U3',139,57,off=(0,-8,''));fan('U3')
part('J2',126,71,off=(0,-6,''));fan('J2',1)
part('D2',147,71,off=(0,-5,''));fan('D2',1)
row(['C7'],[123],80,77,83)
part('R24',130,80);wire((130,77),(130,78));lab(P,130,77)
wire((130,82),(130,84));lab('CAN_TX',130,84)
text('Rs: IO36 low to run, high to sleep.',134,77,1.22,True)
text('Listen-only by software. No terminator.',134,79.2,1.14)
text('J2: L then H. Use a common reference',134,81.4,1.14)
text('through J1. Not galvanically isolated.',134,83.5,1.14)
panel(72,87,108,110,'07    /    MECHANICAL')
for i,x in enumerate((79,89,99),1):part('H'+str(i),x,97,off=(0,-3.5,''))
text('3 x Ø2.2 mm NPTH. Nylon fasteners.',75,102,1.25,True)
text('42.5 x 43.5 mm PCB  /  42.5 x 49.5 mm with antenna.',75,104.5,1.1)
text('Port access on south side; allow card eject travel.',75,107,1.1)
panel(109,87,160,110,'08    /    USB POWER   +   HOST DETECT')
part('D7',123,98);fan('D7',2)
part('R19',142,96);part('R20',142,102)
wire((142,93),(142,94));lab(VB,142,93)
wire((142,98),(142,99),(142,100));dot((142,99));wire((142,99),(145,99));lab('VBUS_SNS',145,99)
wire((142,104),(142,106));lab(G,142,106)
text('D7 stripe to VIN.',112,103,1.16)
text('Sense raw VBUS, not OR output.',112,106,1.14)
panel(161,13,228,44,'09    /    USB-C     •     USB 2.0 DEVICE, SINK ONLY')
part('J4',179,30,off=(0,-12,''));fan('J4',1.5)
for ref,x,name in [('R17',204,'CC1'),('R18',215,'CC2')]:
    part(ref,x,24)
    wire((x,20),(x,22));lab(name,x,20)
    wire((x,26),(x,28));lab(G,x,28)
for ref,y in [('D4',33),('D5',39)]:
    part(ref,210,y,off=(10,-.6,'left'));fan(ref,1)
text('Device only. No PD or VBUS sourcing.',198,41.6,1.18,True)
def pole(ref,x,y,span=3.5):
    part(ref,x,y)
    for i,h in [(1,-1),(2,1)]:
        wire((x,y+h*2),(x,y+h*span));lab(components[ref]['nets'][str(i)],x,y+h*span)
def horiz(ref,x,y,span=3.5):
    part(ref,x,y,90,off=(0,-2.53,''))
    for i,h in [(1,-1),(2,1)]:
        wire((x+h*2,y),(x+h*span,y));lab(components[ref]['nets'][str(i)],x+h*span,y,h)
panel(161,45,228,86,'10    /    USB FS     •     NATIVE PHY   /   DEVICE ONLY')
horiz('R15',178,55);horiz('R16',178,62)
text('GPIO19: D–    /    GPIO20: D+',196,53,1.32,True)
text('ROM: USB Serial/JTAG',196,56,1.18)
text('Application: USB-OTG device',196,59,1.18)
text('One internal PHY, not concurrent.',196,62,1.18)
text('VBUS_SNS: IO4. Monitor hot plug; disable RF under USB power.',164,68,1.28,True)
text('USB_GRANT: IO38. Assert only for the configured, awake 500 mA profile.',164,71.2,1.15)
text('SD_EN: IO7. Keep low until the storage current budget is available.',164,74.4,1.15)
text('No external USB bridge or commissioning link; no firmware included.',164,77.6,1.15)
text('ROM, cold start, suspend and write transients require host testing.',164,80.8,1.15)
panel(161,87,228,110,'11    /    UART INPUT PROTECTION  +  ROM BOOT CONTROL')
part('U9',177,100,off=(0,-6.8,''));fan('U9',1)
pole('C24',194,100);pole('R32',201,100)
for i,y,n in [(1,97,'EN'),(2,104,'BOOT')]:
    part('SW'+str(i),216,y,off=(0,-2.5,''))
    wire((212,y),(214,y));lab(n,212,y,-1);wire((218,y),(220,y));lab(G,220,y)
text('U9: UMW (C17J) or TI DBV. R13 fitted. Hold BOOT low at reset for ROM USB.',164,108,1.12)
panel(5,112,71,135,'12    /    MICROSD     •     SWITCHED VDD AND BIAS')
part('U8',20,125,off=(0,-6.9,''));fan('U8',1)
pole('C22',35,125);pole('R30',44,125);pole('C23',54,125)
text('Default OFF. Hold IO9–12 high-Z before removing SD power. QOD tied to VOUT.',8,132.2,1.1)
panel(5,136,71,158,'06    /    TEST POINTS     •     3.3 V UART0')
for i,x in enumerate([12,26,40,54],1):
    r='TP'+str(i);part(r,x,147,off=(0,-3.5,''));wire((x,148),(x,150));lab(components[r]['nets']['1'],x,150)
text('Sense only. Do not drive UART0 or inject power at TP2.',8,155,1.2)
panel(72,112,160,136,'14    /    USB CURRENT LIMIT     •     NOT ENUMERATION AUTHORIZATION')
part('U6',86,128,off=(0,-7,''))
wire((79,126),(77,126),(76,126));lab(VB,76,126,-1)
wire((79,128),(77,128));lab('USB_RUN',77,128,-1);wire((77,126),(77,123));part('#FLG04',77,123,hide=True);dot((77,126))
wire((79,130),(77,130));lab(G,77,130,-1)
wire((93,126),(95,126));lab('USB_LIM',95,126)
wire((93,128),(96,128),(96,130));lab('ILIM',94,128)
part('R23',96,132);wire((96,134),(96,135));lab(G,96,135)
lab(None,93,130)
for i,x,n in [(14,113,VB),(12,133,'USB_LIM')]:
    part('C'+str(i),x,128)
    wire((x,123),(x,126));lab(n,x,123)
    wire((x,130),(x,133));lab(G,x,133)
panel(72,137,160,158,'15    /    GH PRESENT: HOLD USB PATH OFF UNTIL GRANTED')
part('Q1',103,149,off=(0,-5.8,''));fan('Q1',1)
part('Q2',143,149,off=(0,-5.8,''));fan('Q2',1)
pole('R21',81,149);pole('R22',120,149)
text('USB alone: cold boot path enabled. GH + USB: host grant releases Q1. Q1/Q2: NPN, 10k/10k.',75,156,1.10)
panel(161,112,228,133,'16    /    PROBES  +  CABLE ORIENTATION')
for i,x in [(5,168),(6,178),(7,187)]:
    ref='TP'+str(i);part(ref,x,123,off=(0,-3.3,''));wire((x,124),(x,126));lab(components[ref]['nets']['1'],x,126)
text('TOP VIEW   /   PORTS FACING YOU',194,119,1.15,True)
text('J1    5V   GND   TX   RX',194,122,1.27)
text('J2    CAN L   CAN H',194,125,1.27)
text('USB only: leave J1.1 open. J1.2 must carry the shared signal ground.',164,130,1.12)
assert not set(components)-set(refs)
put(f'(sheet_instances(path "/" (page "1"))))')
(HW/(NAME+'.kicad_sch')).write_text('\n'.join(out)+'\n')
