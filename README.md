# Blackbox Rev C · UART / 经典 CAN 记录板

一块 **49.9 × 37.5 mm** 的四层板。左下插 microSD，下边接串口和 CAN，右边接 USB-C。上边的无线模组天线伸出板外 6 mm，含天线的外廓为 **49.9 × 43.5 mm**，不含卡片、线束和插拔空间。

**状态：可编辑的工程样版，未打样、未上电。** KiCad 10.0.8 检查到 0 个 ERC 问题、0 个 DRC 问题、0 个未连接项、0 个原理图与 PCB 差异。没有固件或上位机。UART 与 CAN 使用不同硬件资源，可为并行记录提供接口；日志写入、下载、实时查看和不丢帧能力都还没做实物验证。

## 先看哪里

| 目的 | 文件 |
|---|---|
| 修改电路和布局 | [KiCad 工程](hardware/Blackbox.kicad_pro)；将整个 hardware 目录一起保留 |
| 手机上看电路 | [矢量原理图](outputs/Blackbox-Schematic.pdf) · [装配位号图](outputs/Assembly-Top.svg) · [焊盘与正面丝印](outputs/Solder-Top.svg) |
| 备料 | [57 个板上器件的 BOM](outputs/BOM.csv)，不需跳线帽 |
| 设计依据与限制 | [布板与选型](docs/Engineering.md) · [首板装配和验收](docs/Bringup.md) |
| 复查 | [ERC](reports/ERC.txt) · [DRC 与网表一致性](reports/DRC.txt) · [独立读回检查](reports/Hardware-audit.txt) · [钻孔](reports/Drill.txt) |
| 核对试制输出 | [嘉立创裸板下单参数](docs/JLC-Prototype.md) · [仅 Gerber 与钻孔 ZIP](outputs/Blackbox-RevC-JLC-OSP-Gerber.zip)；不是经过板厂 CAM 审核的量产资料 |

## 接线和供电

元件面向上，两个白色 GH 插口朝自己。从左到右：

| 插座 | 位置顺序 | 说明 |
|---|---|---|
| J1 · GH1.25 / 4P | **5V · GND · TX · RX** | TX、RX 以记录板为准，3.3 V TTL，不能接 RS-232 或 5 V 逻辑 |
| J2 · GH1.25 / 2P | **L · H** | 经典 CAN，只听不发，不提供 ACK，没有 120 Ω 终端，不带地线 |

**两路稳压 5 V 可同时接入，自动优先用 GH。** J1 从 D1 防反接后送入 U5；USB-C 经 U6 单独限流后接 U5 备用输入。GH 电压足够时优先从 GH 取电，GH 拔掉后可切至已接通的 USB。USB 数据由插口 VBUS 单独控制，不必换跳线或先写固件。

- **只用 USB**：用供电能力已确认、有保护的数据口，先做烧录和轻载验证。U6 支路限流门限估算约 351–449 mA，标称 397 mA；这不是 USB 主机授权电流，也不是整口峰值保证。枚举前不能默认有 500 mA。
- **写卡并开无线**：优先接 J1。切换有间断，电容不保证写卡不断电；计划拔线前请停止写卡。两路正电源有反向电流阻断，但仍有漏电和瞬态，**地线共用**。只接稳压 4.75–5.25 V，不接 12 V 或 24 V。
- **地线和信号**：不要让一端串口驱动另一块已掉电的板。J2 必须与总线共参考地，通常通过 J1 的 GND，即使使用 USB 供电也不能省去。不能保证共地时不要接 J2。

- **达妙 MC02**：按 P13 原理图 1→1、2→2、3→3、4→4，对应 5 V、GND、主板 RX、主板 TX。P13 针号不是线束目视顺序，务必先核线序与实板版本。MC02 的可控 5 V 输出与其他接口共享 2 A，不是串口独占。
- **USB-C 烧录**：用数据线接电脑；按住 BOOT，点按 RESET，松开 BOOT。烧录后松开 BOOT 再点 RESET。原生 USB Serial/JTAG，不是 U 盘。若未枚举，保留 TP1–TP4 的 UART0 恢复途径。
- **无线及有线读数**：硬件接口是 2.4 GHz Wi-Fi、BLE 和 USB 全速串行通道，不是蓝牙经典 SPP。USB 端可以在后续固件中承载与无线相同的日志和实时数据协议；复位或进入下载模式会打断会话。

## 与 Rev B 的差别

保持外形、插口、按键和安装孔的位置。用自动切换取代手动选择；重排 USB 保护和回流，重布降压区及反馈取样；将无线模组中央地焊盘内的热孔移至焊盘外，不要求盘中孔树脂填充。器件由 47 件增至 57 件。USB 两个插向中较大的布线长度差从 1.461 降至 0.973 mm；**不代表两个方向都变好**。详见[几何对照与设计依据](docs/Engineering.md)、[旧版读回](reports/Layout-B.txt)、[本版读回](reports/Layout-C.txt)。

## 开发与复核

原理图和 PCB 是交付主文件，可直接用 KiCad 修改。工程附带本地器件符号、封装和库表；3D 引用使用 KiCad 标准模型目录，本机没装对应模型不影响电路编辑。仓库不包含厂商 SDK、烧录程序或远程凭据。

用装有 KiCad 10.0.8、kicad-cli 和 pcbnew Python 绑定的 Linux 环境运行：

```bash
bash scripts/check_release.sh
```

脚本先验证当前 CAD 文件，不会重画板；通过后会覆盖 reports 和 outputs 中的同名导出物。静态检查还会对照 Rev C 的引脚、器件值、网络、参考层和文件清单，修改设计后应同步审核这些约束。要单独核查：

```bash
cd hardware
kicad-cli sch erc --severity-all --exit-code-violations -o ../reports/ERC.txt Blackbox.kicad_sch
kicad-cli pcb drc --refill-zones --all-track-errors --schematic-parity --severity-all --exit-code-violations -o ../reports/DRC.txt Blackbox.kicad_pcb
```

scripts/design.py、schematic.py、board.py、routes.py 是本版的可选生成源。**重生成会覆盖手工修改过的 CAD，先另存或提交修改**。在副本中先执行 `/usr/bin/python3 scripts/schematic.py`，再执行 `/usr/bin/python3 scripts/board.py`，最后跑上面的检查。生成器依赖该版 KiCad 的 Linux 模板及 API，KiCad 可能新分配图元 UUID，不承诺逐字节复现。原生编辑不需要 Python。freeze.py 仅用于从系统标准库重新建立封装快照，不必日常运行。封装来源与改动见 [库说明](docs/Libraries.md)。
