"""Regenerate the Rev H change map from the checked PCB. No device renders or schematic artwork are embedded."""
from pathlib import Path
import pcbnew as k, math,hashlib
from html import escape
root=Path(__file__).resolve().parents[1]
fn=root/'hardware/Blackbox.kicad_pcb'
b=k.LoadBoard(str(fn))
W,H=1580,1400
ink='#102a34';sub='#48606a'; paper='#f6f6ed'
L=['<svg xmlns="http://www.w3.org/2000/svg" width="1580" height="1400" viewBox="0 0 1580 1400"><defs><clipPath id="port"><rect x="58" y="220" width="793" height="993" rx="20"/></clipPath></defs>']
def rect(x,y,w,h,c,r=0,outline='none',s=0):
 L.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{outline}" stroke-width="{s}"/>')
def tx(x,y,v,h=28,c=ink,bold=False,anchor='start',font='Noto Sans CJK SC'):
 L.append(f'<text x="{x}" y="{y}" font-family="{font}, sans-serif" font-size="{h}" font-weight="{700 if bold else 400}" fill="{c}" text-anchor="{anchor}">{escape(v)}</text>')
def line(ax,ay,bx,by,col,width=3,dash=False):
 d=' stroke-dasharray="10,7"' if dash else ''
 L.append(f'<path d="M{ax} {ay} L{bx} {by}" stroke="{col}" stroke-width="{width}" stroke-linecap="round" fill="none"{d}/>')
def circ(x,y,r,c,stroke='none',w=1):
 L.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{stroke}" stroke-width="{w}"/>')
def center(c,xy,v,rs=21):
 x,y=xy;circ(x,y,rs,c,'#132e33',3);tx(x,y+9,v,26,ink,True,'middle')
scale=34.25
def pt(x,y):return (59+(x-19.45)*scale,220+(y-13.35)*scale)
def p(v):
 x,y=k.ToMM(v);return pt(x-120,y-80)
def net(t):return t.GetNetname().removeprefix('/')
violet='#d4a3ff';gold='#ffd15c';aqua='#6ae7cd'
colors={'RX':aqua,'UART_IN':aqua,'LOG_RX':gold}
rect(0,0,W,H,paper)
tx(59,61,'BLACKBOX    /    REV G  →  REV H',28,sub,True)
tx(59,142,'U9 选型和装配方向',63,ink,True)
tx(1517,67,'42.5 × 43.5 mm    ·    4 层',26,sub,False,'end')
tx(1517,142,'装配定位图    /    未经实板验证',27,sub,True,'end')
line(60,180,1519,180,'#b5c2bc',2)
L.append('<g clip-path="url(#port)">')
rect(58,220,793,993,'#19383e')
for iy in range(14,43,2):
 line(*pt(19.45,iy),*pt(42.5,iy),'#24474c',1.3)
for ix in range(20,43,2):
 line(*pt(ix,13.35),*pt(ix,42.5),'#24474c',1.3)
for active in (False,True):
 for t in b.GetTracks():
  if isinstance(t,k.PCB_VIA) or (net(t) in colors)!=active: continue
  a,c=p(t.GetStart()),p(t.GetEnd());back=t.GetLayer()==k.B_Cu
  col=colors.get(net(t),'#466365' if not back else '#34565a')
  w=scale*k.ToMM(t.GetWidth())
  if active:line(*a,*c,'#19383e',w+4)
  line(*a,*c,col,w,active and back)
for f in b.GetFootprints():
 ref=f.GetReference()
 for pad in f.Pads():
  if not pad.IsOnLayer(k.F_Cu):continue
  x,y=p(pad.GetPosition());w,h=k.ToMM(pad.GetSize())
  if round(pad.GetOrientationDegrees()/90)%2:w,h=h,w
  w*=scale;h*=scale;c=colors.get(net(pad),'#698285')
  if ref=='U9' and pad.GetNumber() not in ('2','4'):c=paper
  if ref.startswith('H') or ref.startswith('TP'):circ(x,y,w/2,'#0c222b' if ref.startswith('H') else c)
  else:rect(x-w/2,y-h/2,w,h,c,3)
for t in b.GetTracks():
 if not isinstance(t,k.PCB_VIA):continue
 x,y=p(t.GetPosition());col=colors.get(net(t),'#506f73')
 circ(x,y,scale*.3,col);circ(x,y,scale*.15,'#0c222b')
def mark(ref,c,dw,dh):
 f=b.FindFootprintByReference(ref)
 x,y=p(f.GetPosition());rect(x-scale*dw/2,y-scale*dh/2,scale*dw,scale*dh,'none',7,c,3)
 return x,y
x,y=mark('U9',gold,3.16,4.25)
tx(x,y+9,'U9',29,paper,True,'middle')
t=b.FindFootprintByReference('U9')
for pad in t.Pads():
 xx,yy=p(pad.GetPosition())
 lab=pad.GetNumber()
 if lab=='1':circ(xx,yy,6,ink)
 tx(xx,yy+(52 if int(lab)<4 else -34),lab,22,paper,True,'middle')
x,y=mark('R14',aqua,1.63,3.27)
tx(x-40,y+8,'R14',24,paper,True,'end')
tx(*pt(27.4,15.05),'ESP32-S3',27,paper,True,'middle')
tx(*pt(24.1,40.9),'J1   /   RX',26,aqua,True,'middle')
tx(*pt(35.35,40.9),'J2   /   CAN',25,paper,True,'middle')
L.append('</g>')
tx(900,276,'U9   /   串口接收缓冲器',37,ink,True)
tx(900,346,'UMW  SN74LVC1G17DBVR',35,ink,True)
tx(900,408,'认准 SOT-23-5，顶标 C17J。',29,sub)
tx(900,461,'TI 同料号可用同一焊盘，二选一。',29,sub)
tx(900,515,'不能买成 DCKR 或 DRYR。',29,sub)
line(900,565,1519,565,'#b5c2bc',2)
tx(900,632,'引脚和方向',36,ink,True)
tx(900,697,'1   NC       2   A        3   GND',29,ink,True)
tx(900,748,'4   Y          5   VCC',29,ink,True)
tx(900,823,'青色：J1 的 RX 经 R14 进入 A。',28,sub)
tx(900,877,'黄色：Y 连到主控 GPIO21。',28,sub)
line(900,928,1519,928,'#b5c2bc',2)
tx(900,998,'其它物料',36,ink,True)
tx(900,1068,'D1、D7 仍用 B140HW-7。',29,sub)
tx(900,1120,'J1、J2、J3 用手头的同型号料。',29,sub)
tx(900,1174,'已有 TI 版 U9 也不必拆换。',29,sub)
tx(59,1253,'顶面局部：实线为正面，虚线为背面；圆点标注 U9 的 1 脚。',24,sub)
line(60,1283,1519,1283,'#b5c2bc',2)
tx(59,1346,'本版已调整主控旁 C1、C2 的布局。63 件全部实装。',33,ink,True)
L.append('</svg>')
(root/'previews/Blackbox-RevH-Sourcing.svg').write_text('\n'.join(L))

