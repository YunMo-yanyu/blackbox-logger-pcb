"""Build the 2-page buying guide from issued Assembly-Stages.csv. Inkscape, Noto Sans CJK SC, reportlab, pypdf."""
import csv,io,tempfile,subprocess
from pathlib import Path
from html import escape
import os
from reportlab.pdfgen.canvas import Canvas
# A short-lived fontconfig view prevents CJK fonts from adding unused glyphs to every page.
from fontTools import subset
from fontTools.ttLib import TTFont
cache=tempfile.TemporaryDirectory()
folder=Path(cache.name)
chars=Path(__file__).read_text()+ (destfile:=Path(__file__).resolve().parents[1]/'outputs/Assembly-Stages.csv').read_text(encoding='utf-8-sig') + 'µΩ–—01ABC'
for w in ['Bold','Regular']:
 f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+w+'.ttc',fontNumber=2)
 opts=subset.Options();opts.layout_features=[];opts.hinting=False
 sub=subset.Subsetter(options=opts);sub.populate(text=chars);sub.subset(f);f.save(folder/(w+'.otf'))
cpath=folder/'fonts.conf';cpath.write_text('<fontconfig><dir>'+cache.name+'</dir><cachedir>'+cache.name+'/cache</cachedir></fontconfig>')
os.environ['FONTCONFIG_FILE']=str(cpath)
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader,PdfWriter
root=Path(__file__).resolve().parents[1]
dest=root/'outputs'
with (dest/'Assembly-Stages.csv').open(encoding='utf-8-sig') as f:
 data={d['Reference']:d for d in csv.DictReader(f)}
url={"U9":"https://tao.hvcis.com/goods-P9vQdjqC3t6a3My9VnIvDjuPt6-Gn755MIqgpv74evuX.html","U2":"https://www.taouq.com/id-o5ne4NJtrtK9XpjqvyfDDetntN-mOZQQNu7k8dgVbzHJ/","U3":"https://www.taouq.com/id-7nzbo8r2F4t53M345xbhnZOhMtV-4RDrrQFyogVd4NXCp/","U6":"https://www.taouq.com/id-XwvMWvNfGtXavbQpORcVVAuBtg-KaykkBHwmv0OPd4Cp/","U8":"https://www.taouq.com/id-X25mrXAsGtXaj4xop7uVY6UBtg-VeR99wckXJ5MyQdsg/","Q1":"https://tao.hooos.com/goods_77mbKRPU4t53WNYjOqtnnmhMtV-nMYPPWFxxMXJByZtO.html","D2":"https://www.taouq.com/id-k3K4z4bwiYtaYY7pBn0IG6nSPtJ-k5v00GfgNRwN4j5ck/","L1":"https://item.taobao.com/item.htm?id=588465544797","U1":"https://item.taobao.com/item.htm?id=656193495951","D3":"https://www.taouq.com/id-GQMzvpgS8tYkJwr6joSYvDCQtJ-wzQnnOsMBZYVXQ8Fz/","SW1":"https://www.taouq.com/id-V3D2egs6tw5veomY3c225fvtV-ZWRNNbuABz0wXKXTM/"}
cat={'D1':'C134429','J4':'C165948','SW1':'C720477','D3':'C5199862','U1':'C2913198','TI':'C7836','D2':'C15771'}
def lc(ref):return 'https://www.lcsc.com/product-detail/'+cat[ref]+'.html'
parts=[('U9','1','UMW · C17J，SOT-23-5'),('U2','1','TI · 5 脚 DBV，不带 P'),('U3','1','TI · 230，非 231 或模块'),('U6','1','TI · 勿选 -1 锁死版'),('U8','1','TI · SOT-23-6'),('Q1 Q2','2','安世 · 20 只装索引'),('D2','1','安世 · 双路 CAN 防护'),('L1','1','顺络 · 2.2 µH，选规格'),
('U1','1','乐鑫 · N8，非 N8R8 或 1U'),('D1 D7','2','Diodes · SOD-123'),('J4','1','HRO · 别买通用 16P'),('D3 D4 D5 D6','4','UMW · 中间是 U，不是 S'),('SW1 SW2','2','讯普 · 3.9 × 3.0 × 2.0 mm')]
onhand=['J1','J2','J3']
assert len(data)==63 and all(i['Stage']=='Fit' for i in data.values())
for s,n,_ in parts:
 assert len(s.split())==int(n) and len({data[q]['MPN'] for q in s.split()})==1
assert set(onhand+[j for q,n,h in parts for j in q.split()])=={e for e in data if e[0] not in 'RC'}
assert sum(int(k[1]) for k in parts[:8])==9 and sum(int(k[1]) for k in parts[8:])==10
pas={}
for ref,d in data.items():
 if ref[0] in 'RC':pas.setdefault(d['MPN'],[]).append(ref)
assert len(pas)==17 and sum(map(len,pas.values()))==41
dark='#102e37';light='#45616a';accent='#006858';paper='#fbfaf4';tab='#e4f0eb';rule='#c9d8d3'
W,H=1200,1697
pdf=PdfWriter()
def rec(x,y,w,h,c,r=0):
 out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
def t(x,y,s,sz=25,b=False,c=dark,a='start'):
 out.append(f'<text x="{x}" y="{y}" text-anchor="{a}" font-family="Noto Sans CJK SC" font-weight="{700 if b else 400}" font-size="{sz}" fill="{c}">{escape(s)}</text>')
def link(x,y,s,u,sz=22):
 t(x,y,s,sz,True,accent)
 z=max(45,sz*sum(1 if ord(l)>128 else .58 for l in s));rec(x,y+5,z,1,accent)
 links.append((u,(x-3,y+12,x+z+5,y-sz-5)))
def new(i,title,sub):
 global out,links
 out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'];links=[]
 rec(0,0,W,H,paper);rec(0,0,W,12,accent)
 t(60,72,'BLACKBOX  /  REV H',25,True,accent);t(1140,72,'2026.12.14     •     '+i+' / 02',22,True,light,'end')
 t(60,153,title,60,True);t(60,217,sub,26,False,light);rec(60,1614,1080,2,rule)
 t(60,1658,'单板用量，不是起订量。店铺索引不代表实时价格、库存、口碑或合并运费。',22,False,light)
def export():
 out.append('</svg>')
 with tempfile.TemporaryDirectory() as d:
  f=Path(d)/'bg.svg';f.write_text('\n'.join(out));p=f.with_suffix('.pdf')
  subprocess.run(['inkscape',str(f),'--export-filename='+str(p)],check=True,stderr=subprocess.DEVNULL)
  bg=PdfReader(str(p)).pages[0]
  stream=io.BytesIO();c=Canvas(stream,pagesize=A4)
  for u,(x,y,X,Y) in links:c.linkURL(u,(x/W*A4[0],(H-y)/H*A4[1],X/W*A4[0],(H-Y)/H*A4[1]),relative=0,thickness=0)
  c.showPage();c.save();stream.seek(0)
  page=PdfReader(stream).pages[0];page.merge_scaled_page(bg,A4[0]/float(bg.mediabox.width),over=False);pdf.add_page(page)
new('01','优信优先，尽量合成两单','实装 63 件  ·  手头已有 3 件  ·  另购非阻容 19 件  ·  阻容 41 件见下一页')
def group(y,s):
 rec(60,y-42,1080,60,dark,8);t(82,y,s,26,True,'#ffffff');t(1114,y,'点绿色文字查看',21,False,'#c7e6d8','end')
def row(y,i):
 refs,n,note=parts[i];ref=refs.split()[0]
 s='D3–D6' if ref=='D3' else refs.replace(' ',', ')
 rec(60,y+20,1080,1.2,rule)
 t(73,y,s,23,True);t(220,y,data[ref]['MPN'],24,ref=='U9');t(614,y,'× '+n,22,True);t(687,y,note,21,False,light)
 if i<8:link(997,y,'商品页' if ref=='L1' else '店铺索引',url[ref],21)
 else:link(997,y,cat[ref],lc(ref),21)
group(309,'01   优信电子     /     8 种，9 件')
for i in range(8):row(375+58*i,i)
group(889,'02   立创自营目录备选     /     5 种，10 件')
for i in range(8,13):row(955+58*(i-8),i)
t(60,1268,'只走淘宝时，先问佳信源能否补齐三项',31,True)
link(60,1324,'佳信源 · D3–D6',url['D3']);link(291,1324,'佳信源 · SW1/SW2',url['SW1']);link(567,1324,'乐鑫指向的 N8 商品',url['U1'])
t(60,1376,'前两项索引各为 10 只装。D1/D7、J4 和 N8 尚未核到佳信源同店，不能保证两店齐套。',23,False,light)
t(60,1429,'问店家：能否配 Diodes B140HW-7 两只、HRO TYPE-C-31-M-12 一只和乐鑫',23)
t(60,1470,'ESP32-S3-WROOM-1-N8 一只？请确认厂牌、完整后缀、实物标签和合并运费。',23)
t(60,1536,'J1 / J2 / J3 不用再买，仍要焊。',26,True,accent)
t(60,1582,'两只 GH 和 TF-115-BCP9 用现有料。其余按料号找自营同仓，不能以外形相似替代。',22,False,light)
export()
new('02','阻容按原料号合单','17 种，41 件。先扣除手头库存；在第二单按完整料号核自营、同仓和最小包装。')
rec(60,263,1080,58,dark,7)
for x,s in [(78,'数值'),(226,'封装'),(360,'单板'),(480,'完整料号'),(840,'位号')]:t(x,302,s,23,True,'#ffffff')
for i,(m,refs) in enumerate(sorted(pas.items(),key=lambda q:(q[1][0][0],int(q[1][0][1:])))):
 d=data[refs[0]];y=367+55*i
 rec(60,y+17,1080,1,rule)
 t(78,y,d['Value'].replace('uF','µF').replace('22R','22 Ω'),23,True)
 t(226,y,d['Footprint'].split('_')[1],23);t(360,y,'× '+str(len(refs)),22,True)
 t(480,y,m,22)
 label=', '.join(refs)
 if len(refs)>5:label='R1, R3, R6–10, R19, R22, R24, R25, R30'
 if len(label)>26:
  t(840,y-12,'R1, R3, R6–10, R19, R22,',18,False,light);t(840,y+10,'R24, R25, R30',18,False,light)
 else:t(840,y,label,19,False,light)
t(60,1342,'缺货时只换确认过的料',32,True)
t(60,1405,'U9 可用 TI SN74LVC1G17DBVR。首选与备选同一焊盘，二选一。',24)
link(945,1405,'TI · C7836',lc('TI'))
t(60,1463,'D2 若优信缺货，可按安世 PESD1CAN,215 到立创核对。',24)
link(945,1463,'D2 · C15771',lc('D2'))
t(60,1528,'不要用 N8R8、SS14（SMA）或通用四脚 16P 母座替换。',24,True,accent)
t(60,1580,'这是采购建议，未代购或联系卖家。数量不含备用料、卡、线材、固定件或 PCB。',22,False,light)
export()
pdf.add_metadata({'/Title':'Blackbox Rev H | 单板采购表'})
p=dest/'Blackbox-RevH-Buying-Guide.pdf';pdf.write(str(p));r=PdfReader(str(p))
assert len(r.pages)==2 and [len(i['/Annots']) for i in r.pages]==[16,2]
print('2 pages, 18 clickable links, 63 fitted rows including 3 on hand.')

