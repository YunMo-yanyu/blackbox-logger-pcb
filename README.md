# Blackbox · Rev E

一块记录 UART 和经典 CAN 的小板。数据写入 microSD；电脑用同一根 USB-C 线供电、烧录、看实时数据、取日志。接外部 5 V 时还可用 ESP32-C3 的 Wi-Fi / BLE。这里是硬件工程，未附固件、电脑端程序或已验证的样机。

**首焊先留空 R13、R25。** R13 是预留的串口发送电阻，本版只收不发。R25 等 CH9101U 用 USB 配置并回读确认后再焊。成品不用跳线或切换开关。详见 [装配与首次配置](docs/Assembly.md)。

丝印 **B** 是 BOOT，**RST** 是 RESET。USB 与 TF 卡座用按图绘制的外形模型；下图不是实物照。

![正面](previews/Blackbox-3D-front.png)

## 接线

从元件面看，两个 GH 插口朝自己。两个插口都是 JST GH 1.25 mm，侧插。

| 接口 | 从左到右 | 用法 |
|:--|:--|:--|
| J1 UART | 5V / GND / TX / RX | 接 MC02 P13。USB 单供电时不接第 1 脚；接地和 RX。TX 为预留。 |
| J2 CAN | L / H | 只监听，板上不加终端；与总线用 J1.2 共地。 |
| J4 USB-C | USB 2.0 数据线 | 电脑须接受 500 mA 配置并保持端口唤醒。充电线不能代替数据线。 |

GH 的 5 V 优先。USB 供电时不启用无线，要求固件据此限制负载。若仅 USB 供电，电脑挂起、撤销配置或拔线会切断主电源。切换时能否保持写卡要在样机上验证。

![背面](previews/Blackbox-3D-back.png)

## 文件

- [KiCad 10 工程](hardware/Blackbox.kicad_pro) · [原理图 PDF](outputs/Blackbox-Schematic.pdf) · [铜层走线图](previews/Blackbox-RevE-Copper-View.png)
- [非阻容成本明细](outputs/BOM-Cost-No-RC.csv) · [报价与替换说明](docs/Cost.md)
- [采购 BOM](outputs/BOM.csv) · [分阶段装配表](outputs/Assembly-Stages.csv) · [位号图](outputs/Assembly-Top.svg)
- [仅裸板的 Gerber / 钻孔包](outputs/Blackbox-RevE-JLC-OSP-Gerber.zip) · [制板前检查](docs/JLC-Prototype.md)
- [原理、功耗与机械尺寸](docs/Engineering.md) · [首板验收清单](docs/Bringup.md) · [封装与图案来源](docs/Libraries.md)

板框 **49.9 × 43.5 mm**。天线向外伸 6 mm；与 Rev D 的三个固定孔位置相同，卡座和 USB‑C 位置有变。原生 USB Serial/JTAG 已改为独立 USB 转 UART0，使用 ROM 串口下载模式，不是 U 盘。

## 检查记录

KiCad 10.0.8 静态检查：ERC、DRC、未连接和原理图/PCB 一致性均为 0 项。详见 [交叉复核](reports/Peer.txt)、[电路与制板数据](reports/Hardware-audit.txt)、[走线几何](reports/Layout-E.txt)。在带 pcbnew Python 绑定的 KiCad 10 环境用 `bash scripts/check_release.sh` 可重新检查当前文件并导出制板数据，脚本不覆盖 KiCad 源图。

这是供试制验证的候选版。单线工作、电源切换、写卡丢帧、射频和温升均未实测，没有下单。
