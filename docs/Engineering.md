# Rev H 设计说明

### U1 左侧的去耦回路

C1（100 nF）靠 U1，C2（10 µF）靠外。两只电容竖放后，地端对着 U1.1，电源端对着 U1.2。C1.2 到 U1.1 的顶层地线长 2.166 mm，C1.1 到 U1.2 的 3V3 线长 2.050 mm，均为 0.60 mm 宽。长度沿走线中心、从焊盘中心算，见[布局记录](../reports/Layout-H.txt)。

这两条线中间各有一只盖油过孔，孔中心相隔 1.270 mm，分别接 L2 地和 L3 电源。地线不必通过两只过孔和内层绕回主控。C2 接地孔仍与 R20 共用，随 C2 挪位；R20 信号侧未动。顶层其余焊盘的热焊盘规则不变，便于手焊。

以上是几何检查，不是纹波或噪声实测。首板还需在 C1 两端测上电及负载突变时的电压。

## 1. 信号和取舍

| 功能 | 实际引脚、器件 | 边界 |
|---|---|---|
| 原生 USB | U1.13 GPIO19 D−、U1.14 GPIO20 D+；R15、R16 各 22 Ω。D4、D5 靠近 J4；CC1、CC2 各 5.1 kΩ 下拉 | USB 2.0 FS 设备，不是主机，无 PD。没有 USB 转串口桥，不能沿用旧版桥驱动或装配流程 |
| ROM / 应用 | RST 控制 EN，B 拉低 GPIO0；GPIO46、45 保留弱下拉默认，IO3 不接外部驱动 | 复位时 IO0 和 IO46 都低进入联合下载。出厂 eFuse 默认通过 USB Serial/JTAG 恢复。应用改由 USB-OTG 设备栈接管同一 PHY，不能同时占用 |
| 串口 | J1.4 → R14 → U9 UMW SN74LVC1G17 → GPIO21；GPIO35 → R13 1 kΩ → J1.3，D6/D3 对地 | 不接正负电压 RS-232，不把 5 V 电源当逻辑高。U9 仅接收侧有掉电保护，TX 不隔离，R32 将空闲未接端下拉，应用需等到空闲高，避免把断线当成连续 BREAK |
| 经典 CAN | J2.1=L，J2.2=H。D2 PESD1CAN，U3 SN65HVD230 的 D 接 GPIO48、Rs 接 GPIO36、R 到 GPIO47 | 固件设 LISTEN_ONLY，不加端接。不得替换成待机关闭接收器的型号。位速率、负载和支线实际验证 |
| microSD | SPI：IO9 MISO、IO10 SCK 经 R5 22 Ω、IO11 MOSI、IO12 CS；IO7 使能卡电，CD 未用 | 经 GPIO matrix 映射，不是默认 FSPI 引脚顺序。卡未上电先把总线设低或高阻。R6–R10 全回卡侧电源 |
| 电源控制 | IO4 监视原始 VBUS，IO38 USB_GRANT 允许两路合流 | 没有独立 GH 有效指示，VBUS 存在时默认限制无线；不能从 USB_GRANT 推测实际供电来源 |
| 测试点 | TP1 GND，TP2 3V3，TP3/4 UART0 TX/RX，TP5 GH，TP6 合流 VIN，TP7 VBUS | 只作测量，不给测试点注电。UART0 不复用被记录串口 |

[乐鑫模组手册 §§3、4、6、8、9](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [启动选择](https://docs.espressif.com/projects/esptool/en/latest/esp32s3/advanced-topics/boot-mode-selection.html) · [硬件设计检查](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html) · [SN65HVD230 §10.4](https://www.ti.com/lit/ds/symlink/sn65hvd230.pdf) · [U9 的 3.3 V CMOS 接口条件与备选](Sourcing.md)

复位行为、收发边界和电感选型见 [接口说明](Interfaces.md)。

## 2. 两路 5 V 输入

J1.1 → D1 → VIN；J4 VBUS → U6 TPS2553DBVR → D7 → VIN。两只 B140HW-7 的色带均朝 VIN。U2 TLV62569DBVR 从 VIN 降压至 0.6 × (1+453/100) = 3.318 V 标称。USB 不是电源输出口。

| 情形 | 使能路径 | 实际预期 |
|---|---|---|
| 只有 GH 5 V | R21 给 Q1 输入偏置，Q1 把 U6.EN 拉低 | D1 供电，D7 阻挡向 USB 的主电流。关断端仍有漏电 |
| 仅 USB，未运行应用 | GH 无偏置，Q1 关，R22 把 U6.EN 拉高 | D7 给主系统冷启动；SD、无线须保持低负载。**不会等待 SET_CONFIGURATION 才给主控供电** |
| GH 和 USB 在，尚未授权 | IO38 低或高阻，Q2 关闭，Q1 导通 | USB 主电源路径关；U6 输入、R22、分压支路有静态电流 |
| GH 和 USB 在，应用获准使用 500 mA 档且主机唤醒 | IO38 高，Q2 拉低 Q1 输入，U6 放行 | 两个二极管按有效电压自动选流；同电压可能共同供电，不是强制优先 |
| 休眠、撤销配置、复位或 USB 拔出 | IO38 必须尽快归低，先关大负载 | 有 GH 时回到单 GH 路；无 GH 时 U6 不会被 IO38 强关，需应用主动满足低功耗 |

Q1/Q2 为 [PDTC114ET](https://assets.nexperia.com/documents/data-sheet/PDTC114ET.pdf)，内置 10 kΩ / 10 kΩ。按 5.25 V 计算，Q1 最大需吸收约 0.53 mA 的 R22 电流，Q2 吸收 R21 电流约 1.12 mA 上界。两路在位但 Q1 未被 Q2 释放时，VBUS 上有 R22 约 0.53 mA 和检测分压约 0.23 mA，另有 U6、ESD、漏电和接口动态电流。静态预算不是时序和挂起证明。

R19/R20 为 10 kΩ / 13.3 kΩ，检测点为 0.5708 × VBUS，4.4 V 时约 2.51 V，5.25 V 时约 3.00 V。参照 [TinyUSB 自供电检测](https://docs.espressif.com/projects/esp-usb/en/latest/esp32s3/usb_device.html)，自供电需监视 VBUS：上升至 4.75 V 和下降至 4.35 V 是两个验证边界，并非普通 GPIO 自带的两个精确门限。若数字状态在斜坡中不可靠，使用校准 ADC1 检测与迟滞并配合设备栈；若仍不满足，则需比较器或专用门控电路。验证主控没上电时检测分压与 D± 的钳位回流；禁止只凭分压值推断合规。

**限制**：GH 无比较器，慢跌至中间电压可能令 Q1 暂时继续禁止未授权 USB；GH 在尚未配置的 USB 旁路下突然拔出时，Q1 会释放，原有负载可能转由 USB 承担。插着 USB 即应守住相应功耗档，而非依赖 GH 正在供电。不能承诺不复位、零漏电或写文件不中断。肖特基不是防浪涌保险丝，J1 仅接受保护且稳压的 5 V。

## 3. 预算与需要测量的量

1. **冷插和启动**。C14 1 μF、C12 0.1 μF、C4 4.7 μF 合计名义 5.8 μF，含经 R33 充电的 C25 并按 +10% 算约 7.48 μF。开关后的动态耗电不能按这个数字认定等效输入负荷合规。R33 × C25 = 68 ms 是时间常数；理想 VIN 4.5 V 阶跃至 0.95 V 约 16.1 ms。EN 在 0.4–1.2 V 之间，估计 6.3–21.1 ms，不含偏压、泄漏、慢升和重插残压。主控还用 R1/C3 10 kΩ / 1 μF 延后释放复位。
2. **预配置是最难验证的工况**。卡关闭时主电容 C5+C2+C22+C1+C7+C24 约 21.3 μF；按 DBV 典型 0.8 ms 软启动，C×V/t 约 88 mA 输出。假设 VBUS=4.4 V、二极管 0.55 V、限流开关及板线共预留 0.10 V、效率 75%，VIN≈3.75 V，斜坡末端折算约 104 mA；+10% 电容约 115 mA，不含其余负载。这是保守瞬时估算，不是 USB 端实测；既不能据此直接判定违规，也不能证明可在任意默认口启动。须用 USB 电流/电荷测试方法验证冷插、预配置、复位、ROM、快速重插和被拒绝状态。主控固件不能纠正 ROM 或上电前的超限。
3. **已获配置、主机唤醒**。U6 R23=66.5 kΩ ±1%，[TPS2553 限流表](https://www.ti.com/lit/ds/symlink/tps2553.pdf) 为 351.2 / 396.7 / 448.7 mA，DBV 高温 RDS(on) 可达 135 mΩ。此为保护阈值，不是 USB 授权。暂定整板 3V3 连卡连续目标 ≤260 mA，则按前述条件输入约 307 mA，距离最低限流点约 44 mA，尚须计入控制、峰值和线损。卡热插或写入若触发限流、掉压或复位就不能放行。主机未授予所需预算时不启卡。乐鑫推荐外部电源至少可提供 0.5 A，并非模组恒定消耗 0.5 A；USB 限流支路不具备全负荷保证，故仅按低负载且关闭无线的有线工况验收。
4. **卡**。U8 [TPS22918](https://www.ti.com/lit/ds/symlink/tps22918.pdf) 的 CT=1 nF，3.3 V、小负载电容条件下典型上升时间 1.68 ms。C8+C9 为 10.1 μF，按全摆幅估算单电容充电约 20 mA，另加卡内电容和启动电流。输入母线名义 21.3 μF，本地 C22 1 μF，并非推荐优化比 10:1；必须复核压降和掉电反向电流。Buck 主输出加卡侧外部电容约 31.4 μF，按 [TLV62569 §8](https://www.ti.com/lit/ds/symlink/tlv62569.pdf) 10–47 μF 工作区同时核算卡内电容和实际 MLCC 偏压。首测可用支持 SPI 的 [FORESEE FC5MC2008G-I §2.4](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/9060/Industrial%20microSD%20Datasheet.pdf#page=9)，8 GB、读写上限 120 mA 为指定读卡器的 1 秒均值，不是 SPI 瞬时上限。按其它负载 110 mA、U3 空载工作 17 mA、R25 约 0.4 mA 分项预留，卡连续预算约 132.6 mA；若卡占 120 mA，只剩 12.6 mA。该示例不是实测；有线模式务必测峰值和压降。主动 CAN、UART 发送的线路负载未计入，不能承诺高占空比发送和写卡并发。
5. **GH + 无线**。乐鑫表 6-4 给出 Wi-Fi 802.11b 20.5 dBm 峰值 355 mA。以 3V3 总负载 575 mA 做压力估算（模组 355、卡暂按 200、其它 20 mA 含空载 CAN，不含显性驱动额外电流），4.75 V 输入减 0.55 V，效率 75%，GH 约 606 mA；无线、写卡是否并发和温升必须实测。应选稳定、限流保护、线路足够的 5 V 电源，按至少 1 A 的供电能力准备，不可直接假设任一主板串口能输出该电流。
6. **压降和热**。[B140HW-7](https://www.diodes.com/datasheet/download/B140HW.pdf) 在 25 °C、1 A 的 VF 最大 0.55 V，5 V 反偏漏电最大 10 μA（指定测试条件）。不能外推到最冷或最热。按同一保守压降，306/606 mA 对应 0.17/0.33 W。手册 250 °C/W 为 1 平方英寸 2 oz 焊盘条件，线性估计稳态温升 42/83 °C 仅提示量级；本板铜面积和热分布不同，不能当作上限。确认热稳态和温升裕度，不通过就限制无线占空比或改电源设计。

USB 2.0 常规总线供电参考：配置前 100 mA 档；仅当设备描述符及主机实际配置允许时才以 500 mA 为上界；空闲后按规范时间窗转入挂起，核实 10 ms 及 2.5 mA 要求。应用与 ROM 的描述符分别读取。USB-C 插头、二极管、限流开关都不等于已获配置。参见 [USB 2.0](https://www.usb.org/document-library/usb-20-specification)、[USB-IF 电气更新](https://compliance.usb.org/index.asp?UpdateFile=Electrical) 及 [Serial/JTAG 睡眠限制](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/usb-serial-jtag-console.html)。

