# Blackbox Rev B · UART / 经典 CAN 记录板

一块 **49.9 × 37.5 mm** 的四层板。左下插 microSD，下边接串口和 CAN，右边接 USB-C。上边的无线模组天线伸出板外 6 mm，含天线的外廓为 **49.9 × 43.5 mm**，不含卡片、线束和插拔空间。

**状态：可编辑的工程样版，未打样、未上电。** KiCad 10.0.8 检查到 0 个 ERC 问题、0 个 DRC 问题、0 个未连接项、0 个原理图与 PCB 差异。没有固件或上位机。UART 与 CAN 使用不同硬件资源，可为并行记录提供接口；日志写入、下载、实时查看和不丢帧能力都还没做实物验证。

## 先看哪里

| 目的 | 文件 |
|---|---|
| 修改电路和布局 | [KiCad 工程](hardware/Blackbox.kicad_pro)；将整个 hardware 目录一起保留 |
| 手机上看电路 | [矢量原理图](outputs/Blackbox-Schematic.pdf) · [装配位号图](outputs/Assembly-Top.svg) · [焊盘与正面丝印](outputs/Solder-Top.svg) |
| 备料 | [47 个板上器件的 BOM](outputs/BOM.csv)；**另备 1 个 2.54 mm 两针跳线帽**，见下文 |
| 设计依据与限制 | [布板与选型](docs/Engineering.md) · [首板装配和验收](docs/Bringup.md) |
| 复查 | [ERC](reports/ERC.txt) · [DRC 与网表一致性](reports/DRC.txt) · [独立读回检查](reports/Hardware-audit.txt) · [钻孔](reports/Drill.txt) |
| 核对试制输出 | [裸板 Gerber 与钻孔](outputs/prototype-fab/)；不是经过板厂 CAM 审核的量产资料 |

## 接线和供电

元件面向上，两个白色 GH 插口朝自己。从左到右：

| 插座 | 位置顺序 | 说明 |
|---|---|---|
| J1 · GH1.25 / 4P | **5V · GND · TX · RX** | TX、RX 以记录板为准，3.3 V TTL，不能接 RS-232 或 5 V 逻辑 |
| J2 · GH1.25 / 2P | **L · H** | 经典 CAN，只听不发，不提供 ACK，没有 120 Ω 终端，不带地线 |

**J5 选电源：断开两路电源后，只配一个跳线帽。** 顶视从左到右是 GH、IN、USB。日常用 **GH–IN（1–2）** 从 J1 取电；只有 USB 线时改为 **IN–USB（2–3）**，用于烧录或轻载验证。跳线帽不在贴装 BOM 里，可选 [Samtec SNT-100-BK-G](https://www.samtec.com/products/snt) 或同规格。没装帽时两种输入都不会正常给板供电。

两档都能走 USB 数据。正电源靠机械选择分开，**各端地仍相连**。不允许同时短接三针，不要带电移动帽。不要让一端串口驱动另一块已掉电的板。J2 必须与被监听总线共享参考地，通常通过 J1 的 GND；USB 档也一样。不能保证共地时不要接 J2。

- **达妙 MC02**：按 P13 原理图 1→1、2→2、3→3、4→4，对应 5 V、GND、主板 RX、主板 TX。P13 针号不是线束目视顺序，务必先核线序与实板版本。MC02 的可控 5 V 输出与其他接口共享 2 A，不是串口独占。
- **USB-C 烧录**：选好 J5，用数据线接电脑；按住 BOOT，点按 RESET，松开 BOOT。烧录后松开 BOOT 再点 RESET。原生 USB Serial/JTAG，不是 U 盘。若未枚举，保留 TP1–TP4 的 UART0 恢复途径。
- **无线及有线读数**：硬件接口是 2.4 GHz Wi-Fi、BLE 和 USB 全速串行通道，不是蓝牙经典 SPP。USB 端可以在后续固件中承载与无线相同的日志和实时数据协议；复位或进入下载模式会打断会话。

## 开发与复核

原理图和 PCB 是交付主文件，可直接用 KiCad 修改。工程附带本地器件符号、封装和库表；3D 引用使用 KiCad 标准模型目录，本机没装对应模型不影响电路编辑。仓库不包含厂商 SDK、烧录程序或远程凭据。

用装有 KiCad 10.0.8、kicad-cli 和 pcbnew Python 绑定的 Linux 环境运行：

```bash
bash scripts/check_release.sh
```

脚本先验证当前 CAD 文件，不会重画板；通过后会覆盖 reports 和 outputs 中的同名导出物。静态检查还会对照 Rev B 的引脚、器件值、网络、参考层和文件清单，修改设计后应同步审核这些约束。要单独核查：

```bash
cd hardware
kicad-cli sch erc --severity-all --exit-code-violations -o ../reports/ERC.txt Blackbox.kicad_sch
kicad-cli pcb drc --refill-zones --all-track-errors --schematic-parity --severity-all --exit-code-violations -o ../reports/DRC.txt Blackbox.kicad_pcb
```

scripts/design.py、schematic.py、board.py、routes.py 是本版的可选生成源。**重生成会覆盖手工修改过的 CAD，先另存或提交修改**。在副本中先执行 `/usr/bin/python3 scripts/schematic.py`，再执行 `/usr/bin/python3 scripts/board.py`，最后跑上面的检查。生成器依赖该版 KiCad 的 Linux 模板及 API，KiCad 可能新分配图元 UUID，不承诺逐字节复现。原生编辑不需要 Python。freeze.py 仅用于从系统标准库重新建立封装快照，不必日常运行。封装来源与改动见 [库说明](docs/Libraries.md)。
