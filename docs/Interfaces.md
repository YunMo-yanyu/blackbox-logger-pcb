# Rev G｜接口、启动与物料

## 串口

电路方向以本板为准，J1.3 是输出，不是输入。GPIO35（U1.28）经 R13 到 TX，D3 对地保护。R13 现在实装 1 kΩ。GPIO14（U1.22）不再连接，避开手册列出的典型 60 µs 上电低脉冲。不要将应用日志口和串口 0 的 ROM 调试输出混用。

接收仍由 J1.4 经 R14、U9 到 GPIO21，D6 对地保护。U9 的 Ioff 属于接收通道；R32 让开路输入为低，软件需先确认出现空闲高，不要把断线当作持续 BREAK。U9 **不**隔离发送端；GPIO35 复位高阻时，TX 没有板载上拉，不保证持续空闲高。无发送要求时不路由 UART 输出，保持高阻。如需双向串口，双方先上电、确认共地和 RX 空闲再使能；电缆电容和 1 kΩ 会影响高速边沿，需在接收端实测。

对端掉电时，R13 只能限流。若对端被钳到地，3.3 V / 1 kΩ 约 3.3 mA，**不是允许灌入的电流**。反向也要检查对端上拉通过 TX 对本板掉电轨的影响；不能保证独立供电的对端都允许热插拔。单向记录最好将 J1.3 留空。严禁接 RS-232 电平或把两个推挽输出相连。

## 经典 CAN

| 信号 | 接法 | 作用 |
|---|---|---|
| CAN_TX | GPIO48（U1.25）→ U3.1，R24=10 kΩ 上拉到 3V3 | D 高为隐性；GPIO 高阻时有确定偏置 |
| CAN_RX | U3.4 → GPIO47（U1.24） | 接收路径不变 |
| CAN_STB | GPIO36（U1.29）直接接 U3.8，R25=10 kΩ 上拉到 3V3 | 高为低功耗待机，正常运行拉低 |

- **上电、复位、ROM**：在 3V3 已有效、相关 GPIO 保持输入高阻的前提下，两颗电阻令 D 和 Rs 为高。SN65HVD230 预期待机，接收器仍工作。这里利用的是芯片已有的待机脚，未增加发送门控。芯片复位表和未列为毛刺脚不代表任何启动、看门狗、热插或棕断条件下都无脉冲。
- **默认采集**：让 D 先稳定在隐性，TWAI 先初始化为 `TWAI_MODE_LISTEN_ONLY`，再将 Rs 拉低至正常工作。固件不发送业务帧并不足够：正常模式仍可能发 ACK 和错误帧。No Ack 只是改变发送成功判据，不能代替 Listen Only。只有经明确选择的独立测试流程才可改为正常收发。初始化失败、复位恢复和重新连接后不应自行续发。硬件本身不能阻止错误程序驱动总线。
- **挂起**：固件须停用发送、处理存储、将 Rs 置高并停用高负载。应用恢复时重新建立默认只听。TI 给出的典型/最大空载工作电流为 10/17 mA，待机为 370/600 µA；这不是整机挂起电流证明。Rs 正常拉低时按芯片 450 µA 加 3.6 V / 9.9 kΩ 算，GPIO36 需吸收约 0.814 mA；验收时确认低于 1 V，待机高于 0.75×VCC，D 电平符合 0.8/2 V 门限。接入实际终端时，显性驱动及 R24 还会耗电；不可把空载电流当总上限。

[乐鑫 S3 芯片手册 §§2、3](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf#page=18) · [复位状态表](https://www.espressif.com/sites/default/files/documentation/esp32-s3_technical_reference_manual_en.pdf#page=493) · [模组管脚](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf#page=11) · [U9 TI](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf) · [U3 TI §§8、10、13](https://www.ti.com/lit/ds/symlink/sn65hvd230.pdf) · [ESP-IDF TWAI 模式](https://docs.espressif.com/projects/esp-idf/en/v5.4/esp32s3/api-reference/peripherals/twai.html)

## L1：顺络 SWPA4018S2R2MT

[厂图 p.2](https://www.sunlordinc.com/uploads/files/20221122/SWPA%20series%20of%20SMD%20Power%20Inductor.pdf#page=2) 的 SWPA4018S 为 Fig.2，标称 4.0 × 4.0 mm（各 ±0.2），高 ≤1.8 mm。两个矩形焊盘各 1.10 × 3.70 mm，内间距 1.90 mm，中心距 3.00 mm，外跨 4.10 mm。铜、阻焊与锡膏开口均按推荐图，不额外加长手焊趾端。焊端主要在底部；建议点锡膏预热或热风，复核两侧润湿和偏移。STEP 按标称长宽与最大高度自建，非原厂模型。

中心改为 (20.550,24.100) mm，较 F 右移 0.025 mm。1 脚中心仍在 (22.050,24.100)，SW 保留原 0.60 mm 宽直线，2 脚中心改为 (19.050,24.100)，仅接向 C5 的两段粗线调整。无极性，焊端仍应左右对齐，不能旋转 90°。禁止直接沿用原电感或泛称「4018」的其它焊盘。

[顺络规格 p.7](https://www.sunlordinc.com/uploads/files/20221122/SWPA%20series%20of%20SMD%20Power%20Inductor.pdf#page=7) 列 2.2 µH ±20%，DCR 最大 59 mΩ、典型 45 mΩ，最低自谐振频率 52 MHz。原表按 Max./Typ. 标出 Isat 2.70/3.20 A（电感约下降 30%）、Irms 1.65/2.60 A（20 °C 环境温升 40 °C）；不把较小数值解释为保证最小值，也不把典型值当工作上限。

[TLV62569 表 4 与 §8.2.2.4](https://www.ti.com/lit/ds/symlink/tlv62569.pdf#page=10) 支持本电感值。以 5.25 V 输入上界（不扣二极管以放大纹波）、3.318 V 输出、容差下端 1.76 µH、典型 1.5 MHz PWM 和假设 0.70 A 输出压力点估算：

- ΔI ≈ Vout × (1 − Vout/Vin) / (L × f) = 0.463 A 峰峰，峰值约 0.931 A；按 TI 额外 30% 留量为 1.21 A。
- RMS ≈ √(0.70² + ΔI²/12) = 0.713 A；以 59 mΩ 估铜损约 30 mW，不含磁芯与热态损耗。

这是电感的静态选型核算，不代表 USB 可带该负载，也不承诺整板能连续输出 2 A。应实测启动、轻载跳脉冲、满载温升与负载跃变。测算不含频率极值、直流偏置、电感短路峰值或温度降额。

## 采购

[优信该商品](https://item.taobao.com/item.htm?id=588465544797) 需点选完整的 SWPA4018S2R2MT；多规格页面挂价不是本规格的实付价。可在同店优先核对 PDTC114ET,215、TLV62569DBVR、SN65HVD230DR、TPS2553DBVR、TPS22918DBVR。页面索引不是库存或批次确认。

U1 只按 **ESP32-S3-WROOM-1-N8**（板载天线、Quad Flash、无 PSRAM）采购。不能用 N8R8 等占用 GPIO35/36 的八线存储版本。U9 要 **TI SN74LVC1G17DBVR**；同名 UMW 并非同料。无同厂同后缀可分单，不按相同封装或相似名字直接替代。以逐件装配表为准。

J3 的讯普 TF-115-BCP9 已有同料，采购可跳过；BOM 仍实装一只，焊盘与 Rev F 一致。优信缺货的同料可优先查立创自营，仍需核对完整型号及后缀。
