# Blackbox Rev C

一块给 UART 和经典 CAN 用的小记录板。板上有 microSD、Wi-Fi / BLE，USB-C 用来烧录，也留作有线读数。PCB 是 **49.9 × 37.5 mm**，四层。算上板边伸出的天线是 **49.9 × 43.5 mm**，装外壳记得给天线和插头留位置。

目前只有硬件。KiCad 的 ERC、DRC 和原理图对照已通过，还没打样；写卡、实时查看和日志下载要等固件和上位机。

![Blackbox Rev C 正面](previews/Blackbox-3D-front.png)

## 接线

元件面朝上，两个白色插口朝自己。针脚从左往右：

| 接口 | 针脚 |
| --- | --- |
| J1 · GH1.25 串口 | **5V / GND / TX / RX** |
| J2 · GH1.25 CAN | **L / H** |

TX/RX 从记录板这端算，电平是 3.3 V TTL。接达妙 MC02 的 UART7（P13）时，按针号 1 对 1 连，先核一下手里的线束和板子版本。CAN 只监听，不发帧、不回 ACK，板上没有 120 Ω 终端。J2 没有地线，通常通过 J1 的 GND 与总线共地；USB 供电时也一样。

## 供电和烧录

- J1 接稳压 5 V，别接 12 V 或 24 V。J1 和 USB-C 可以同时插，板子优先从 J1 取电；J1 断开后自动切到已接的 USB，不用跳帽。
- USB 单供电先用来烧录或轻载调试。要边写卡边开无线，先用 J1 供电。还没实测切换时是否会重启，正在写卡时先别拔电源。
- 用能传数据的 USB-C 线。按住 **BOOT**，点一下 **RESET**，再松开 **BOOT**。烧完再按一次 **RESET**。电脑找不到 USB 串口时，可以用板上的 UART0 测试点恢复，见[首板调试说明](docs/Bringup.md)。

## 改板或打样

- **改板：**用 KiCad 10 打开 [Blackbox.kicad_pro](hardware/Blackbox.kicad_pro)，本地库和工程一起放在 `hardware/`。需要跑检查和重新导出时，用 `bash scripts/check_release.sh`；它会覆盖原来的检查报告和导出件，不会重画 PCB。
- **打样：**上传 [Gerber + 钻孔 ZIP](outputs/Blackbox-RevC-JLC-OSP-Gerber.zip)，不用传整个仓库。嘉立创按四层 FR-4、1.6 mm、绿油、无铅 OSP、5 片、不拼板、不选阻抗下单。见[下单参数](docs/JLC-Prototype.md)。
- **焊板：**先看 [BOM](outputs/BOM.csv)、[原理图](outputs/Blackbox-Schematic.pdf)和[装配位号图](outputs/Assembly-Top.svg)。USB-C、卡座和无线模组有烙铁不容易够到的焊点，建议备热风或热台。

更多：[铜线顶视图](previews/Blackbox-RevC-Copper-View.png) · [布板笔记](docs/Engineering.md) · [检查报告](reports/)
