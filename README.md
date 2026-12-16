# Blackbox  ·  Rev H

ESP32-S3 的双路记录板，硬件支持 3.3 V CMOS UART 与经典 CAN 收发、microSD、USB-C 刷机和有线数据，另有 Wi-Fi / BLE。**只有硬件，尚未做实板验证。** 记录、日志下载、实时查看和默认只听都需要应用固件。

**Rev H · C1 回流更新。** 主控左上角的 C1、C2 改为竖放。C1 到 U1 的电源和地都从顶层直接走，线宽 0.60 mm，不用绕到内层。只动了这两只电容和附近的电源、地线及过孔。请配套使用本次的安装坐标和制板文件，不要混用旧包。

与 Rev G 相比，物料只改了 U9 的首选厂牌，UMW SN74LVC1G17DBVR 和 TI 同型号二选一。

[单板采购清单（可点链接）](outputs/Blackbox-RevH-Buying-Guide.pdf) · [替代料复核与不换料的理由](docs/Sourcing.md)

[U9 装配方向](previews/Blackbox-RevH-Sourcing.png) · [走线几何尺寸](reports/Layout-H.txt) · [制板文件差异](reports/Fab-Delta-G-H.txt)

![顶层与底层走线，隐藏铺铜](previews/Blackbox-RevH-Copper-View.png)

- 共 63 件实装。已有 J1/J2 两只 GH 和 J3 卡座，另备非阻容 19 件、阻容 41 件。只买 N8，不用 N8R8。
- 42.5 × 43.5 mm 四层裸板，含天线和 USB 金属口约 42.96 × 49.50 mm，不含线头、卡及公差。
- UART TX/RX 为 GPIO35/21，R13 要焊。CAN TX/RX 为 GPIO48/47，GPIO36 接 Rs。复位待机和运行时只听不是一回事。没有新增发送门控，采集模式需由固件设置 LISTEN_ONLY。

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
- [正面](previews/Blackbox-3D-front.png) · [背面](previews/Blackbox-3D-back.png) · [铜层](previews/Blackbox-RevH-Copper-View.png)
- [电气及制造文件审计](reports/Hardware-audit.txt) · [与 G 版的逐项差异](reports/Delta-G-H.txt) · [模型间距](reports/Mechanical.txt) · [独立复建](reports/Rebuild.txt)

[打样数据](outputs/Blackbox-RevH-JLC-OSP-Gerber.zip) 仅含九个光绘层和两份钻孔文件。先核 CAM、物料及台架边界，装配物料以本版清单为准。

