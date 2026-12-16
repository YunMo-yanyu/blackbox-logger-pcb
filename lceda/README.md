# Blackbox Rev H · 嘉立创 EDA 专业版

保留整个 `Blackbox-RevH` 文件夹，用桌面专业版打开 [Blackbox-RevH.eprj3](Blackbox-RevH/Blackbox-RevH.eprj3)。同级的 `pcb`、`sch` 不要拆开。原理图和 PCB 可编辑，符号与封装内嵌；端口丝印是矢量笔画，未移植 KiCad 的 STEP 路径。

本次对应同分支的 [KiCad 源板](../hardware/Blackbox.kicad_pcb)。C1、C2 竖放，C1 电源和地直接走顶层接 U1，附近一对过孔接内层。板上共 135 个过孔，U9 首选 UMW，R13 实装。没有更换收发器。

[静态核对](转换核对.txt)包括文件格式、网表、焊盘、布线、过孔、板框及背面图案，不等同于专业版编辑器 DRC、工厂 CAM 或实板验收。

- 预填铜沿用锁定设置。旧专业版取自 KiCad 未按工程规则刷新的填充缓存；本版对齐 KiCad 重铺及实际输出，板边退让约 0.30 mm。非金属化孔及 L3 反馈取样留空区仍有兼容性退让。
- 改板、解锁或重新铺铜后，请在专业版重跑 DRC，核对铺铜和 Gerber，特别是天线、反馈取样、过孔盖油和孔槽。未编辑时的制板基准为同分支 [KiCad 导出包](../outputs/Blackbox-RevH-JLC-OSP-Gerber.zip)。
