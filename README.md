# Blackbox  ·  Rev G

ESP32-S3 的双路记录板，硬件支持 3.3 V UART 与经典 CAN 收发，microSD 存储，USB-C 刷机和有线数据，另有 Wi-Fi / BLE。**只有硬件，尚未做实板验证。** 记录、日志下载、实时查看和默认只听都需要应用固件。

![主要接口改动](previews/Blackbox-RevG-Changes.png)

## 和 Rev F 有什么不同

- 串口 TX 改到 GPIO35。原本不装的 R13（1 kΩ）现在焊上，RX 仍是 GPIO21。
- CAN TX 接 GPIO48，RX 仍为 GPIO47。GPIO36 直接接收发器的 Rs，R24、R25 各用一颗 10 kΩ 上拉；没有另加发送门控。**复位时的低功耗待机不等于运行时只听。** 默认采集必须由固件设为 LISTEN_ONLY。
- 降压仍用 TLV62569DBVR。L1 换成顺络 **SWPA4018S2R2MT**，用了专用焊盘，不再沿用原电感封装。整板 63 件实装，没有选焊位。
- 裸板仍为 42.5 × 43.5 mm、四层。天线向上伸 6 mm，计入左侧 USB 金属口约 42.96 × 49.50 mm，未含线头、卡及装配公差。安装孔和接口位置不变。

## 接线

元件朝上、两只 GH 插口朝自己。方向从记录板看：

| 接口 | 从左到右 |
|---|---|
| J1 · GH 1.25 | 5V 输入、GND、TX、RX |
| J2 · GH 1.25 | CAN L、CAN H |

J2 不带地，不隔离，无板载 120 Ω。使用 J1 的 GND 共参考，USB 单供时 J1 的 5V 脚留空。TX 只能接已上电的 3.3 V 接收端；不需要 UART 发送时线束可只接 GND 和 RX。不要插到未经确认的在用总线。

USB 单线需使用支持数据的线和允许相应供电的电脑端口。供电未配置、宿主挂起、无线满载和切换瞬间都有条件限制，不能承诺任意端口下全负荷或录制不中断。

## 工程

- [KiCad 10 工程](hardware/Blackbox.kicad_pro) · [原理图 PDF](outputs/Blackbox-Schematic.pdf) · [装配位号图](outputs/Assembly-Top.svg) · [BOM](outputs/BOM.csv) · [逐件装配表](outputs/Assembly-Stages.csv)
- [收发和 L1 选型、采购](docs/Interfaces.md) · [电源及设计说明](docs/Engineering.md) · [首板验收](docs/Bringup.md) · [封装来源与复建](docs/Libraries.md)
- [正面](previews/Blackbox-3D-front.png) · [背面](previews/Blackbox-3D-back.png) · [铜层](previews/Blackbox-RevG-Copper-View.png)
- [电气及制造文件审计](reports/Hardware-audit.txt) · [与 F 版的逐项差异](reports/Delta-F-G.txt) · [模型间距](reports/Mechanical.txt) · [独立复建](reports/Rebuild.txt)

[打样数据](outputs/Blackbox-RevG-JLC-OSP-Gerber.zip) 仅含九个光绘层和两份钻孔文件。先核 CAM、物料及台架边界，不要混用旧版。

