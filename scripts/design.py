"""Blackbox Rev C: component master. Dimensions in mm, angles CCW, origin NW."""
from pathlib import Path
import uuid
ROOT=Path(__file__).resolve().parents[1]
HW=ROOT/'hardware'
NAME='Blackbox'
def uid(k):
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'urn:blackbox-revb:'+k))
sch_id=uid("root")
W,H=49.9,37.5
P='+3V3'; G='GND'; V='VIN'; V5='+5V_IN'
components={}
def add(ref,val,mpn,fp,xy,ns,kind=None,source='',note=''):
    nets={str(i):v for i,v in (ns.items() if isinstance(ns,dict) else enumerate(ns,1))}
    components[ref]=dict(ref=ref,val=val,mpn=mpn,fp=fp,xy=xy,nets=nets,kind=kind or ref[0],source=source,note=note)
ESP='https://documentation.espressif.com/ESP32-C3-Wroom-02_datasheet_en.pdf'
BUCK='https://www.ti.com/lit/ds/symlink/tlv62569.pdf'
CAN='https://www.ti.com/lit/ds/symlink/sn65hvd230.pdf'
JST='https://www.jst-mfg.com/product/pdf/eng/eGH.pdf'
SD='https://www.hirose.com/product/download/?distributor=chip1&lang=en&num=DM3AT-SF-PEJM5&type=2d'
add('U1','ESP32-C3-WROOM-02','ESP32-C3-WROOM-02-N4','RF_Module:ESP32-C3-WROOM-02',(21,7.1,0),
    [P,'EN','SD_DO','SCK_SRC','SD_DI','SD_CS','STRAP8','BOOT',G,'CAN_RX','U0_RX','U0_TX','USB_DM_SRC','USB_DP_SRC','LOG_RX','STRAP2','LOG_TX',None,G],
    'WROOM',ESP,'PCB antenna, 4 MB flash; not 02U')
add('U2','TLV62569DBVR','TLV62569DBVR','Package_TO_SOT_SMD:SOT-23-5',(22.5,22.55,-90),[V,G,'SW',V,'FB'],'Buck',BUCK,'DBV / 5 pins, not P variant')
add('U3','SN65HVD230DR','SN65HVD230DR','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',(35,21.35,-90),
    [P,G,P,'CAN_RX',None,'CAN_L','CAN_H',P],'CAN',CAN,'230 only: Rs HIGH must keep receiver active')
for j,n,x,nets in [('J1',4,21.85,[V5,G,'TX','RX']),('J2',2,35.3,['CAN_L','CAN_H'])]:
    stem=f'SM0{n}B-GHS-TB'
    add(j,f'GH 1.25 / {n}P',stem+'(LF)(SN)',f'Connector_JST:JST_GH_{stem}_1x0{n}-1MP_P1.25mm_Horizontal',(x,34.2,0),
        dict(list(enumerate(nets,1))+[('MP',G)]),f'GH{n}',JST,'JST GH side-entry; MP = hold-downs')
add('J3','DM3AT-SF-PEJM5','DM3AT-SF-PEJM5','Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5',(8.3,28.7,0),
    {1:'SD_D2',2:'SD_CS',3:'SD_DI',4:P,5:'SD_CLK',6:G,7:'SD_DO',8:'SD_D1',9:None,10:None,'SH':G},'SD',SD,'Hirose microSD; detect A/B not fitted to GPIO')
add('D1','B140HW','B140HW-7','Diode_SMD:D_SOD-123',(20.325,28.05,-90),['GH_PROT',V5],'Schottky','https://www.diodes.com/datasheet/download/B140HW.pdf','1 A Schottky; stripe to GH_PROT')
for j,val,x,a,b in [('D2','PESD1CAN',35,'CAN_L','CAN_H'),('D3','PESD5V0S2BT',23.45,'TX','RX')]:
    add(j,val,val+',215','Package_TO_SOT_SMD:SOT-23',(x,27.85,90),[a,b,G],'TVS','https://assets.nexperia.com/documents/data-sheet/'+val+'.pdf','Nexperia SOT23 dual ESD')
add('L1','2.2uH','SRN4018-2R2M','Inductor_SMD:L_Bourns-SRN4018',(20.025,18.10,180),['SW',P],'L','https://www.bourns.com/docs/product-datasheets/srn4018.pdf','Bourns semi-shielded')
C_TYPES={
'100nF':('0603_1608','GRM188R71C104KA01D','16 V X7R'),
'1uF':('0603_1608','GRM188R71A105KA61D','10 V X7R'),
'10uF':('0805_2012','GRM21BR61A106KE19L','10 V X5R'),
'22uF':('1206_3216','GRM31CR61A226KE19L','10 V X5R'),
'6.8pF':('0603_1608','GRM1885C1H6R8DA01D','50 V C0G')}
def cap(n,val,x,y,r,a=P,b=G):
    size,mpn,note=C_TYPES[val]
    add('C'+str(n),val,mpn,'Capacitor_SMD:C_'+size+'Metric',(x,y,r),[a,b],note=note)
cap(1,'100nF',9.5,1.2,180)
cap(2,'10uF',6.6,2,90)
cap(3,'1uF',32.7,2.6,0,'EN')
cap(4,'10uF',19.80,22.65,90,V)
cap(5,'22uF',17.4,22.9,-90)
cap(6,'6.8pF',26.1,23.75,180,P,'FB')
cap(7,'100nF',34.35,16.75,0)
cap(8,'100nF',8.55,18.10,90)
cap(9,'10uF',2.15,14.1,180)
def res(n,val,x,y,r,a,b,part):
    add('R'+str(n),val,'RC0603FR-07'+part+'L','Resistor_SMD:R_0603_1608Metric',(x,y,r),[a,b],note='1%, 0603')
res(1,'10k',32.7,1.1,180,P,'EN','10K')
res(2,'10k',15.95,15.35,180,P,'STRAP8','10K')
res(3,'10k',16.4,17.9,-90,P,'BOOT','10K')
res(4,'10k',32.7,4.1,180,P,'STRAP2','10K')
res(5,'22R',9.25,5.6,180,'SCK_SRC','SD_CLK','22R')
for i,x,net in [(6,3.3,'SD_D1'),(7,5.1,'SD_DO'),(8,10.5,'SD_DI'),(9,12.1,'SD_CS'),(10,14.15,'SD_D2')]:
    res(i,'10k',x,17.85,-90,P,net,'10K')
res(11,'453k',26.1,22.05,180,P,'FB','453K')
res(12,'100k',26.1,20.35,0,'FB',G,'100K')
res(13,'1k',27.4,27,90,'TX','LOG_TX','1K')
res(14,'1k',29.2,27,90,'RX','LOG_RX','1K')
for i,(x,y,z) in enumerate([(26.4,15.65,G),(26.4,18.35,P),(29.1,15.65,'U0_TX'),(29.1,18.35,'U0_RX')],1):
    add('TP'+str(i),z,'—','TestPoint:TestPoint_Pad_D1.5mm',(x,y,0),[z],'TP',note='Copper pad, Ø1.5 mm')
for n,x,y in [(1,3,3),(2,46.9,34.2),(3,29.2,34.2)]:
    add('H'+str(n),'M2','—','MountingHole:MountingHole_2.2mm_M2',(x,y,0),[],'Hole',note='Ø2.2 mm NPTH, nylon hardware')
VB='VBUS'
usb='https://gct.co/files/drawings/usb4105.pdf'
add('J4','USB4105-GF-A','USB4105-GF-A','Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal',(46.225,8.5,90),
    {'A1':G,'B1':G,'A12':G,'B12':G,'A4':VB,'B4':VB,'A9':VB,'B9':VB,'A5':'CC1','B5':'CC2','A6':'USB_DP','B6':'USB_DP','A7':'USB_DM','B7':'USB_DM','A8':None,'B8':None,'SH':G},
    'USB_C',usb,'USB 2.0, sink. Pin pitch 0.5 mm; no PD.')
# GH input uses D1 for polarity protection. USB is current-limited separately.
add('U5','TPS2116DRLR','TPS2116DRLR','Package_TO_SOT_SMD:SOT-583-8',(41.25,28.50,0),
    [G,V,'GH_PROT','PR1','GH_PROT','USB_LIM',V,'GH_STAT'],'AutoMux',
    'https://www.ti.com/lit/ds/symlink/tps2116.pdf','Priority mode; MODE = VIN1. DRL8.')
add('U6','TPS2553DBVR','TPS2553DBVR','Package_TO_SOT_SMD:SOT-23-6',(46.95,28.10,90),
    [VB,G,VB,None,'ILIM','USB_LIM'],'PortLimit',
    'https://www.ti.com/lit/ds/symlink/tps2553.pdf','Active-high EN; 66.5k nominal 397mA. Not the -1 latch-off variant.')
cap(11,'1uF',38.85,28.65,90,'GH_PROT')
cap(12,'1uF',43.775,28.95,90,'USB_LIM')
C_TYPES['100uF']=('1210_3225','GRM32ER61A107ME20L','10 V X5R, verify DC bias')
cap(13,'100uF',40.30,25.35,0,V)
cap(14,'1uF',46.88,30.925,0,VB)
res(21,'27.4k',40.425,31.65,90,'GH_PROT','PR1','27K4')
res(22,'10k',42.05,31.65,-90,'PR1',G,'10K')
res(23,'66.5k',47.20,25.20,0,'ILIM',G,'66K5')
res(24,'10k',43.65,25.95,-90,P,'GH_STAT','10K')
for i,x,y,z in [(5,17.55,28.10,V5),(6,40.95,22.0,V),(7,44.07,31.70,VB)]:
    add('TP'+str(i),z,'—','TestPoint:TestPoint_Pad_D1.5mm',(x,y,0),[z],'TP',note='Sense only; no power injection')
add('U4','TS3USB30EDGSR','TS3USB30EDGSR','Package_SO:TSSOP-10_3x3mm_P0.5mm',(35.65,8.68,-90),
    [G,'USB_DP',None,'USB_DP_SW',G,'USB_DM_SW',None,'USB_DM','USB_OE_N',P],
    'USB_Switch','https://www.ti.com/lit/ds/symlink/ts3usb30e.pdf','VSSOP-10 DGS, 0.50 mm pitch. VBUS controlled disconnect.')
add('Q1','2N7002','2N7002,215','Package_TO_SOT_SMD:SOT-23',(39.4,15.70,180),[VB,G,'USB_OE_N'],'NMOS','https://assets.nexperia.com/documents/data-sheet/2N7002.pdf','VBUS drives gate, not a CC/PD controller')
# Independent bidirectional USB clamps. Pin 1 faces local GND; either polarity.
for ref,y,angle,line in [('D4',6.85,-90,'USB_DP'), ('D5',10.15,90,'USB_DM')]:
    add(ref,'PESD5V0U1BA','PESD5V0U1BA,115','Diode_SMD:D_SOD-323',(40.30,y,angle),[G,line],'ESD1','https://assets.nexperia.com/documents/data-sheet/PESD5V0U1BA_BB_BL.pdf','Bidirectional line-to-GND ESD, SOD323')
for i,net,val,y in [(1,'EN','RESET',17.6),(2,'BOOT','BOOT',22.6)]:
    add('SW'+str(i),val,'KMR221GLFS','Button_Switch_SMD:SW_Push_1P1T_NO_CK_KMR2',(45.5,y,0),[net,G],'Button','https://www.ckswitches.com/media/1479/kmr2.pdf','Top-actuated, normally open')
res(15,'22R',32.3,7.1,0,'USB_DP_SRC','USB_DP_SW','22R')
res(16,'22R',32.3,8.60,0,'USB_DM_SRC','USB_DM_SW','22R')
res(17,'5.1k',39.55,13.05,180,'CC1',G,'5K1')
res(18,'5.1k',39.55,3.95,180,'CC2',G,'5K1')
res(19,'10k',35.9,14.4,0,P,'USB_OE_N','10K')
res(20,'10k',40.55,18.85,0,VB,G,'10K')
cap(10,'100nF',35.9,12.70,180)
for d in components.values():
    d['origin']=d['fp']
    d['fp']='Blackbox:'+d['origin'].split(':')[1]
