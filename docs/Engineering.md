# Rev C · 设计、证据与取舍

以下分清三个层次：厂商给出的限制或参考值，本工程作出的选择，以及仍需实测的假设。没有把开源样板的成功当成本板的验证。

## 1. 先定接口，再排器件

- J1/J2 朝南，保持标准侧插 JST GH 封装原向。记录板焊盘中心从西向东，J1 为 19.975、21.225、22.475、23.725 mm；J2 为 34.675、35.925 mm。用实际焊盘与固定脚的坐标复核，未用原理图符号左右位置判断线序。[JST GH 图纸](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf)
- [达妙原厂资料库](https://github.com/dmBots/DM-MC02/tree/master/manual) 的主板图 P13 为 1=VCC_5V、2=GND、3=UART7_RX/PE07、4=UART7_TX/PE08。说明书 UART7 表是三行信号列表，**不要拿它代替四针 P13 的物理顺序**。供电说明提及对外 5 V 与 PWM、串口、CAN 共享 2 A，启用与实际余量按手里版本确认。查阅文件 SHA-256 前 12 位：说明书 9fbc4cc21753、原理图 3c1ca47e807d。
- 模组朝北，U1 中心距北边 7.1 mm，PCB 天线整体伸出；天线下不是只去掉正面铜，而是没有基板。所有层保留厂商封装天线禁布区，附近避免螺丝、金属外壳、电池、线缆与立板。选用带 PCB 天线的 **ESP32-C3-WROOM-02-N4**，不是 02U。[模组手册 §3/4/6/9/11](https://documentation.espressif.com/ESP32-C3-Wroom-02_datasheet_en.pdf) · [官方布局指引](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/pcb-layout-design.html)
- J3 朝南，置于 SPI 一侧，独立于 USB 和 CAN。J4 朝东，按键避开插头。H1/H2/H3 为 Ø2.2 mm 非金属化安装孔，建议 M2 尼龙件。孔中心距板左上角分别为 (3,3)、(46.9,34.2)、(29.2,34.2) mm。板宽 49.9 mm 是**标称值**；50 mm 是硬性配合极限时要让板厂确认外形正公差不超过 0.10 mm，另留 USB 插拔空间。

**公开设计怎么借鉴。** 读了 [SparkFun OpenLog Artemis 的实际 EAGLE 板图](https://github.com/sparkfun/OpenLog_Artemis/blob/f9c8e66b7da6f27a4bf9be55016c5b9231b9fb22/Hardware/SparkFun_Artemis_OpenLog.brd) 和同目录原理图。该板 J5 两面的 USB-C 数据接点合并后分别经过一次换层到 U10，J6 卡座在背面。本板也在插口附近合并翻转接点，但保留同面装配和免换层的数据线，便于检查。另一例是 [Take Flight with Feather 获奖项目 The Open Book](https://blog.adafruit.com/?p=422165) 的[后续开源 C1 板图](https://github.com/joeycastillo/The-Open-Book/blob/6bb483f92e58f4b75d8fcfc72c7c8022f19fe40b/OSO-BOOK-C1/OSO-BOOK-C1.kicad_pcb)：背面直接标注卡槽、复位和装配步骤。这里将下载、运行按键顺序和共地提醒印在背面。C1 是后续版本，不能由此断言这张图本身获奖。

## 2. 电源、参考层与信号回流

**器件数据。** U1 要求 3.0–3.6 V，外部供电能力至少 0.5 A；手册列出的 Wi-Fi 发射峰值 345 mA 是特定模式的数值，并不是整板最大输入。U2 采用 [TI TLV62569DBVR](https://www.ti.com/lit/ds/symlink/tlv62569.pdf)，2.5–5.5 V 工作输入，DBV 五脚版。按 §8.2、§10，L1=2.2 μH，C4=10 μF，C5=22 μF，R11/R12=453 kΩ/100 kΩ，C6=6.8 pF 跨高侧反馈电阻；理想输出为 0.6×(1+453/100)=**3.318 V**。并入 U1 与卡端各 10 μF 后，名义输出电容约 42 μF，需核 MLCC 直流偏压、温差和负载瞬态。[L1 数据表](https://www.bourns.com/docs/product-datasheets/srn4018.pdf) · [D1 数据表](https://www.diodes.com/datasheet/download/B140HW.pdf)

**回路。** 四层 1.6 mm：顶层元件与信号、L2 整地、L3 主 3V3 面、底层少量信号与电源。内层不布独立走线。顶层大部分接地焊盘用 0.30 mm 辐条、0.26 mm 间隔的热焊盘；USB 口近端接地和模组中央地等重回流处直连。参考 [TI TLV62569EVM-789 顶层布局、装配图和内层图](https://www.ti.com/lit/ug/slvuay6/slvuay6.pdf#page=4)，借鉴的是输入电容及功率地靠近、SW 节点局部化、反馈远离开关区，不照搬 1.8 V 的阻值与几何。C4 贴近 VIN；U2.3 到 L1.1 正面单段。R11、C6 从 C5 正端注入 3V3 面的过孔 (17.40,22.68) 单独引一条 9.828 mm 底层取样线；(26.35,24.80) 的取样孔用 L3 局部禁铺，防止就近并入电源面绕过取样线。坐标相对板左上角，单位 mm。不要删掉该禁铺区。取样阻抗、静噪与稳定性仍须上板复核。

### 2.1 供电优先级与限制

| 来源 | 路径和检查点 | 结果 |
|---|---|---|
| GH | J1.1 / TP5 → D1（B140HW，色环侧接 GH_PROT）→ U5.3 VIN1 | D1 只在 GH 支路，防正极反接；1 A 级，不是保险或过压保护。 |
| USB | J4 VBUS / TP7 → U6.1、U6.3 → U6.6 USB_LIM → U5.6 VIN2 | 电源经限流，数据使能仍由原始 VBUS 检测；无线和卡峰值可能超限。 |
| 选源后 | U5.2、U5.7 → VIN / TP6 → U2、C4；C13 就近旁路 | TP6 是降压前电压，不是恒定 5 V。TP2 测 3V3；TP1 为地。测试点只测不供电。 |

- **选择。** [TPS2116DRLR 数据表 §6–10](https://www.ti.com/lit/ds/symlink/tps2116.pdf) 的 DRL-8 版有外露引脚。两路使用稳压 4.75–5.25 V，芯片 5.5 V 工作上限不等于允许输入浪涌或 12/24 V。MODE 接 VIN1；R21 27.4 kΩ / R22 10 kΩ 将 GH_PROT 分压到 PR1。基准标称 1 V，对应 **D1 之后约 3.74 V**，不是 GH 插口的精确阈值。计入 0.92–1.08 V 基准、1% 电阻与 0.1 μA 输入漏电的一级估算约为 3.39–4.10 V；换算到 J1 还要加随电流变化的 D1 压降。GH 正常时即使 USB 电压更高也优先 GH；GH 降低到阈值以下且 USB 有效时切换。边界附近慢掉电或线束压降造成反复切换的风险须测。两路都低时不能保证输出。[TPS2113A 真值表](https://www.ti.com/lit/ds/symlink/tps2113a.pdf#page=7)在 VSNS 低时选较高输入，不等价于指定 USB，因此没有采用。
- **状态和反灌。** R24.2 为 ST，R24 上拉到 3V3；电源稳定时高表示选择 VIN1，低也可能是两路关闭或热保护，不代替输入电流测量。选源器采用先断后通，反向电流保护有阈值与响应时间，并非零泄漏或隔离。转向更低的输入时可能等待输出放电；快速掉电时另一路应至少有 2.5 V。信号引脚仍可能向已掉电设备供电，两侧必须共地并检查地环路。
- **瞬态。** C11、C12 各 1 μF 在选源输入，C14 在 USB 限流输入。[C13](https://www.murata.com/en-us/api/pdfdownloadapi?cate=luCeramicCapacitorsSMD&partno=GRM32ER61A107ME20L) 为标称 100 μF / 10 V X5R；需核直流偏压、容差、温度、ESR。用 0.40 A × 8 μs / 100 μF 估得跌落 32 mV，仅示意量级：8 μs 是 TI 5 V、10 Ω、10 μF 测试条件的典型值，不是本板最坏值。手册示例中 5 V 给 100 μF 启动充电就约 294 mA，还未计负载；软启动并非每次换源都触发。不能据此宣称切换不重启或写卡不丢数据。
- **USB 电流。** [TPS2553 表 9-2](https://www.ti.com/lit/ds/symlink/tps2553.pdf#page=21) 中 R23 = 66.5 kΩ、1% 对应限流门限低值/典型/高值 **351.2 / 396.7 / 448.7 mA**。选高电平使能 TPS2553DBVR，非 -1；FAULT_N 未接。此值不含原始 VBUS 上 R20 等消耗（5 V / 10 kΩ 约 0.5 mA），也不是插入峰值或主机授予的电流。USB 只应先做轻载试验。
- **GH 热预算。** 假设 3.318 V 侧 0.80 A、效率 85%、J1 低至 4.75 V、D1 压降 0.50 V、U5 按 60 mΩ 估算，U2 输入约 4.21 V、GH 电流约 0.74 A，D1 约 0.37 W。只是首板热测试工况，不是额定值，未计线阻、卡峰值和环境温升。GH 没有独立限流，先用受保护电源。

## 3. 独立采集通道

| 通道 | 模组 GPIO | 防护与约束 |
|---|---|---|
| 记录 UART | TX=1，RX=3 | 接口侧 D3，R13/R14 各串 1 kΩ。接收为主；需纯只收可不装 R13。串阻不是电平转换，也不是断电隔离。高波特率需用实线束看边沿。 |
| 经典 CAN | RX=10，未引出 TX | [SN65HVD230 §10.4.3](https://www.ti.com/lit/ds/symlink/sn65hvd230.pdf) 的 Rs、D 固定高，驱动器关、接收器开。**不得换成 231**。J2 到 D2 到 U3 都走正面，两线段长总和各 8.91 / 8.67 mm。无板载终端、无隔离、无 ACK，其他节点必须自行满足总线要求。 |
| microSD SPI | DO/MISO=4，CLK=5，DI/MOSI=6，CS=7 | R5=22 Ω 在时钟源侧，CMD、DAT0..3 各自 10 kΩ 上拉。DAT1/2 未接 GPIO 也有上拉。CD 开关触点 9/10 不使用，金属外壳接地。[Hirose 图](https://www.hirose.com/product/download/?distributor=chip1&lang=en&num=DM3AT-SF-PEJM5&type=2d) · [Espressif SD 上拉说明](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/peripherals/sd_pullup_requirements.html) |
| 恢复 UART0 | TX=21，RX=20 | TP1 地、TP2 3V3 测量点、TP3 T0、TP4 R0。与 J1 不是同一组线。 |
| 启动 | EN、IO9、IO8、IO2 | EN 10 kΩ + 1 μF；IO9、8、2 各 10 kΩ 上拉。启动脚均不接存储卡。SW1 下拉 EN，SW2 下拉 IO9。[启动模式](https://docs.espressif.com/projects/esptool/en/latest/esp32c3/advanced-topics/boot-mode-selection.html) |

## 4. USB-C 数据、烧录和双源边界

- [J4 USB4105](https://gct.co/files/drawings/usb4105.pdf) 是 USB 2.0 Type-C 母座，CC1/CC2 各自 5.1 kΩ 到地，SBU 不接，四个 VBUS 触点并联，屏蔽焊脚接地。无 PD 协商、无 CC 电流检测、功率支路有 U6 限流器。只允许设备角色。[TI Type-C 说明](https://www.ti.com/lit/an/sdaa284/sdaa284.pdf)
- [C3 硬件检查表](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/schematic-checklist.html)建议近端串阻；R15/R16 选 22 Ω，中心距对应模组焊盘约 1.73 mm，本版未留另加对地电容的焊位。GPIO19 D+、GPIO18 D− 接 [TS3USB30E](https://www.ti.com/lit/ds/symlink/ts3usb30e.pdf) 的公共端。S 接地，选 D1 通道；D2 通道 NC。D4、D5 改为两颗 [PESD5V0U1BA，图 9](https://assets.nexperia.com/documents/data-sheet/PESD5V0U1BA_BB_BL.pdf)，单线双向低电容 ESD。A6/B6、A7/B7 各自就近合并，走线穿过保护器件信号焊盘，地端各有两颗近孔，参考 [TI ESD 布局指南](https://www.ti.com/lit/an/slva680a/slva680a.pdf)。这不是整机抗扰度测试。
- 自供电时也不能无 VBUS 就让上游看到 D+ 上拉，参见 [USB-IF 回灌检查附录 F](https://usb.org/sites/default/files/USB-IFTestProc1_3.pdf)。R19 由 3V3 拉高 OE_N，VBUS 消失时 R20 放掉 Q1 栅电荷，U4 断开数据线；VBUS 存在时 [Q1](https://assets.nexperia.com/documents/data-sheet/2N7002.pdf) 下拉 OE_N 使能。这里是**存在检测**，不是精密欠压比较器，不能代替插拔波形、倒灌或合规测试。
- USB 仅全速 12 Mbit/s PHY，实际串行吞吐更低。数据线全走顶层，没有过孔。中段收紧，U4、保护器件及翻转接点处仍有展开；未做阻抗仿真或 TDR，不主张已实现 90 Ω。标准四层试制不要求加收阻抗控制费用，实际介质厚度、蚀刻、阻焊、同层铜和收发质量要另核。脚本按 ≤0.05 mm 步距，检查线中心以及横向 ±0.10、±0.20 mm：3,315 个 L2 样本没有落空。只说明几何参考，不能证明回流路径零电感。
- USB 单独供电仅用于烧录和轻载。枚举前后许可不同，不能默认 500 mA 或从两个 Rd 推出 1.5 A、3 A；上电脑前先测启动、枚举前、挂起和切换电流。并行无线与写卡先接 GH。
- [固定功能 USB Serial/JTAG](https://docs.espressif.com/projects/esp-idf/en/latest/esp32c3/api-guides/usb-serial-jtag-console.html) 可承载串行协议，不直接共享文件系统。运行态重配引脚、休眠、复位、烧录都可能令连接中断；[手动恢复和重置说明](https://docs.espressif.com/projects/esptool/en/latest/esp32c3/troubleshooting.html)。USB 或无线实时采集和下载需要以后实现单一写入者、文件一致性与断线恢复策略。

## 5. 保存后回读的几何差异

来自 [Rev B](../reports/Layout-B.txt) 与 [Rev C](../reports/Layout-C.txt)。同一量具脚本 scripts/layout_metrics.py 直接读保存的 PCB。USB 路径按模组脚到串阻、串阻到开关、开关到插座对应脚的最短铜线中心路径求和，不含元件内部和连接器接触长度。单位 mm。

| 指标 | Rev B | Rev C |
|---|---:|---:|
| USB 局部平行段中心距，x=37.00 到 39.50 | 1.900 | 0.500 |
| ESD 信号焊盘中心距 | 1.900 | 1.100 |
| ESD 地焊盘到最近接地孔 | 1.213 | 每路 0.800，两孔 |
| J4 至 ESD 最长路径 | 5.139 | 4.870 |
| A 面 D+/D− 长度绝对差 | 1.461 | 0.973 |
| B 面 D+/D− 长度绝对差 | 0.142 | 0.774 |
| SW 铜线长度及段数 | 3.996 / 3 | 3.312 / 1 |
| U2 VIN 到 C4 正极 | 1.840 | 1.752 |
| L1 输出到 C5 正极 | 4.152 | 3.502 |
| CAN 电源到 C7 | 2.837 | 2.267 |
| 卡电源到 C8 | 2.564 | 2.238 |
| USB 开关电源到 C10 | 1.900 | 1.870 |
| U1 入线宽度 | 0.600 | 0.700 |

**代价与边界。** 两种插向中较大的长度差减少约 33%，但 B 面失配增大，B 面接点至 ESD 也从 2.240 增至 2.328 mm；没有为了数字再加绕线。需用正反插、长时间连续传输和实际线缆验证。外形保持原尺寸，给手焊、固定件和线缆留空间。自动供电和独立保护使装板器件从 47 件增至 57 件。按[嘉立创工艺要求](https://www.jlc.com/portal/1/serviceGuide)分开检查过孔与插件槽：本版没有开窗盘中热孔；[钻孔读回](../reports/Hardware-audit.txt)核对 151 个 Ø0.60/0.30 mm 过孔、4 个宽 0.60 mm 金属化槽、无非金属化内槽。槽焊环 0.20 mm，高于指南极限 0.18 mm、低于建议 0.25 mm，需复核生产稿。部分紧邻焊盘的过孔不能保证孔内塞油，不依赖此工艺。主要接口和按键丝印为 1.00 / 0.16 mm；次要标记可能不清，装配请用位号图。
