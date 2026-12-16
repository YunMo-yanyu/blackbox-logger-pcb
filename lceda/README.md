Blackbox Rev H · 嘉立创 EDA 专业版

把 ZIP 完整解压。在嘉立创 EDA 专业版桌面端打开
Blackbox-RevH/Blackbox-RevH.eprj3。保留同级的 pcb 与 sch 目录，
不要把 .eprj3 文件单独移走，也不要把 ZIP 当作 Gerber 导入。

原理图和 PCB 均是可编辑的专业版文件，器件符号、封装随项目内嵌。
源版为已交付的 Rev H，不是 GitHub main 的 Rev G：U9 使用 UMW
SN74LVC1G17DBVR，R13 在 BOM 内；保留新电感封装、UART/CAN 发送
相关连线及背面图案。端口丝印以矢量笔画保留，不是可重新打字的
文本框；未移植 KiCad 的 3D 模型链接。

格式校验：原理图、PCB、原理图目录三份文档均为 0 错误、0 警告。
静态比对：222 个逻辑引脚（197 个连网、25 个未连接），44 个有连接
的网络，63 个装配位号；网表、走线、过孔、钻孔与板框逐项比对通过。
未完成专业版编辑器重开及 DRC，以上不等同于编辑器或工厂 CAM 验收。

初始预填铜已锁定，以减少误重铺。内层 +3V3 的反馈取样过孔禁铺区
边缘有小幅局部退让（约 0.017 mm²）；两家编辑器的铺铜规则和 Gerber
导出有差异。如果不改板、要按现有 Rev H 打样，仍用原 KiCad 的
Blackbox-RevH-JLC-OSP-Gerber.zip。若在专业版里改板或重铺铜，
请重新跑 DRC，并核对重新导出的 Gerber 与钻孔。
