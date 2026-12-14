"""Regenerate the Rev G change map from the checked PCB. No device renders or schematic artwork are embedded."""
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
colors={'CAN_TX':gold,'LOG_TX':violet,'TX':violet,'CAN_STB':aqua}
rect(0,0,W,H,paper)
tx(59,61,'BLACKBOX    /    REV F  →  REV G',28,sub,True)
tx(59,142,'串口与 CAN 均接回发送线',63,ink,True)
tx(1517,67,'42.5 × 43.5 mm    ·    4 层',26,sub,False,'end')
tx(1517,142,'硬件改动图    /    未经实板验证',27,sub,True,'end')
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
  if ref in ('R24','R25'):c=gold if ref=='R24' else aqua
  if ref.startswith('H') or ref.startswith('TP'):circ(x,y,w/2,'#0c222b' if ref.startswith('H') else c)
  else:rect(x-w/2,y-h/2,w,h,c,3)
for t in b.GetTracks():
 if not isinstance(t,k.PCB_VIA):continue
 x,y=p(t.GetPosition());col=colors.get(net(t),'#506f73')
 circ(x,y,scale*.3,col);circ(x,y,scale*.15,'#0c222b')
for ref,c,dw,dh in [('R13',violet,1.7,3.25),('R24',gold,3.26,1.53),('R25',aqua,3.26,1.53)]:
 f=next(a for a in b.GetFootprints() if a.GetReference()==ref)
 x,y=p(f.GetPosition());rect(x-scale*dw/2,y-scale*dh/2,scale*dw,scale*dh,'none',7,c,3)
for x,y,v,c,q in [(27.38,30.67,'R13',violet,'end'),(30.35,22.67,'R24',gold,'end'),(39.15,16.43,'R25',aqua,'middle'),(27.1,15.7,'ESP32-S3',paper,'middle'),(35.3,27.75,'U3 · CAN',paper,'middle'),(22.05,40.58,'J1 · UART',paper,'middle'),(35.3,40.58,'J2 · CAN',paper,'middle')]:
 xx,yy=pt(x,y)
 L.append(f'<text x="{xx}" y="{yy}" text-anchor="{q}" font-size="24" font-weight="700" stroke="#19383e" stroke-width="6" paint-order="stroke" font-family="Noto Sans CJK SC, sans-serif" fill="{c}">{v}</text>')
for xy,v,c,u in [((25.0,32.7),'1',violet,(26.52,32.7)),((32.03,23.06),'2',gold,(31.1,21.94)),((40.65,15.61),'3',aqua,(39.86,16.64))]:
 line(*pt(*xy),*pt(*u),c,3);center(c,pt(*xy),v)
L.append('</g>')
def section(top,color,idx,title,code,lines):
 center(color,(921,top),idx,23);tx(965,top+13,title,37,ink,True)
 tx(898,top+77,code,29,ink,True)
 for i,s in enumerate(lines):tx(898,top+137+47*i,s,27,sub)
section(264,violet,'1','UART 发送','GPIO35  →  R13  →  J1 的 TX',[
 '原先不装的 1 kΩ 串联电阻现在实装。',
 '避开 GPIO14 上电时约 60 µs 的低脉冲。',
 'RX 仍接 GPIO21，原有输入缓冲保留。'])
line(898,555,1518,555,'#c7d0c7',2)
section(613,gold,'2','CAN 发送','GPIO48  →  U3 的 D 脚',[
 '整段走正面，R24 把悬空时的 D 脚拉高。',
 'CANH / CANL 到端子的线没有改动。',
 '板上不加 120 Ω 终端。'])
line(898,905,1518,905,'#c7d0c7',2)
section(965,aqua,'3','CAN 功耗模式','GPIO36  →  U3 的 Rs 脚',[
 '复位时 R25 上拉，预期接收器低功耗待机。',
 '正常工作拉低，USB 挂起时拉高。',
 '没有另加发送门控芯片。'])
tx(60,1257,'元件面局部投影   ·   实线为正面，虚线为背面，已隐藏覆铜',25,sub)
line(60,1283,1519,1283,'#b5c2bc',2)
tx(59,1346,'默认只听需要固件设置 TWAI LISTEN_ONLY。硬件本身不保证总线静默。',33,ink,True)
L.append('</svg>')
(root/'previews/Blackbox-RevG-Changes.svg').write_text('\n'.join(L))

