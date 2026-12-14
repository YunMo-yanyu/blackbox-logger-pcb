# Blackbox Rev F

一块被动数据记录板。ESP32-S3 从 UART 和经典 CAN 接收数据，microSD 存储。左侧 USB-C 可用于 ROM 烧录；有线读日志、实时数据和 Wi-Fi / BLE 需要另写固件。仓库只放硬件。

**这是 EVT 验证样板，未做实物测试。** KiCad 10.0.8 的 ERC、DRC、未连接和原理图一致性均为 0。这个结果不代表普通电脑口冷启动、USB 挂起、插拔切换或任意 SD 卡写入已经通过测试。

![正面](previews/Blackbox-3D-front.png)
![背面](previews/Blackbox-3D-back.png)

## 与 Rev E 的区别

- 裸板 42.50 × 43.50 mm，宽少 7.40 mm，包围矩形面积减少 14.8%。天线向上伸出 6 mm，实装模型连左侧 USB 金属口约 42.96 × 49.50 mm，不含线、卡或公差。两个安装孔换位，原底座不能直接套用。
- ESP32-S3-WROOM-1-N8 的 D−/D+ 直连 USB-C，不需要 CH9101U、桥配置或再焊 R25。下载口和应用 USB 共用一套 PHY。
- 双肖特基自动合路，保留 Buck 和 USB 限流。两支路都可用时，压降后的电压较高者供电，接近时可能分流。不是固定 GH 优先，也不是无缝切换。
- 实装 77 → 60 件；除阻容后 24 → 22 件。移除 USB 桥、两只串口跨域门和 TPS2116，增加第二只 B140HW 及分立使能控制；模组成本随采购变化。R13 仍不装。

## 接口

从元件面看，GH 接口朝自己。J1 从左到右为 **5V / GND / TX / RX**（收发方向按本板），J2 为 **L / H**。被动串口只接对端 3.3 V TTL TX 到本板 RX，并共地。用电脑单线供电时不接 J1 的 5V，仍要从 J1 的 GND 接被测系统参考地。J2 不带地、无隔离、无 120 Ω 终端；仅接已正确终端的经典 CAN 网络。

**首次烧录**：用数据线连接电脑。必要时按住 B，点按并松开 RST，再松开 B；在电脑上选择新出现的 ESP32-S3 下载口。ROM 下载不依赖应用，也不依赖授权 GPIO。USB 供电时先禁无线、卡默认断电；日志读取和实时流需要后续固件，不能把待写卡直接共享给主机。

## 文件

- [KiCad 工程](hardware/Blackbox.kicad_pro) · [原理图源文件](hardware/Blackbox.kicad_sch) · [原理图 PDF](outputs/Blackbox-Schematic.pdf) · [布线图](previews/Blackbox-RevF-Copper-View.png)
- [实装 BOM](outputs/BOM.csv) · [装配清单，含 DNP](outputs/Assembly-Stages.csv) · [位号图](outputs/Assembly-Top.svg)
- [设计依据、功耗和接口](docs/Engineering.md) · [装配与首板验收](docs/Bringup.md) · [封装、复查与重建](docs/Libraries.md)
- [硬件检查](reports/Hardware-audit.txt) · [几何](reports/Layout-F.txt) · [模型](reports/Mechanical.txt) · [重建比对](reports/Rebuild.txt)

[Rev F Gerber 压缩包](outputs/Blackbox-RevF-JLC-OSP-Gerber.zip) 包含 9 个图形文件及 2 份钻孔文件，仅供样板 CAM 审核。无锡膏层，不含采购和贴装资料。未提交厂家或下单。请先读 [首板验收](docs/Bringup.md)。

