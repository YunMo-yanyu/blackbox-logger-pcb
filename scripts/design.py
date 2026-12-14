"""Blackbox Rev E: component master. Dimensions in mm, angles CCW, origin NW."""
from pathlib import Path
import uuid
ROOT=Path(__file__).resolve().parents[1]
HW=ROOT/'hardware'
NAME='Blackbox'
def uid(k):
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'urn:blackbox-revb:'+k))
sch_id=uid("root")
W,H=49.9,43.5
P='+3V3'; G='GND'; V='VIN'; V5='+5V_IN'
VB='VBUS';BR='BR_3V3';SDV='SD_3V3'
components={}
def add(ref,val,mpn,fp,xy,ns,kind=None,source='',note=''):
    nets={str(i):v for i,v in (ns.items() if isinstance(ns,dict) else enumerate(ns,1))}
    components[ref]=dict(ref=ref,val=val,mpn=mpn,fp=fp,xy=xy,nets=nets,kind=kind or ref[0],source=source,note=note)

# Preserve the established UUID namespace; do not rename symbols between revisions.
add('U1','ESP32-C3-WROOM-02','ESP32-C3-WROOM-02-N4','RF_Module:ESP32-C3-WROOM-02',(21, 7.1, 0),
    {'1': '+3V3', '2': 'EN', '3': 'SD_DO', '4': 'SCK_SRC', '5': 'SD_DI', '6': 'SD_CS', '7': 'STRAP8', '8': 'BOOT', '9': 'GND', '10': 'CAN_RX', '11': 'U0_RX', '12': 'U0_TX', '13': 'GH_SENSE', '14': None, '15': 'LOG_RX', '16': 'STRAP2', '17': 'LOG_TX', '18': 'SD_EN', '19': 'GND'},
    'WROOM','https://documentation.espressif.com/ESP32-C3-Wroom-02_datasheet_en.pdf','PCB antenna, 4 MB flash; not 02U')
add('U2','TLV62569DBVR','TLV62569DBVR','Package_TO_SOT_SMD:SOT-23-5',(22.5, 28.55, -90),
    {'1': 'BUCK_EN', '2': 'GND', '3': 'SW', '4': 'VIN', '5': 'FB'},
    'Buck','https://www.ti.com/lit/ds/symlink/tlv62569.pdf','DBV / 5 pins, not P variant')
add('U3','SN65HVD230DR','SN65HVD230DR','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',(35.3, 27.35, -90),
    {'1': '+3V3', '2': 'GND', '3': '+3V3', '4': 'CAN_RX', '5': None, '6': 'CAN_L', '7': 'CAN_H', '8': '+3V3'},
    'CAN','https://www.ti.com/lit/ds/symlink/sn65hvd230.pdf','230 only: Rs HIGH must keep receiver active')
add('J1','GH 1.25 / 4P','SM04B-GHS-TB(LF)(SN)','Connector_JST:JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal',(21.975, 40.2, 0),
    {'1': '+5V_IN', '2': 'GND', '3': 'TX', '4': 'RX', 'MP': 'GND'},
    'GH4','https://www.jst-mfg.com/product/pdf/eng/eGH.pdf','JST GH side-entry; MP = hold-downs')
add('J2','GH 1.25 / 2P','SM02B-GHS-TB(LF)(SN)','Connector_JST:JST_GH_SM02B-GHS-TB_1x02-1MP_P1.25mm_Horizontal',(35.3, 40.2, 0),
    {'1': 'CAN_L', '2': 'CAN_H', 'MP': 'GND'},
    'GH2','https://www.jst-mfg.com/product/pdf/eng/eGH.pdf','JST GH side-entry; MP = hold-downs')
add('J3','TF-115-BCP9','TF-115-BCP9','Blackbox:TF-115-BCP9',(10.975,28.50,0),
    ['SD_D2','SD_CS','SD_DI',SDV,'SD_CLK',G,'SD_DO','SD_D1',None],'SD','https://www.xunpu.com.cn/product/191.html','XUNPU; CD not used, four solder tabs to GND')
components['J3']['nets']['SH']=G
add('D1','B140HW','B140HW-7','Diode_SMD:D_SOD-123',(20.42, 34.05, -90),
    {'1': 'GH_PROT', '2': '+5V_IN'},
    'Schottky','https://www.diodes.com/datasheet/download/B140HW.pdf','1 A Schottky; stripe to GH_PROT')
add('D2','PESD1CAN','PESD1CAN,215','Package_TO_SOT_SMD:SOT-23',(35.3, 33.85, 90),
    {'1': 'CAN_L', '2': 'CAN_H', '3': 'GND'},
    'TVS','https://assets.nexperia.com/documents/data-sheet/PESD1CAN.pdf','Nexperia SOT23 dual ESD')
def esd(ref,xy,line):
    add(ref,'PESD5V0U1BA','PESD5V0U1BA','Diode_SMD:D_SOD-323',xy,[G,line],'ESD1','https://www.umw-ic.com/static/pdf/ea096b4569a7723c33b147887e252158.pdf','UMW only, 5V bidirectional 3.5 pF max. SOD-323.')
esd('D3',(22.68,33.75,-90),'TX')
esd('D6',(24.86,33.75,-90),'RX')
add('L1','2.2uH','SRN4018-2R2M','Inductor_SMD:L_Bourns-SRN4018',(20.025, 24.1, 180),
    {'1': 'SW', '2': '+3V3'},
    'L','https://www.bourns.com/docs/product-datasheets/srn4018.pdf','Bourns semi-shielded')
add('C1','100nF','GRM188R71C104KA01D','Capacitor_SMD:C_0603_1608Metric',(9.5, 1.2, 180),
    {'1': '+3V3', '2': 'GND'},
    'C','','16 V X7R')
add('C2','10uF','GRM21BR61A106KE19L','Capacitor_SMD:C_0805_2012Metric',(6.6, 2, 90),
    {'1': '+3V3', '2': 'GND'},
    'C','','10 V X5R')
add('C3','1uF','GRM188R71A105KA61D','Capacitor_SMD:C_0603_1608Metric',(32.7, 2.6, 0),
    {'1': 'EN', '2': 'GND'},
    'C','','10 V X7R')
add('C4','10uF','GRM21BR61A106KE19L','Capacitor_SMD:C_0805_2012Metric',(20.30, 28.65, 90),
    {'1': 'VIN', '2': 'GND'},
    'C','','10 V X5R')
add('C5','10uF','GRM31CR71E106KA12L','Capacitor_SMD:C_1206_3216Metric',(17.90, 28.9, -90),
    {'1': '+3V3', '2': 'GND'},
    'C','','25 V X7R')
add('C6','6.8pF','GRM1885C1H6R8DA01D','Capacitor_SMD:C_0603_1608Metric',(26.1, 29.75, 180),
    {'1': '+3V3', '2': 'FB'},
    'C','','50 V C0G')
add('C7','100nF','GRM188R71C104KA01D','Capacitor_SMD:C_0603_1608Metric',(34.65, 22.75, 0),
    {'1': '+3V3', '2': 'GND'},
    'C','','16 V X7R')
add('C8','100nF','GRM188R71C104KA01D','Capacitor_SMD:C_0603_1608Metric',(7.675, 25.35, 90),
    {'1': 'SD_3V3', '2': 'GND'},
    'C','','16 V X7R')
add('C9','10uF','GRM21BR61A106KE19L','Capacitor_SMD:C_0805_2012Metric',(7.64, 19.68, 180),
    {'1': 'SD_3V3', '2': 'GND'},
    'C','','10 V X5R')
add('R1','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(32.7, 1.1, 180),
    {'1': '+3V3', '2': 'EN'},
    'R','','1%, 0603')
add('R2','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(15.95, 21.35, 180),
    {'1': '+3V3', '2': 'STRAP8'},
    'R','','1%, 0603')
add('R3','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(16.4, 23.9, -90),
    {'1': '+3V3', '2': 'BOOT'},
    'R','','1%, 0603')
add('R4','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(32.7, 4.1, 180),
    {'1': '+3V3', '2': 'STRAP2'},
    'R','','1%, 0603')
add('R5','22R','RC0603FR-0722RL','Resistor_SMD:R_0603_1608Metric',(9.25, 5.6, 180),
    {'1': 'SCK_SRC', '2': 'SD_CLK'},
    'R','','1%, 0603')
add('R6','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(3.3, 23.85, -90),
    {'1': 'SD_3V3', '2': 'SD_D1'},
    'R','','1%, 0603')
add('R7','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(5.1, 23.85, -90),
    {'1': 'SD_3V3', '2': 'SD_DO'},
    'R','','1%, 0603')
add('R8','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(10.5, 23.85, -90),
    {'1': 'SD_3V3', '2': 'SD_DI'},
    'R','','1%, 0603')
add('R9','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(12.1, 23.85, -90),
    {'1': 'SD_3V3', '2': 'SD_CS'},
    'R','','1%, 0603')
add('R10','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(14.15, 23.85, -90),
    {'1': 'SD_3V3', '2': 'SD_D2'},
    'R','','1%, 0603')
add('R11','453k','RC0603FR-07453KL','Resistor_SMD:R_0603_1608Metric',(26.1, 28.05, 180),
    {'1': '+3V3', '2': 'FB'},
    'R','','1%, 0603')
add('R12','100k','RC0603FR-07100KL','Resistor_SMD:R_0603_1608Metric',(26.1, 26.35, 0),
    {'1': 'FB', '2': 'GND'},
    'R','','1%, 0603')
add('R13','1k','RC0603FR-071KL','Resistor_SMD:R_0603_1608Metric',(27.4, 33, 90),
    {'1': 'TX', '2': 'LOG_TX'},
    'R','','DNP receive-only. Fit 1k only for optional 3.3 V TX to a powered peer.')
components['R13']['dnp']=True
add('R14','1k','RC0603FR-071KL','Resistor_SMD:R_0603_1608Metric',(29.2, 33, 90),
    {'1': 'RX', '2': 'UART_IN'},
    'R','','1%, 0603')
add('TP1','GND','—','TestPoint:TestPoint_Pad_D1.5mm',(20.0, 18.75, 0),
    {'1': 'GND'},
    'TP','','Copper pad, Ø1.5 mm')
add('TP2','+3V3','—','TestPoint:TestPoint_Pad_D1.5mm',(22.8, 18.75, 0),
    {'1': '+3V3'},
    'TP','','Copper pad, Ø1.5 mm')
add('TP3','U0_TX','—','TestPoint:TestPoint_Pad_D1.5mm',(20.0, 15.55, 0),
    {'1': 'U0_TX'},
    'TP','','Copper pad, Ø1.5 mm')
add('TP4','U0_RX','—','TestPoint:TestPoint_Pad_D1.5mm',(22.8, 15.55, 0),
    {'1': 'U0_RX'},
    'TP','','Copper pad, Ø1.5 mm')
add('H1','M2','—','MountingHole:MountingHole_2.2mm_M2',(3, 3, 0),
    {},
    'Hole','','Ø2.2 mm NPTH, nylon hardware')
add('H2','M2','—','MountingHole:MountingHole_2.2mm_M2',(46.9, 40.2, 0),
    {},
    'Hole','','Ø2.2 mm NPTH, nylon hardware')
add('H3','M2','—','MountingHole:MountingHole_2.2mm_M2',(29.2, 40.2, 0),
    {},
    'Hole','','Ø2.2 mm NPTH, nylon hardware')
add('J4','TYPE-C-31-M-12','TYPE-C-31-M-12','Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12',(46.19, 21.15, 90),
    {'A1': 'GND', 'B1': 'GND', 'A12': 'GND', 'B12': 'GND', 'A4': 'VBUS', 'B4': 'VBUS', 'A9': 'VBUS', 'B9': 'VBUS', 'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_DP', 'B6': 'USB_DP', 'A7': 'USB_DM', 'B7': 'USB_DM', 'A8': None, 'B8': None, 'SH': 'GND'},
    'USB_C','https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948','HRO USB 2.0 sink. Pin pitch 0.5 mm; no PD.')
add('U5','TPS2116DRLR','TPS2116DRLR','Package_TO_SOT_SMD:SOT-583-8',(41.25, 34.5, 0),
    {'1': 'GND', '2': 'VIN', '3': 'GH_PROT', '4': 'PR1', '5': 'GH_PROT', '6': 'USB_LIM', '7': 'VIN', '8': 'GH_STAT'},
    'AutoMux','https://www.ti.com/lit/ds/symlink/tps2116.pdf','Priority mode; MODE = VIN1. DRL8.')
add('U6','TPS2553DBVR','TPS2553DBVR','Package_TO_SOT_SMD:SOT-23-6',(46.95, 34.1, 90),
    {'1': 'VBUS', '2': 'GND', '3': 'USB_RUN', '4': None, '5': 'ILIM', '6': 'USB_LIM'},
    'PortLimit','https://www.ti.com/lit/ds/symlink/tps2553.pdf','Active-high EN; 66.5k nominal 397mA. Not the -1 latch-off variant.')
add('C11','1uF','GRM188R71A105KA61D','Capacitor_SMD:C_0603_1608Metric',(38.85, 34.65, 90),
    {'1': 'GH_PROT', '2': 'GND'},
    'C','','10 V X7R')
add('C12','1uF','GRM188R71A105KA61D','Capacitor_SMD:C_0603_1608Metric',(43.775, 34.95, 90),
    {'1': 'USB_LIM', '2': 'GND'},
    'C','','10 V X7R')
add('C13','47uF','GRM32ER71A476KE15L','Capacitor_SMD:C_1210_3225Metric',(40.3, 31.35, 0),
    {'1': 'VIN', '2': 'GND'},
    'C','','10 V X7R, 10%, 1210; verify biased capacitance')
add('C14','1uF','GRM188R71A105KA61D','Capacitor_SMD:C_0603_1608Metric',(46.88, 36.925, 0),
    {'1': 'VBUS', '2': 'GND'},
    'C','','10 V X7R')
add('R21','27.4k','RC0603FR-0727K4L','Resistor_SMD:R_0603_1608Metric',(40.425, 37.65, 90),
    {'1': 'GH_PROT', '2': 'PR1'},
    'R','','1%, 0603')
add('R22','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(42.05, 37.65, -90),
    {'1': 'PR1', '2': 'GND'},
    'R','','1%, 0603')
add('R23','66.5k','RC0603FR-0766K5L','Resistor_SMD:R_0603_1608Metric',(47.2, 31.2, 0),
    {'1': 'ILIM', '2': 'GND'},
    'R','','1%, 0603')
add('R24','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(43.65, 31.95, -90),
    {'1': '+3V3', '2': 'GH_STAT'},
    'R','','1%, 0603')
add('TP5','+5V_IN','—','TestPoint:TestPoint_Pad_D1.5mm',(17.78, 34.1, 0),
    {'1': '+5V_IN'},
    'TP','','Sense only; no power injection')
add('TP6','VIN','—','TestPoint:TestPoint_Pad_D1.0mm',(39.90, 28.49, 0),
    {'1': 'VIN'},
    'TP','','Sense only; no power injection')
add('TP7','VBUS','—','TestPoint:TestPoint_Pad_D1.5mm',(44.07, 37.7, 0),
    {'1': 'VBUS'},
    'TP','','Sense only; no power injection')
esd('D4',(39.85,19.50,-90),'USB_DP')
esd('D5',(39.85,22.80,90),'USB_DM')
for i,y,n in [(1,6.27,'EN'),(2,28.55,'BOOT')]:
    add('SW'+str(i),'RESET' if i==1 else 'BOOT','TS-1088-AR02016','Button_Switch_SMD:SW_SPST_TS-1088-xR020',(45.75 if i==1 else 45.75,y,0),[n,G],'Button','https://atta.szlcsc.com/upload/public/pdf/source/20250228/25197FFBD8C324CED9BAE653CB77866F.pdf','XUNPU, two leads, top actuated NO')
CH_NAMES='TXD DTR RTS VIO RXD RI GND NC8 DSR DCD CTS SUSPEND TNOW ACT_N UD+ UD- V3 GND RESET_N VDD5 GND RXS TXS GPIO6 GND NC26 NC27 NC28'.split()
add('U4','CH9101U','CH9101U','Package_SO:SSOP-28_5.3x10.2mm_P0.65mm',(37.65,10.5,0),
    ['BR_TX',None,None,BR,'BR_RX',None,G,None,None,None,None,None,None,'ACT_N','USB_DP','USB_DM',BR,G,None,VB,G,None,None,None,G,None,None,None],
    'CH9101','https://www.wch.cn/downloads/CH9101DS1_PDF.html','SSOP28. Leave RTS free. Set 500mA, verify ACT# and suspend BEFORE fitting R25. Do not configure GPIO3.')
for r,xy,source,dest,rail in [('U7',(37.4,2.23,0),'U0_TX','BR_RX',BR),('U10',(43.55,2.23,0),'BR_TX','U0_RX',P)]:
    add(r,'SN74LVC1G126','SN74LVC1G126DBVR','Package_TO_SOT_SMD:SOT-23-5',xy,
        ['USB_RUN',source,G,dest,rail],'Buffer','https://www.ti.com/lit/ds/symlink/sn74lvc1g126.pdf','Tri-state; receiving rail supplies the output. Ioff. DBV-5.')
add('Q1','BC857B','BC857B,215','Package_TO_SOT_SMD:SOT-23',(34.87,19.91,0), ['BASE',BR,'USB_RUN'],'PNP','https://assets.nexperia.com/documents/data-sheet/BC856_BC857_BC858.pdf','Pin 1 B, pin 2 E, pin 3 C')
def rr(n,xy,a,b,value='10k'):
    mp={'10k':'RC0603FR-0710KL','47k':'RC0603FR-0747KL','5.1k':'RC0603FR-075K1L'}
    add('R'+str(n),value,mp[value],'Resistor_SMD:R_0603_1608Metric',xy,[a,b],'R','','1%, 0603' if n!=25 else 'STAGE 2 ONLY: fit after CH9101U USB power and suspend verification; 1%, 0603')
for i,xy,rail in [(10,(44.15,13.425,0),BR),(17,(44.15,11.475,0),VB),(18,(44.15,9.525,0),VB),(19,(32.0,8.25,-90),BR),(20,(40.36,2.23,-90),BR),(21,(46.52,2.23,-90),P)]:
    add('C'+str(i),'1uF' if i==18 else '100nF','GRM188R71A105KA61D' if i==18 else 'GRM188R71C104KA01D','Capacitor_SMD:C_0603_1608Metric',xy,[rail,G],'C','','10 V X7R' if i==18 else '16 V X7R')
rr(17,(39.56,25.96,-90),'CC1',G,'5.1k')
rr(18,(47.32,13.40,90),'CC2',G,'5.1k')
rr(19,(32.00,12.10,-90),BR,'ACT_N')
rr(20,(41.87,28.01,-90),'USB_RUN',G)
rr(25,(34.56,16.80,0),'ACT_N','BASE')
rr(26,(31.92,16.75,-90),'BASE',BR)
rr(27,(47.32,9.88,-90),'BR_TX',G,'47k')
rr(28,(48.4,2.23,-90),P,'U0_RX','47k')
rr(29,(31.12,24.01,-90),P,'U0_TX','47k')
add('U8','TPS22918','TPS22918DBVR','Package_TO_SOT_SMD:SOT-23-6',(6.3, 15.15, -90),
    {'1': '+3V3', '2': 'GND', '3': 'SD_EN', '4': 'SD_CT', '5': 'SD_3V3', '6': 'SD_3V3'},
    'SD_Switch','https://www.ti.com/lit/ds/symlink/tps22918.pdf','DBV; QOD linked to VOUT. CT=1 nF.')
add('C22','10uF','GRM21BR61A106KE19L','Capacitor_SMD:C_0805_2012Metric',(7.15, 11.52, 180),
    {'1': '+3V3', '2': 'GND'},
    'C','','10 V X5R')
add('C23','1nF','GRM1885C1H102JA01D','Capacitor_SMD:C_0603_1608Metric',(4.18, 18.22, 180),
    {'1': 'SD_CT', '2': 'GND'},
    'C','','50 V C0G')
add('R30','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(3.78, 12.03, 180),
    {'1': 'SD_EN', '2': 'GND'},
    'R','','1%, 0603')
add('R31','4.7k','RC0603FR-074K7L','Resistor_SMD:R_0603_1608Metric',(31.97, 20.22, -90),
    {'1': 'GH_SENSE', '2': 'GH_STAT'},
    'R','','1%, 0603')
add('U9','SN74LVC1G17','SN74LVC1G17DBVR','Package_TO_SOT_SMD:SOT-23-5',(28.72, 17.98, 90),
    {'1': None, '2': 'UART_IN', '3': 'GND', '4': 'LOG_RX', '5': '+3V3'},
    'RX_Buffer','https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf','Ioff protected input with Schmitt trigger')
add('R32','100k','RC0603FR-07100KL','Resistor_SMD:R_0603_1608Metric',(30.86, 33.1, -90),
    {'1': 'UART_IN', '2': 'GND'},
    'R','','1%, 0603')
add('C24','100nF','GRM188R71C104KA01D','Capacitor_SMD:C_0603_1608Metric',(26.05, 17.8, -90),
    {'1': '+3V3', '2': 'GND'},
    'C','','16 V X7R')
add('R33','68k','RC0603FR-0768KL','Resistor_SMD:R_0603_1608Metric',(25.85, 23.83, -90),
    {'1': 'VIN', '2': 'BUCK_EN'},
    'R','','1%, 0603')
add('C25','1uF','GRM188R71A105KA61D','Capacitor_SMD:C_0603_1608Metric',(24.15, 23.83, 90),
    {'1': 'BUCK_EN', '2': 'GND'},
    'C','','10 V X7R')
for ref in ('U2','C6','R11','R12','R33','C25','L1'):
    x,y,rot=components[ref]['xy'];components[ref]['xy']=x+.5,y,rot
for d in components.values():
    d['origin']=d['fp']
    d['fp']='Blackbox:'+d['origin'].split(':')[1]
