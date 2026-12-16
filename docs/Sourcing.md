# Rev H｜单板采购及替代料复核

2026-12-14。基线 [Rev G · 20f178e](https://github.com/YunMo-yanyu/blackbox-logger-pcb/tree/20f178e1a67e61f0b0770c696b3afc4f7faaf81d)。**BOM 只改了 U9 首选厂牌**。此后调整了 C1、C2 布局，料号和数量不变；打样时请用配套的新文件。见[制板差异报告](../reports/Delta-G-H.txt)及[采购 PDF（两页，料号和商品入口）](../outputs/Blackbox-RevH-Buying-Guide.pdf)。

## 按两单准备

| 去向 | 单板用量 | 说明 |
|---|---:|---|
| 已有 J1、J2、J3 | 3 | 两只 GH、讯普 TF-115-BCP9，跳过采购，不跳过焊接 |
| 优信电子 | 8 种 9 件 | [U2](https://www.taouq.com/id-o5ne4NJtrtK9XpjqvyfDDetntN-mOZQQNu7k8dgVbzHJ/)、[U3](https://www.taouq.com/id-7nzbo8r2F4t53M345xbhnZOhMtV-4RDrrQFyogVd4NXCp/)、[U6](https://www.taouq.com/id-XwvMWvNfGtXavbQpORcVVAuBtg-KaykkBHwmv0OPd4Cp/)、[U8](https://www.taouq.com/id-X25mrXAsGtXaj4xop7uVY6UBtg-VeR99wckXJ5MyQdsg/)、[U9](https://tao.hvcis.com/goods-P9vQdjqC3t6a3My9VnIvDjuPt6-Gn755MIqgpv74evuX.html)、[Q1/Q2](https://tao.hooos.com/goods_77mbKRPU4t53WNYjOqtnnmhMtV-nMYPPWFxxMXJByZtO.html)、[D2](https://www.taouq.com/id-k3K4z4bwiYtaYY7pBn0IG6nSPtJ-k5v00GfgNRwN4j5ck/)、[L1](https://item.taobao.com/item.htm?id=588465544797)。L1 选顺络 SWPA4018S2R2MT，D2 为安世 PESD1CAN,215 |
| 立创自营目录（若接受非淘宝） | 5 种 10 件 | [U1 C2913198](https://www.lcsc.com/product-detail/C2913198.html) ×1、[D1/D7 C134429](https://www.lcsc.com/product-detail/C134429.html) ×2、[J4 C165948](https://www.lcsc.com/product-detail/C165948.html) ×1、[D3–D6 C5199862](https://www.lcsc.com/product-detail/C5199862.html) ×4、[SW1/SW2 C720477](https://www.lcsc.com/product-detail/C720477.html) ×2 |
| 阻容尽量并入第二单 | 17 种 41 件 | 先扣库存；按清单第 2 页完整厂号查同仓和起订量。容量相同、尺寸不同不能混拿 |

**只用淘宝**：佳信源可查 [UMW PESD5V0U1BA](https://www.taouq.com/id-GQMzvpgS8tYkJwr6joSYvDCQtJ-wzQnnOsMBZYVXQ8Fz/) 和[讯普 TS-1088-AR02016](https://www.taouq.com/id-V3D2egs6tw5veomY3c225fvtV-ZWRNNbuABz0wXKXTM/) 两个 10 只装商品索引。还差电源二极管、USB 座及模组未核到同店。可复制询问：

> 另需 Diodes B140HW-7 两只、HRO TYPE-C-31-M-12 一只、乐鑫 ESP32-S3-WROOM-1-N8 一只。能配齐、合并发货吗？麻烦确认原厂、完整型号后缀、实物标签、最少起订数和合并运费。不接受 N8R8 或通用 16P 替代。

模组另有[乐鑫指向的商品](https://item.taobao.com/item.htm?id=656193495951)，选板载天线、无 PSRAM 的 **N8**，不用 1U 或 N8R8；八线存储版本会占用本板的 GPIO35/36。缺货时 [D2 C15771](https://www.lcsc.com/product-detail/C15771.html) 和 [U9 TI C7836](https://www.lcsc.com/product-detail/C7836.html) 可并入自营目录核对。

上表合计 63 件；不含备件、板、卡、线束及紧固件。单板消耗不等于店铺起订数。优先有原厂标签、同一发货仓、明确退换条件的货；若是不同仓库或多个供应商，需按实际结算页判断合并价值。**商品索引不是实时报价、库存、信誉或包邮凭据。** 未联系商家、未加入购物车、未下单，不能保证两家齐套或两个包裹。

## U9：改为优信可查的 UMW，同焊盘保留 TI

- [UMW 数据表 pp.1–2、5–7、11、13](https://www.umw-ic.com/static/pdf/1665cf75375b4edd6148a1288b6c2adf.pdf) 与 [TI 数据表](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf)：SN74LVC1G17DBVR 非反相施密特缓冲器，1 NC、2 A、3 GND、4 Y、5 VCC。电源用板上 3V3，UMW 允许 1.65–5.5 V。UMW 订货标记 C17J，仅凭顶印不能认定原厂。二选一，不用 SC70、DFN。
- SOT-23-5：UMW 脚距 0.95 mm，脚宽 0.30–0.50，横跨 2.65–2.95，本体长 2.82–3.02，高至 1.25。板上单盘 1.325 × 0.60、两排中心距 2.275，焊盘外缘离中心 1.80，最宽包络仍留约 0.325 mm 趾端，故不改铜。
- 输入只按**共地 3.3 V CMOS**。两家手册 VCC=3.0 V 给出 VT+ 1.48–1.92、VT− 0.89–1.20 V，4.5 V 分别为 2.19–2.74、1.51–1.97 V。并无单列 3.318 V 阈值。筛选要求在 J1.4 实测高 ≥2.90、低 ≤0.40 V；R14 1 kΩ、R32 100 kΩ 取 ±1%，暂按 1 µA 估算输入误差，高端约 2.90×99/(99+1.01)−0.001 = 2.870 V，低端约 0.40 V。以相邻电压点 2.74/0.89 V 作筛查，**不是**推算出全温保证值，漏电规格也只在手册测试点成立。普通 TTL 仅保证 2.4 V 高不能直接认定满足。
- 输出只进同轨 S3 GPIO21。按轻载 100 µA 表值 VOH ≥VCC−0.1、VOL ≤0.1 V，与 [S3 手册](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf) 的 0.75/0.25 VDD 比，3.0 V 时理论高低裕度均 ≥0.65 V。UMW 电平表的 VIN 条件与非反相真值表有标注冲突，VOL 行亦有电流符号疑点，不能把计算当实测。首次装机核对静态极性、门限、实际负载与边沿，若无法确认则回退 TI 并复测。
- Ioff 指 VCC=0、输入或输出为 5.5 V 测试下的 ±10 µA 上限，不是任意棕断或发送线路的隔离保证。未接收时 R32 拉低，固件处理 BREAK。见[首板验收](Bringup.md)。

## 不换的料

**D1/D7：保留 Diodes B140HW-7（SOD-123）。** [优信索引](https://tao.hooos.com/tag_ss14%E8%B4%B4%E7%89%87%E4%BA%8C%E6%9E%81%E7%AE%A1.html)的 [MDD SS14](https://www.yourcee.com/productinfo/916428.html) 为 SMA。参数取 [MDD 2025A5](https://datasheet.lcsc.com/datasheet/pdf/9977bb85cd7e349115b7bcb7054cfa0d.pdf?productCode=C2480) 和 [Diodes B140HW](https://www.diodes.com/datasheet/download/B140HW.pdf)。

| 项目 | B140HW | MDD SS14 |
|---|---:|---:|
| 额定电流、电压；1 A / 25 °C 正向最大值 | 1 A、40 V；0.55 V | 1 A、40 V；0.55 V |
| 25 °C 典型曲线读数约值，0.1 A / 0.5 A | 0.36 / 0.44 V | 0.45 / 0.51 V |
| 8.3 ms 单次半正弦浪涌 | 16 A | 25 A |
| 40 V 反漏上限，25 / 100 °C | 40 µA / 5 mA | 300 µA / 10 mA |
| 5 V、25 °C 反漏上限 | 10 µA | 未给同点上限 |

5 V、100 °C 从典型曲线约读 80 µA 对约 0.5–0.6 mA；**两者都没有该热态工作点的最大值保证**。40 V 项可作保守筛选，不预测 5 V 的实际反漏。D7 反漏也不等于电脑端电流，[U6 TPS2553](https://www.ti.com/lit/ds/symlink/tps2553.pdf) 的 95–190 mV 反压检测与 3–7 ms 延时为规定通电条件，并不保证掉电主机绝无回灌。实测 GH 单供、热插拔、电脑关闭时 VBUS 电压和电流。按 0.55 V 估计，100/500 mA 损耗 55/275 mW；500 mA 是敏感度分析，不是绕过 U6 约 351–449 mA 限流的授权。两家热阻测试板面积和铜箔条件不同，不能套用温升。见[电源预算](Engineering.md)。

把 SMA 推荐盘 1.68 × 1.52 mm、中心距 3.93 mm 套到现位置试算，D1 与 GND 过孔铜环侵入 0.146 mm，D7 压入钻孔边 0.115 mm。换它既要重排电源线，又不能证实少一家店，故不采用。

**D3–D6：保留 [UMW PESD5V0U1BA](https://www.umw-ic.com/static/pdf/ea096b4569a7723c33b147887e252158.pdf)，中间是 U。** [安世 S 版](https://assets.nexperia.com/documents/data-sheet/PESD5V0S1BA_BB_BL.pdf) 结电容典型 35、最大 45 pF，5 V 工作，钳位最大 10 V @1 A、14 V @12 A（8/20 µs），不能只看名字和封装。对 TX 口 D3，假设线缆和输入 100 pF，R13 1 kΩ，按 2.2RC 并将两管分别取 3.5/45 pF，约 228/319 ns，约占 921600 bit/s 位宽的 21%/29%；这只是边沿敏感度，不是波特率承诺。RX 的 D6 在 R14 之前，线缆由外部源驱动，不能套同一结果。USB 不能换高容管；[ST USBLC6-2SC6](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) 虽仅 3.5 pF 上限，但改成集中阵列要重布 D+/D−、VBUS 和地回流，复核掉电及钳位，且按键仍在第二店，没有合单依据。

**J4 / SW：保留原厂号。** [优信四脚 16P](https://tao.hooos.com/goods_8ArebbXunt9NN7ZpegtggOsbt8-gQXnn3spgaKKDwotn.html) 只见照片，无尺寸图，无法确认和 [HRO TYPE-C-31-M-12](https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf) 的定位柱距 5.78、屏蔽脚横向 8.65、纵向 4.18 mm 一致。不能只按“7.3 卧插”买。[讯普 TS-1088-AR02016](https://datasheet.lcsc.com/datasheet/pdf/0475ac02febf455ca9ddcfb380b0df0d.pdf) 为 3.9 × 3.0 × 2.0 mm、焊盘中心距 4.45 mm，按高度和完整后缀核实。
