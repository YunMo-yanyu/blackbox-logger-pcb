# Rev E 的设计取舍和数值边界

以下是图纸核对和计算，不是实测。设计对象是独立的被动记录器，默认不向任何外部总线发送数据。

## 接口与机械

按 [达妙 MC02 原厂资料](https://github.com/dmBots/DM-MC02/tree/master/manual) 的主板 P13 核对。两端均指板端插座脚号，不以线色或插头外观推断。接线前用通断档再确认实板版本。

| 本板 J1 | MC02 P13 | 备注 |
|---|---|---|
| 1 · 5 V | 1 · VCC_5V | 仅 GH 外供时连接；单线 USB 模式抽掉该芯 |
| 2 · GND | 2 · GND | 必接。只接 CAN 时也须把此脚接总线参考地 |
| 3 · TX | 3 · UART7_RX / PE07 | R13 不装，留空即可 |
| 4 · RX | 4 · UART7_TX / PE08 | 3.3 V 逻辑，U9 有 Ioff 断电保护 |

J2 为 1=L、2=H，接已经正确终接、有正常应答节点的经典 CAN。U3 [SN65HVD230](https://www.ti.com/lit/ds/symlink/sn65hvd230.pdf) 的 D、Rs 接 3V3，接收有效、发送器关闭，包括不发 ACK。板上无终端、无隔离、无需接发射脚。支线尽量短。本板未设计给有地电位差的系统。

板框以左上为 (0,0)，X 向右、Y 向下，单位 mm。下表为 KiCad 封装原点。换了卡座和 USB 座，不能拿原点之差直接当作配合面的移动量。

| 位置 | Rev D | Rev E |
|---|---|---|
| H1 / H2 / H3 | (3,3) / (46.9,40.2) / (29.2,40.2) | 不变，三孔 Ø2.2，建议尼龙 M2 |
| J1 / J2 | (21.85,40.2) / (35.30,40.2) | (21.975,40.2) / (35.30,40.2) |
| J3 | (8.3,34.7) | (10.975,28.50)，新原点为 1 脚 |
| J4 | (46.225,12.25) | (46.19,21.15)，中心线南移 8.9 |
| 板框 | 49.9 × 43.5 | 外包络不变，USB 位置内收 1.05 |

J1/J2 南侧沿用原配合方向，J1 向右移 0.125。J3 壳口平南边 Y=43.50，卡按到底、正常、弹出约再伸 1.32、2.50、5.60。J4 局部板边 X=48.85；HRO 的前唇估计 X≈49.33，比局部板边外伸约 0.48。凹位直边 Y=14.20–27.45，留意大胶套。天线向北伸 6 mm，板和模组名义外廓 49.9 × 49.5，不含公差、插头、卡和线缆弯折；不要按 50 mm 极限制死。天线周围不要放金属、铜皮或线缆。见 [独立复核](../reports/Peer.txt)。

## 取舍与参考

- ESP32‑C3 的 USB Serial/JTAG 可以判主机活动，但检测到 SOF 不等于主机已接受大电流配置。未能找到 ROM 阶段独立可靠的应用外授权门控。换 S3 并靠应用 USB OTG 也不能直接证明空片与 ROM 路径合规。改用 CH9101U 的 ACT#；相比更便宜的 CH9102F，避开 QFN 和需核实配置功能的旧批次。保留独立的 USB 电流限制、电源优先选择、卡供电开关和双向断电缓冲。目标是整板可焊可测，而非只比桥价。
- [SparkFun OpenLog Artemis](https://github.com/sparkfun/OpenLog_Artemis/blob/main/Firmware/OpenLog_Artemis/lowerPower.ino) 对 SD 分域和反灌的处理，落实为本板 U8、卡侧上拉及两路独立的串口缓冲。[CANedge2](https://www.csselectronics.com/products/can-bus-data-logger-wifi-canedge2) 的工业卡配套方式对应本板按具体卡型验收，不借用它的可靠性结论。[Hackaday 2023 低功耗获奖传感器](https://hackaday.com/2023/04/13/congratulations-low-power-winners/) 的启停思路用于分开常供前端和按需负载，本板不照搬 RTC 电路。
- [嘉立创 × 乐鑫获奖名单](https://oshwhub.com/article/list-of-winners-esp32-internet-of-things-solicitation-order-list-of-winners)中的 [ESP32-S3 DTU](https://oshwhub.com/eda_kwazdnpkc/esp32-s3dtu) 和 [无线测控记录仪](https://oshwhub.com/qiuzhihhq/measurement-and-control-recorder) 提醒两点：外接口防护不要因换价删掉；共用一根线不等于双主机同时写卡。因此保留每线保护，电脑只经串口服务取封存文件，不直接暴露写入中的存储卡。

## 供电和启停

- [TPS2116](https://www.ti.com/lit/ds/symlink/tps2116.pdf) 以 D1 后的 GH 为 VIN1，模式脚接 VIN1，USB_LIM 为 VIN2。R21/R22 令 PR1 门限约 3.74 V；计入基准、电阻和漏电粗估 3.39–4.10 V，换算到 J1 还须加 D1 实际压降。外供稳压 5 V，建议有保护且单独预留 1 A。不要输入 12/24 V。GH 供电时可使用 ESP32-C3 无线；仍须验证外供余量和整机温升。
- 由 GPIO18 经 R31 读 ST。高表示主路被选，**并非电压合格证**。C3 默认原生 USB 引脚启动时可能有脉冲；先禁用该功能并设为输入，确认稳定 GH 后才可启用无线；未确认或状态低时默认关闭。快速切换下软件反应可能太迟。
- [CH9101U §4–6](https://datasheet.lcsc.com/datasheet/pdf/e9e91f58a5e334243ecafd4e24b821d8.pdf?productCode=C5187518) 的 VDD5 接 VBUS，V3 给自家 VIO、U7 和低电流门控，不并入主 3V3。V3 对外上限 10 mA。ACT# 有效时，R19 约 0.33 mA，R25 约 0.26 mA（含 R26 的约 0.07 mA），R20 约 0.32 mA，R27 约 0.07 mA；加逻辑静态约 1 mA 量级。不能把 10 mA 分别分给每组；串口动态、内部上拉及 VIO 总负载需实测。
- [TI SN74LVC1G126 §5](https://www.ti.com/lit/ds/symlink/sn74lvc1g126.pdf)：输入和 OE 可到 5.5 V；VCC=0、VI/VO=5.5 V 时 Ioff 为 ±10 µA 范围。U7 由桥域供电，输入 U0_TX 仅由主域 R29 上拉，输出 BR_RX 由桥自身上拉；U10 由主域供电，输入 BR_TX 用 R27 弱下拉，输出 U0_RX 仅由主域 R28 上拉。两 OE 和 U6 EN 均由 USB_RUN 控制。桥先有电、尚未授权时两门禁止，主域掉电靠 U10 Ioff；已授权但主域尚未启动时 U7 读到低电平属于可能的 BREAK。GH 单供时 U7 无电、U10 禁止；GH 与挂起 USB 同在时两门禁止。Ioff 不是棕断区保证，必须量 VIO+0.5 V、掉电漏电与时序。U9 同样有断电输入保护，拔下 J1 时 R32 可能令输入持续为低，接收端要先等空闲高。
- USB 配置前只给前端供电。C14+C17+C18=2.1 µF，加桥域 C10+C19+C20 合计 2.4 µF；按 +20% 估算 2.88 µF，不能由此断言插入浪涌合规。U4 在手册条件下 VDD5 工作电流上限 15 mA，VIO 按最多 10 mA 共享负载预算，再留 1 mA 给漏电等，合计前端 26 mA，低于配置前 100 mA；未配置时实测首峰及动态电荷。挂起时手册无外载 VDD5/VIO 分列 0.16 / 0.05 mA 上限，负载和漏电另计，实板按 [USB 2.0 §7.1.7.6](https://www.usb.org/document-library/usb-20-specification) 和 [USB-IF ECN](https://compliance.usb.org/index.asp?UpdateFile=Electrical) 验收。CH9101U 检测挂起 3–9 ms；U6 tOFF 上限 3 ms 为特定输出条件，并不等于输入断流时刻。不能简单相加判定成败，必须以最后一次总线活动触发，10 ms 内进入允许的挂起电流范围，检查 2.5 mA 限值，否则不放行。
- [TPS2553 表 9-2](https://www.ti.com/lit/ds/symlink/tps2553.pdf#page=21) 已计入 R23=66.5 kΩ、1%：351.2 / 396.7 / 448.7 mA。保守为 USB 直供前端和控制支路合计预留 26 mA（含桥，需实测），高端合计 474.7 mA，距 500 mA 剩 25.3 mA；负载设计则按低端 351.2 mA。U6 不是理想瞬态上限，5 V 短路响应典型 2 µs，反向保护也有门限及延迟。不得依赖限流代替主机授权。
- [TLV62569DBV](https://www.ti.com/lit/ds/symlink/tlv62569.pdf) 名义 3.318 V；按 FB 0.588–0.612 V、R11/R12 各 1% 的静态估算为 3.199–3.440 V，不含纹波和动态误差。若带载 VBUS 4.4 V、开关与走线合计先扣 0.15 V，U2 入口 4.25 V、效率按 75%，3.44 V 侧限 300 mA 时，输入约 324 mA；另留 1 mA 给选路等，距 351.2 mA 尚约 26 mA。若卡 120 mA、系统 100 mA，输入约 237.5 mA。以上效率、压降、系统分配均是验收假设，不是厂商承诺。
- USB 模式给主控、CAN、缓冲与其余 3V3 负载共 100 mA，给卡含瞬态 200 mA，禁用无线。超过预算必须换卡或限载，不能改大 R23 对应的放行电流。[ESP32-C3 模组](https://documentation.espressif.com/ESP32-C3-Wroom-02_datasheet_en.pdf) 建议至少 500 mA 供电能力；仅 USB 的低端预算不能保证该能力。冷启动、ROM、烧写、写卡峰值是**放行前必须实测的风险**。GH 工况举例：3V3 侧 0.8 A、效率 85%、J1=4.75 V、D1 降 0.5 V，输入约 0.74 A，D1 耗散约 0.37 W，须核实温升。
- C13 保留 47 µF，与 C4 合计 57 µF。按 U5 典型 1.7 ms 线性上升至 5 V，充电约 168 mA；两电容 +10%、5.25 V 时约 194 mA，若只有 1 ms 则约 329 mA。U2 若同时以典型 0.8 ms 给约 30.4 µF 的主轨充电，取 +10%、3.44 V、4.25 V 输入和 75% 效率，末段另需约 155 mA，两者叠加可能超限。因此 R33/C25 延后 U2 启动。τ=68 ms，5 V 阶跃至典型 0.95 V 门限约 14.3 ms；假设 0.6 µF 有效、R −1%、5.25 V 阶跃与 0.4 V 下界，约 3.2 ms。这不是保证的最短延迟。快速重插/唤醒时残压可能绕过延迟，必须实测。
- GH 与 USB 之间，若仅按 8 µs 典型换路、0.35 A、有效储能 20 µF，压降约 0.14 V，不含 ESR、线阻、限流及主机休眠。没有掉电保护时长承诺。如果 USB 没有授权或已挂起，就没有可用的 USB 备用电源。

- C5 改为 [村田 GRM31CR71E106KA12L](https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/dynamic-model/component-list-d-mlcc-2506.ashx?cvid=20250805040419000000&la=ja-jp#page=37)，10 µF、25 V、X7R、1206。原 C5=22 µF，主轨和卡侧共约 52.5 µF；本版按图纸电容主轨约 30.4 µF，开卡约 40.5 µF，给 TLV62569 §8.2.2.5 的 10–47 µF 设计范围留空间。开关隔离的卡侧并不等价于紧贴输出的电容，卡、模组内部容量未计，须验证直流偏压下有效电容、稳定性、阶跃及跌落。

## 防护与走线

- USB 与 3.3 V TTL 各两根线使用 [UMW PESD5V0U1BA](https://www.umw-ic.com/static/pdf/ea096b4569a7723c33b147887e252158.pdf)。5 V 为反向工作电压，不是钳位电压；5 mA 击穿约 5.5–9.5 V，不能解释成 MCU 脚可耐此电压。USB 满速逻辑高约 3.3 V；每线单独对地的二极管电容 2.9 pF 典型、3.5 pF 最大（0 V，1 MHz），与[原 USB 件](https://assets.nexperia.com/documents/data-sheet/PESD5V0U1BA_BB_BL.pdf)同档。CH9101U 按手册直连，未沿用 FT 的 27 Ω 和 47 pF。连同插座、走线、器件与探头的实际负载和边沿还要实测。
- 原 UART [PESD5V0S2BT](https://assets.nexperia.com/documents/data-sheet/PESD5V0S2BT.pdf) 也是 5 V 工作，典型 35、最大 45 pF，1 A 脉冲钳位上限 10 V。新 UMW 有较小线电容和典型 ESD 曲线，未给相同 1 A 条件的等效保证，**不可声称原浪涌能力不变**。默认只接短线 3.3 V，不作 5 V 电平转换、RS‑232 或长线工业口。
- CAN 单独保留 [Nexperia PESD1CAN](https://assets.nexperia.com/documents/data-sheet/PESD1CAN.pdf)：24 V 工作、11 pF 典型/17 pF 最大，1 A 时钳位约 40 V，不拿 5 V 保护管替代。接收器正常共模 −2 至 +7 V；保护件未把工作范围扩大到 24 V，不能抵御直连电源。两线从 J2 到 U3 都是 9.4197 mm，宽 0.25，最紧平行段中心距 0.50，因 GH、TVS、收发器焊盘扩开，D2 处中心距 1.90；两路镜像。USB 两插向长度差 0.862 / 0.828 mm；几何不等于 90 Ω / 120 Ω 受控阻抗。查看 [走线测量](../reports/Layout-E.txt)。
 
## 卡和带宽

[U8 TPS22918](https://www.ti.com/lit/ds/symlink/tps22918.pdf) 由 GPIO0 驱动，R30 默认关，五个上拉都在 SD_3V3。QOD 直接接输出；1 nF 的 CT 在 3.3 V、小负载测试条件下典型上升 1.68 ms、延迟 0.59 ms。C8+C9 标称 10.1 µF，卡另计。C22 本地 10 µF，计入同一主电源面 C2+C5 约 30 µF，未达到厂商为减小跌落建议的 10:1，必须量开关瞬间的主轨和卡轨。复位时 GPIO6 内部上拉可能微量注入；核实关断后卡脚和 VDD，接管后先置 IO4–7 高阻或安全低、关内部上拉。断电 VDD 低于 0.5 V 保持至少 1 ms，重启上升 0.1–35 ms，稳压后至少等 1 ms，并在首命令前给足至少 74 个时钟。详见 [SD 协会物理规范](https://www.sdcard.org/downloads/pls/)。

首选送测 [FORESEE FC5MC2008G-I 8 GB](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/9060/Industrial%20microSD%20Datasheet.pdf#page=9)，备选 FC5MC1016G-I 16 GB。该系列列 SPI 模式，但手册给出的 120/150 mA 是 3.3 V、读卡器、1 秒平均口径，不是 SPI 瞬时上限。写满、擦除、老化、插卡启动等仍要实测，未验证前不把任何型号当作已合格。

WCH §5.3 列到 3 Mbaud，但不建议持续或全双工 3 Mbaud，超过 2 Mbaud 建议采用高速桥。此板不接硬件流控。先按 2 Mbaud、8N1 验收，理论单向 200 kB/s；UART 115200 全载 11.52 kB/s、经典 CAN 每秒 2,000 帧 × 24 字节记录约 48 kB/s。含元数据限制实时流 75 kB/s，另取封存日志 60 kB/s，共 135 kB/s。先保证本地记录，必要时预览分频、限制下载；不能承诺任意满载下全量镜像加下载。实时查看、封存文件下载、校验和无线服务均依赖后续软件。
