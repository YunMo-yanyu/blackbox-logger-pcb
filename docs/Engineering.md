# Rev B · 设计、证据与取舍

以下分清三个层次：厂商给出的限制或参考值，本工程作出的选择，以及仍需实测的假设。没有把开源样板的成功当成本板的验证。

## 1. 先定接口，再排器件

- J1/J2 朝南，保持标准侧插 JST GH 封装原向。记录板焊盘中心从西向东，J1 为 19.975、21.225、22.475、23.725 mm；J2 为 34.675、35.925 mm。用实际焊盘与固定脚的坐标复核，未用原理图符号左右位置判断线序。[JST GH 图纸](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf)
- [达妙原厂资料库](https://github.com/dmBots/DM-MC02/tree/master/manual) 的主板图 P13 为 1=VCC_5V、2=GND、3=UART7_RX/PE07、4=UART7_TX/PE08。说明书 UART7 表是三行信号列表，**不要拿它代替四针 P13 的物理顺序**。供电说明提及对外 5 V 与 PWM、串口、CAN 共享 2 A，启用与实际余量按手里版本确认。查阅文件 SHA-256 前 12 位：说明书 9fbc4cc21753、原理图 3c1ca47e807d。
- 模组朝北，U1 中心距北边 7.1 mm，PCB 天线整体伸出；天线下不是只去掉正面铜，而是没有基板。所有层保留厂商封装天线禁布区，附近避免螺丝、金属外壳、电池、线缆与立板。选用带 PCB 天线的 **ESP32-C3-WROOM-02-N4**，不是 02U。[模组手册 §3/4/6/9/11](https://documentation.espressif.com/ESP32-C3-Wroom-02_datasheet_en.pdf) · [官方布局指引](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/pcb-layout-design.html)
- J3 朝南，置于 SPI 一侧，独立于 USB 和 CAN。J4 朝东，按钮和跳线避开插头。H1/H2/H3 为 Ø2.2 mm 非金属化安装孔，建议 M2 尼龙件。孔中心距板左上角分别为 (3,3)、(46.9,34.2)、(29.2,34.2) mm。板宽 49.9 mm 是**标称值**；50 mm 是硬性配合极限时要让板厂确认外形正公差不超过 0.10 mm，另留 USB 插拔空间。
- 案例取舍：[2022 Hackaday Prize 参赛记录仪](https://hackaday.io/project/187504/instructions) 强调手焊间距；[Take Flight with Feather 获奖项目 The Open Book](https://blog.adafruit.com/?p=422165) 的[后续开源 C1 版](https://github.com/joeycastillo/The-Open-Book/tree/6bb483f92e58f4b75d8fcfc72c7c8022f19fe40b/OSO-BOOK-C1)把装配方向与接口用途放在板上。这里借鉴分区和标注方式，不复制其电路；GH 信号、选电源、下载按键及恢复点在丝印标出，其余位号留在装配图。

## 2. 电源、参考层与信号回流

**器件数据。** U1 要求 3.0–3.6 V，外部供电能力至少 0.5 A；手册列出的 Wi-Fi 发射峰值 345 mA 是特定模式的数值，并不是整板最大输入。U2 采用 [TI TLV62569DBVR](https://www.ti.com/lit/ds/symlink/tlv62569.pdf)，2.5–5.5 V 工作输入，DBV 五脚版。按 §8.2、§10，L1=2.2 μH，C4=10 μF，C5=22 μF，R11/R12=453 kΩ/100 kΩ，C6=6.8 pF 跨高侧反馈电阻；理想输出为 0.6×(1+453/100)=**3.318 V**。并入 U1 与卡端各 10 μF 后，名义输出电容约 42 μF，需核 MLCC 直流偏压、温差和负载瞬态。[L1 数据表](https://www.bourns.com/docs/product-datasheets/srn4018.pdf) · [D1 数据表](https://www.diodes.com/datasheet/download/B140HW.pdf)

**工程决定。** 四层 1.6 mm：L1 元件和信号、L2 整地、L3 3V3、L4 少量低速信号与电源。内层不布独立走线，F.Cu 地铜用 0.30 mm 热焊盘辐条、0.26 mm 间隔，并补接地过孔；USB 口近端接地及模组散热区例外。C4 到 U2 VIN 焊盘中心 1.84 mm；开关节点仅正面、段长总和 4.00 mm，电感、输入输出电容和反馈分开。C1 至 U1 电源、C7 至 CAN 电源、C8 至卡电源中心距分别为 1.98、2.84、2.56 mm。90°锐拐不是验收条件本身；更重要的是电流环面积、反向路径和连续参考面。

**供电边界。** J5 仅靠单个两针帽择一供电，没有自动切换。D1 为选中电源后的 1 A 肖特基防反，不能防 12/24 V 误接，也不是限流器。输入使用稳压 5 V，建议 4.75–5.25 V。按 3.318 V 侧 0.80 A 临时预算、降压效率 85%、D1 压降 0.50 V、输入 4.75 V 估算，输入约 0.735 A，D1 发热约 0.37 W；这是**热验证工况，不是已验证持续额定值**。卡片峰值、线损、板温和射频发射共同决定余量。不要用开关芯片的 2 A 标称去推导接口可用电流。两路地相连，有地环风险。

## 3. 独立采集通道

| 通道 | 模组 GPIO | 防护与约束 |
|---|---|---|
| 记录 UART | TX=1，RX=3 | 接口侧 D3，R13/R14 各串 1 kΩ。接收为主；需纯只收可不装 R13。串阻不是电平转换，也不是断电隔离。高波特率需用实线束看边沿。 |
| 经典 CAN | RX=10，未引出 TX | [SN65HVD230 §10.4.3](https://www.ti.com/lit/ds/symlink/sn65hvd230.pdf) 的 Rs、D 固定高，驱动器关、接收器开。**不得换成 231**。J2 到 D2 到 U3 都走正面，两线段长总和各 8.91 / 8.67 mm。无板载终端、无隔离、无 ACK，其他节点必须自行满足总线要求。 |
| microSD SPI | DO/MISO=4，CLK=5，DI/MOSI=6，CS=7 | R5=22 Ω 在时钟源侧，CMD、DAT0..3 各自 10 kΩ 上拉。DAT1/2 未接 GPIO 也有上拉。CD 开关触点 9/10 不使用，金属外壳接地。[Hirose 图](https://www.hirose.com/product/download/?distributor=chip1&lang=en&num=DM3AT-SF-PEJM5&type=2d) · [Espressif SD 上拉说明](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/peripherals/sd_pullup_requirements.html) |
| 恢复 UART0 | TX=21，RX=20 | TP1 地、TP2 3V3 测量点、TP3 T0、TP4 R0。与 J1 不是同一组线。 |
| 启动 | EN、IO9、IO8、IO2 | EN 10 kΩ + 1 μF；IO9、8、2 各 10 kΩ 上拉。启动脚均不接存储卡。SW1 下拉 EN，SW2 下拉 IO9。[启动模式](https://docs.espressif.com/projects/esptool/en/latest/esp32c3/advanced-topics/boot-mode-selection.html) |

## 4. USB-C 数据、烧录和双源边界

- [J4 USB4105](https://gct.co/files/drawings/usb4105.pdf) 是 USB 2.0 Type-C 母座，CC1/CC2 各自 5.1 kΩ 到地，SBU 不接，四个 VBUS 触点并联，屏蔽焊脚接地。无 PD 协商、无 CC 电流检测、无独立限流器。只允许设备角色。[TI Type-C 说明](https://www.ti.com/lit/an/sdaa284/sdaa284.pdf)
- [C3 硬件检查表](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/schematic-checklist.html)建议近端串阻；R15/R16 选 22 Ω，中心距对应模组焊盘约 1.73 mm，本版未留另加对地电容的焊位。GPIO19 D+、GPIO18 D− 接 [TS3USB30E](https://www.ti.com/lit/ds/symlink/ts3usb30e.pdf) 的公共端。S 接地，选 D1 通道；D2 通道 NC。D4 用 [PESD5V0U2BT](https://assets.nexperia.com/documents/data-sheet/PESD5V0U2BT.pdf) 低电容双向 ESD 靠近插口，A6/B6、A7/B7 分别短接。
- 自供电时也不能无 VBUS 就让上游看到 D+ 上拉，参见 [USB-IF 回灌检查附录 F](https://usb.org/sites/default/files/USB-IFTestProc1_3.pdf)。R19 由 3V3 拉高 OE_N，VBUS 消失时 R20 放掉 Q1 栅电荷，U4 断开数据线；VBUS 存在时 [Q1](https://assets.nexperia.com/documents/data-sheet/2N7002.pdf) 下拉 OE_N 使能。这里是**存在检测**，不是精密欠压比较器，不能代替插拔波形、倒灌或合规测试。
- USB 仅全速 12 Mbit/s PHY，实际串行吞吐更低。数据线全走顶层，没有过孔。D4 两侧受 1.90 mm 脚距、USB-C 翻转接点和 U4 扇出限制，**不是全程紧耦合差分对**；未做阻抗仿真或 TDR。向板厂确认实际 L1–L2 介质、铜厚、阻焊、同层地距，再评估 90 Ω ±10% 目标。脚本每 ≤0.05 mm 检查一次走线中心下方有无 L2 铜；不代表附近回流路径零电感。
- 选 USB 档仅为程序下载及轻载。枚举前后电流许可不同；不能默认 500 mA，更不能由两颗 Rd 推出 1.5 A 或 3 A。首测用已确认电源能力、支持数据的受保护端口，核实浪涌与枚举前消耗。并行无线发射和写卡先用外部 GH 供电。USB 口仅做数据时也会有 R20 等小电流。
- [固定功能 USB Serial/JTAG](https://docs.espressif.com/projects/esp-idf/en/latest/esp32c3/api-guides/usb-serial-jtag-console.html) 可承载串行协议，不直接共享文件系统。运行态重配引脚、休眠、复位、烧录都可能令连接中断；[手动恢复和重置说明](https://docs.espressif.com/projects/esptool/en/latest/esp32c3/troubleshooting.html)。USB 或无线实时采集和下载需要以后实现单一写入者、文件一致性与断线恢复策略。
