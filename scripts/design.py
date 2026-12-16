"""Blackbox Rev H: component master. Dimensions in mm, angles CCW, origin NW."""
from pathlib import Path
import uuid
ROOT=Path(__file__).resolve().parents[1]
HW=ROOT/'hardware'
NAME='Blackbox'
def uid(k):
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'urn:blackbox-revb:'+k))
sch_id=uid("root")
W,H=42.5,43.5
P='+3V3'; G='GND'; V='VIN'; V5='+5V_IN'
VB='VBUS';SDV='SD_3V3'
components={}
def add(ref,val,mpn,fp,xy,ns,kind=None,source='',note=''):
    nets={str(i):v for i,v in (ns.items() if isinstance(ns,dict) else enumerate(ns,1))}
    components[ref]=dict(ref=ref,val=val,mpn=mpn,fp=fp,xy=xy,nets=nets,kind=kind or ref[0],source=source,note=note)

# Preserve the established UUID namespace; do not rename symbols between revisions.
S3_NAMES=['GND', '3V3', 'EN', 'IO4', 'IO5', 'IO6', 'IO7', 'IO15', 'IO16', 'IO17', 'IO18', 'IO8', 'USB_DM', 'USB_DP', 'IO3', 'IO46', 'IO9', 'IO10', 'IO11', 'IO12', 'IO13', 'IO14', 'IO21', 'IO47', 'IO48', 'IO45', 'IO0', 'IO35', 'IO36', 'IO37', 'IO38', 'IO39', 'IO40', 'IO41', 'IO42', 'RXD0', 'TXD0', 'IO2', 'IO1', 'GND', 'GND_EP']

add('U2','TLV62569DBVR','TLV62569DBVR','Package_TO_SOT_SMD:SOT-23-5',(23.0, 28.55, -90),
    {'1': 'BUCK_EN', '2': 'GND', '3': 'SW', '4': 'VIN', '5': 'FB'},
    'Buck','https://www.ti.com/lit/ds/symlink/tlv62569.pdf','DBV / 5 pins, not P variant')

add('U3','SN65HVD230DR','SN65HVD230DR','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',(35.3, 27.35, -90),
    {'1': 'CAN_TX', '2': 'GND', '3': '+3V3', '4': 'CAN_RX', '5': None, '6': 'CAN_L', '7': 'CAN_H', '8': 'CAN_STB'},
    'CAN','https://www.ti.com/lit/ds/symlink/sn65hvd230.pdf','Rs direct GPIO36. Firmware listen-only by default; no hardware TX gate.')

add('J1','GH 1.25 / 4P','SM04B-GHS-TB(LF)(SN)','Connector_JST:JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal',(21.975, 40.2, 0),
    {'1': '+5V_IN', '2': 'GND', '3': 'TX', '4': 'RX', 'MP': 'GND'},
    'GH4','https://www.jst-mfg.com/product/pdf/eng/eGH.pdf','JST GH side-entry; MP = hold-downs')

add('J2','GH 1.25 / 2P','SM02B-GHS-TB(LF)(SN)','Connector_JST:JST_GH_SM02B-GHS-TB_1x02-1MP_P1.25mm_Horizontal',(35.3, 40.2, 0),
    {'1': 'CAN_L', '2': 'CAN_H', 'MP': 'GND'},
    'GH2','https://www.jst-mfg.com/product/pdf/eng/eGH.pdf','JST GH side-entry; MP = hold-downs')

add('J3','TF-115-BCP9','TF-115-BCP9','Blackbox:TF-115-BCP9',(10.975, 28.5, 0),
    {'1': 'SD_D2', '2': 'SD_CS', '3': 'SD_DI', '4': 'SD_3V3', '5': 'SD_CLK', '6': 'GND', '7': 'SD_DO', '8': 'SD_D1', '9': None, 'SH': 'GND'},
    'SD','https://www.xunpu.com.cn/product/191.html','XUNPU; CD not used, four solder tabs to GND')

add('D1','B140HW','B140HW-7','Diode_SMD:D_SOD-123',(20.42, 34.05, -90),
    {'1': 'VIN', '2': '+5V_IN'},
    'Schottky','https://www.diodes.com/datasheet/download/B140HW.pdf','1 A Schottky; stripe to VIN')

add('D2','PESD1CAN','PESD1CAN,215','Package_TO_SOT_SMD:SOT-23',(35.3, 33.85, 90),
    {'1': 'CAN_L', '2': 'CAN_H', '3': 'GND'},
    'TVS','https://assets.nexperia.com/documents/data-sheet/PESD1CAN.pdf','Nexperia SOT23 dual ESD')

add('D3','PESD5V0U1BA','PESD5V0U1BA','Diode_SMD:D_SOD-323',(22.68, 33.75, -90),
    {'1': 'GND', '2': 'TX'},
    'ESD1','https://www.umw-ic.com/static/pdf/ea096b4569a7723c33b147887e252158.pdf','UMW only, 5V bidirectional 3.5 pF max. SOD-323.')

add('D6','PESD5V0U1BA','PESD5V0U1BA','Diode_SMD:D_SOD-323',(24.86, 33.75, -90),
    {'1': 'GND', '2': 'RX'},
    'ESD1','https://www.umw-ic.com/static/pdf/ea096b4569a7723c33b147887e252158.pdf','UMW only, 5V bidirectional 3.5 pF max. SOD-323.')

add('L1','2.2uH','SWPA4018S2R2MT','Blackbox:L_Sunlord_SWPA4018S',(20.55, 24.1, 180),
    {'1': 'SW', '2': '+3V3'},
    'L','https://www.sunlordinc.com/uploads/files/20221122/SWPA%20series%20of%20SMD%20Power%20Inductor.pdf','Sunlord SWPA4018S2R2MT / 2.2 uH +/-20%, height 1.8 max; dedicated 1.1 x 3.7 lands')

add('C1','100nF','GRM188R71C104KA01D','Capacitor_SMD:C_0603_1608Metric',(12.00, 1.985, 90),
    {'1': '+3V3', '2': 'GND'},
    'C','','16 V X7R')

add('C2','10uF','GRM21BR61A106KE19L','Capacitor_SMD:C_0805_2012Metric',(10.20, 2.16, 90),
    {'1': '+3V3', '2': 'GND'},
    'C','','10 V X5R')

add('C3','1uF','GRM188R71A105KA61D','Capacitor_SMD:C_0603_1608Metric',(11.13, 4.59, 180),
    {'1': 'EN', '2': 'GND'},
    'C','','10 V X7R')

add('C4','4.7uF','GRM21BR71A475KA73L','Capacitor_SMD:C_0805_2012Metric',(20.3, 28.65, 90),
    {'1': 'VIN', '2': 'GND'},
    'C','','10 V X7R per TLV62569 reference')

add('C5','10uF','GRM31CR71E106KA12L','Capacitor_SMD:C_1206_3216Metric',(17.9, 28.9, -90),
    {'1': '+3V3', '2': 'GND'},
    'C','','25 V X7R')

add('C6','6.8pF','GRM1885C1H6R8DA01D','Capacitor_SMD:C_0603_1608Metric',(26.6, 29.75, 180),
    {'1': '+3V3', '2': 'FB'},
    'C','','50 V C0G')

add('C7','100nF','GRM188R71C104KA01D','Capacitor_SMD:C_0603_1608Metric',(34.65, 22.75, 0),
    {'1': '+3V3', '2': 'GND'},
    'C','','16 V X7R')

add('C8','100nF','GRM188R71C104KA01D','Capacitor_SMD:C_0603_1608Metric',(7.675, 25.35, 90),
    {'1': 'SD_3V3', '2': 'GND'},
    'C','','16 V X7R')

add('C9','10uF','GRM21BR61A106KE19L','Capacitor_SMD:C_0805_2012Metric',(14.18, 27.14, 180),
    {'1': 'SD_3V3', '2': 'GND'},
    'C','','10 V X5R')

add('R1','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(7.43, 4.34, 0),
    {'1': '+3V3', '2': 'EN'},
    'R','','1%, 0603')

add('R3','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(33.74, 11.06, -90),
    {'1': '+3V3', '2': 'BOOT'},
    'R','','1%, 0603')

add('R5','22R','RC0603FR-0722RL','Resistor_SMD:R_0603_1608Metric',(15.42, 21.27, 180),
    {'1': 'SCK_SRC', '2': 'SD_CLK'},
    'R','','1%, 0603')

add('R6','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(3.12, 24.44, -90),
    {'1': 'SD_3V3', '2': 'SD_D1'},
    'R','','1%, 0603')

add('R7','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(5.1, 24.44, -90),
    {'1': 'SD_3V3', '2': 'SD_DO'},
    'R','','1%, 0603')

add('R8','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(9.84, 24.5, -90),
    {'1': 'SD_3V3', '2': 'SD_DI'},
    'R','','1%, 0603')

add('R9','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(12.35, 24.33, -90),
    {'1': 'SD_3V3', '2': 'SD_CS'},
    'R','','1%, 0603')

add('R10','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(14.78, 24.33, -90),
    {'1': 'SD_3V3', '2': 'SD_D2'},
    'R','','1%, 0603')

add('R11','453k','RC0603FR-07453KL','Resistor_SMD:R_0603_1608Metric',(26.6, 28.05, 180),
    {'1': '+3V3', '2': 'FB'},
    'R','','1%, 0603')

add('R12','100k','RC0603FR-07100KL','Resistor_SMD:R_0603_1608Metric',(26.6, 26.35, 0),
    {'1': 'FB', '2': 'GND'},
    'R','','1%, 0603')

add('R13','1k','RC0603FR-071KL','Resistor_SMD:R_0603_1608Metric',(27.4, 33, 90),
    {'1': 'TX', '2': 'LOG_TX'},
    'R','','1k series, fitted. 3.3 V TTL to powered input only; no isolation.')


add('R14','1k','RC0603FR-071KL','Resistor_SMD:R_0603_1608Metric',(29.2, 33, 90),
    {'1': 'RX', '2': 'UART_IN'},
    'R','','1%, 0603')

add('TP1','GND','—','TestPoint:TestPoint_Pad_D1.0mm',(35.63, 1.7, 0),
    {'1': 'GND'},
    'TP','','Sense only; 1.0 mm')

add('TP2','+3V3','—','TestPoint:TestPoint_Pad_D1.0mm',(35.63, 4.32, 0),
    {'1': '+3V3'},
    'TP','','Sense only; 1.0 mm')

add('TP3','U0_TX','—','TestPoint:TestPoint_Pad_D1.0mm',(33.8, 6.55, 0),
    {'1': 'U0_TX'},
    'TP','','Sense only; 1.0 mm')

add('TP4','U0_RX','—','TestPoint:TestPoint_Pad_D1.0mm',(33.8, 3.3, 0),
    {'1': 'U0_RX'},
    'TP','','Sense only; 1.0 mm')

add('H1','M2','—','MountingHole:MountingHole_2.2mm_M2',(2.85, 2.53, 0),
    {},
    'Hole','','Ø2.2 mm NPTH, nylon hardware')

add('H2','M2','—','MountingHole:MountingHole_2.2mm_M2',(39.55, 2.85, 0),
    {},
    'Hole','','Ø2.2 mm NPTH, nylon hardware')

add('H3','M2','—','MountingHole:MountingHole_2.2mm_M2',(29.2, 40.2, 0),
    {},
    'Hole','','Ø2.2 mm NPTH, nylon hardware')

add('J4','TYPE-C-31-M-12','TYPE-C-31-M-12','Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12',(2.66, 17.515, -90),
    {'A1': 'GND', 'B1': 'GND', 'A12': 'GND', 'B12': 'GND', 'A4': 'VBUS', 'B4': 'VBUS', 'A9': 'VBUS', 'B9': 'VBUS', 'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_DP', 'B6': 'USB_DP', 'A7': 'USB_DM', 'B7': 'USB_DM', 'A8': None, 'B8': None, 'SH': 'GND'},
    'USB_C','https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948','HRO USB 2.0 sink. Pin pitch 0.5 mm; no PD.')

add('U6','TPS2553DBVR','TPS2553DBVR','Package_TO_SOT_SMD:SOT-23-6',(2.69, 8.64, 90),
    {'1': 'VBUS', '2': 'GND', '3': 'USB_RUN', '4': None, '5': 'ILIM', '6': 'USB_LIM'},
    'PortLimit','https://www.ti.com/lit/ds/symlink/tps2553.pdf','Active-high EN; 66.5k nominal 397mA. Not the -1 latch-off variant.')

add('C12','100nF','GRM188R71C104KA01D','Capacitor_SMD:C_0603_1608Metric',(7.63, 8.97, -90),
    {'1': 'USB_LIM', '2': 'GND'},
    'C','','16 V X7R')

add('C14','1uF','GRM188R71A105KA61D','Capacitor_SMD:C_0603_1608Metric',(2.42, 11.44, 0),
    {'1': 'VBUS', '2': 'GND'},
    'C','','10 V X7R')

add('R23','66.5k','RC0603FR-0766K5L','Resistor_SMD:R_0603_1608Metric',(3.12, 5.81, 0),
    {'1': 'ILIM', '2': 'GND'},
    'R','','1%, 0603')

add('TP5','+5V_IN','—','TestPoint:TestPoint_Pad_D1.5mm',(17.78, 34.1, 0),
    {'1': '+5V_IN'},
    'TP','','Sense only; no power injection')

add('TP6','VIN','—','TestPoint:TestPoint_Pad_D1.0mm',(16.57, 24.1, 0),
    {'1': 'VIN'},
    'TP','','Sense only; no power injection')

add('TP7','VBUS','—','TestPoint:TestPoint_Pad_D1.0mm',(40.5, 34.7, 0),
    {'1': 'VBUS'},
    'TP','','Sense only; 1.0 mm')

add('D4','PESD5V0U1BA','PESD5V0U1BA','Diode_SMD:D_SOD-323',(8.96, 19.165, 90),
    {'1': 'GND', '2': 'USB_DP'},
    'ESD1','https://www.umw-ic.com/static/pdf/ea096b4569a7723c33b147887e252158.pdf','UMW only, 5V bidirectional 3.5 pF max. SOD-323.')

add('D5','PESD5V0U1BA','PESD5V0U1BA','Diode_SMD:D_SOD-323',(8.96, 15.865, -90),
    {'1': 'GND', '2': 'USB_DM'},
    'ESD1','https://www.umw-ic.com/static/pdf/ea096b4569a7723c33b147887e252158.pdf','UMW only, 5V bidirectional 3.5 pF max. SOD-323.')

add('SW1','RESET','TS-1088-AR02016','Button_Switch_SMD:SW_SPST_TS-1088-xR020',(38.1, 7.85, 0),
    {'1': 'EN', '2': 'GND'},
    'Button','https://atta.szlcsc.com/upload/public/pdf/source/20250228/25197FFBD8C324CED9BAE653CB77866F.pdf','XUNPU, two leads, top actuated NO')

add('SW2','BOOT','TS-1088-AR02016','Button_Switch_SMD:SW_SPST_TS-1088-xR020',(38.1, 13.15, 0),
    {'1': 'BOOT', '2': 'GND'},
    'Button','https://atta.szlcsc.com/upload/public/pdf/source/20250228/25197FFBD8C324CED9BAE653CB77866F.pdf','XUNPU, two leads, top actuated NO')

add('U8','TPS22918','TPS22918DBVR','Package_TO_SOT_SMD:SOT-23-6',(10.43, 9.18, -90),
    {'1': '+3V3', '2': 'GND', '3': 'SD_EN', '4': 'SD_CT', '5': 'SD_3V3', '6': 'SD_3V3'},
    'SD_Switch','https://www.ti.com/lit/ds/symlink/tps22918.pdf','DBV; QOD linked to VOUT. CT=1 nF.')

add('C22','1uF','GRM188R71A105KA61D','Capacitor_SMD:C_0603_1608Metric',(11.3, 6.28, 180),
    {'1': '+3V3', '2': 'GND'},
    'C','','10 V X7R')

add('C23','1nF','GRM1885C1H102JA01D','Capacitor_SMD:C_0603_1608Metric',(9.58, 12.1, 180),
    {'1': 'SD_CT', '2': 'GND'},
    'C','','50 V C0G')

add('R30','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(8.05, 6.14, 180),
    {'1': 'SD_EN', '2': 'GND'},
    'R','','1%, 0603')

add('U9','SN74LVC1G17','UMW SN74LVC1G17DBVR','Package_TO_SOT_SMD:SOT-23-5',(34.93, 19.07, 90),
    {'1': None, '2': 'UART_IN', '3': 'GND', '4': 'LOG_RX', '5': '+3V3'},
    'RX_Buffer','https://www.umw-ic.com/static/pdf/1665cf75375b4edd6148a1288b6c2adf.pdf','UMW / C17J / SOT23-5. Qualified pin-compatible option: TI SN74LVC1G17DBVR (fit one only); bench verification pending.')

add('R32','100k','RC0603FR-07100KL','Resistor_SMD:R_0603_1608Metric',(30.86, 33.1, -90),
    {'1': 'UART_IN', '2': 'GND'},
    'R','','1%, 0603')

add('C24','100nF','GRM188R71C104KA01D','Capacitor_SMD:C_0603_1608Metric',(34.755, 15.94, 0),
    {'1': '+3V3', '2': 'GND'},
    'C','','16 V X7R')

add('R24','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(31.145,21.1,180),
    {'1': '+3V3', '2': 'CAN_TX'},
    'R','','10k passive idle bias, not TX gating. 1%, 0603')

add('R25','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(38.40,17.41,180),
    {'1': '+3V3', '2': 'CAN_STB'},
    'R','','10k standby reset bias. Direct IO36 low in active use, high in USB suspend. 1%, 0603')

add('R33','68k','RC0603FR-0768KL','Resistor_SMD:R_0603_1608Metric',(26.35, 23.83, -90),
    {'1': 'VIN', '2': 'BUCK_EN'},
    'R','','1%, 0603')

add('C25','1uF','GRM188R71A105KA61D','Capacitor_SMD:C_0603_1608Metric',(24.65, 23.83, 90),
    {'1': 'BUCK_EN', '2': 'GND'},
    'C','','10 V X7R')

add('U1','ESP32-S3-WROOM-1-N8','ESP32-S3-WROOM-1-N8','RF_Module:ESP32-S3-WROOM-1',(22.8, 6.75, 0),
    {'1': 'GND', '2': '+3V3', '3': 'EN', '4': 'VBUS_SNS', '5': None, '6': None, '7': 'SD_EN', '8': None, '9': None, '10': None, '11': None, '12': None, '13': 'DM_IO', '14': 'DP_IO', '15': None, '16': None, '17': 'SD_DO', '18': 'SCK_SRC', '19': 'SD_DI', '20': 'SD_CS', '21': None, '22': None, '23': 'LOG_RX', '24': 'CAN_RX', '25': 'CAN_TX', '26': None, '27': 'BOOT', '28': 'LOG_TX', '29': 'CAN_STB', '30': None, '31': 'USB_GRANT', '32': None, '33': None, '34': None, '35': None, '36': 'U0_RX', '37': 'U0_TX', '38': None, '39': None, '40': 'GND', '41': 'GND'},
    'WROOM','https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf','Onboard antenna, 8 MB quad flash; no PSRAM, not 1U')

add('D7','B140HW','B140HW-7','Diode_SMD:D_SOD-123',(5.64, 9.26, 90),
    {'1': 'VIN', '2': 'USB_LIM'},
    'Schottky','https://www.diodes.com/datasheet/download/B140HW.pdf','1 A Schottky; stripe to VIN')

add('Q1','PDTC114ET','PDTC114ET,215','Package_TO_SOT_SMD:SOT-23',(40.15, 21.75, 180),
    {'1': 'GH_CTL', '2': 'GND', '3': 'USB_RUN'},
    'RET','https://assets.nexperia.com/documents/data-sheet/PDTC114ET.pdf','NPN RET 10k/10k. 1 IN, 2 GND, 3 OUT.')

add('Q2','PDTC114ET','PDTC114ET,215','Package_TO_SOT_SMD:SOT-23',(40.15, 25.6, 180),
    {'1': 'USB_GRANT', '2': 'GND', '3': 'GH_CTL'},
    'RET','https://assets.nexperia.com/documents/data-sheet/PDTC114ET.pdf','NPN RET 10k/10k. 1 IN, 2 GND, 3 OUT.')

add('R15','22R','RC0603FR-0722RL','Resistor_SMD:R_0603_1608Metric',(11.52, 16.01, 0),
    {'1': 'USB_DM', '2': 'DM_IO'},
    'R','','1%, 0603')

add('R16','22R','RC0603FR-0722RL','Resistor_SMD:R_0603_1608Metric',(11.52, 18.0, 0),
    {'1': 'USB_DP', '2': 'DP_IO'},
    'R','','1%, 0603')

add('R17','5.1k','RC0603FR-075K1L','Resistor_SMD:R_0603_1608Metric',(11.45, 13.72, 0),
    {'1': 'CC1', '2': 'GND'},
    'R','','1%, 0603')

add('R18','5.1k','RC0603FR-075K1L','Resistor_SMD:R_0603_1608Metric',(1.16, 24.44, -90),
    {'1': 'CC2', '2': 'GND'},
    'R','','1%, 0603')

add('R19','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(7.43, 1.24, 180),
    {'1': 'VBUS', '2': 'VBUS_SNS'},
    'R','','1%, 0603')

add('R20','13.3k','RC0603FR-0713K3L','Resistor_SMD:R_0603_1608Metric',(7.43, 2.79, 0),
    {'1': 'VBUS_SNS', '2': 'GND'},
    'R','','1%, 0603')

add('R21','4.7k','RC0603FR-074K7L','Resistor_SMD:R_0603_1608Metric',(39.75, 29.25, 0),
    {'1': '+5V_IN', '2': 'GH_CTL'},
    'R','','1%, 0603')

add('R22','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(39.84, 31.55, 0),
    {'1': 'VBUS', '2': 'USB_RUN'},
    'R','','1%, 0603')

# Use the checked-in per-project footprints, not whatever version is globally installed.
for d in components.values():
    d['origin']=d['fp']
    d['fp']='Blackbox:'+d['origin'].split(':')[1]
