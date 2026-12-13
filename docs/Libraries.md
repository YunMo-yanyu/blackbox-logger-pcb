# 封装库和归属

工程内符号为本项目按手册定义；独立符号表和封装表均使用 KiCad 项目相对路径。PCB 中已嵌入封装，原理图中已嵌入符号。没有捆绑厂商数据表或 STEP 模型。可选 3D 模型按 KiCad 10 标准路径引用。

硬件目录内的 Blackbox.pretty 是 [KiCad 官方 footprint 库](https://gitlab.com/kicad/libraries/kicad-footprints) 中 22 个封装的本地快照，原作者为 KiCad Libraries Contributors，沿用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 及 [KiCad 电路设计例外](https://www.kicad.org/libraries/license/index.html)。本说明和库内修改按相同库条款保留。原库及文件名在 scripts/design.py 的 origin 字段，冻结步骤在 scripts/freeze.py。库许可不自动改变整个电路设计的授权方式。

相较于本机 KiCad 标准库的改动：

1. U1 删除悬出板边的丝印线和越界角标，重新在板上画脚 1 标记；保留多层天线禁布区、19 脚 2.9 mm 方形地焊盘和原锡膏分窗。去掉原库 12 个直径 0.20 mm 的开窗金属化热孔，在板上另布 8 个 Ø0.60/0.30 mm 常规地过孔，铜环距地焊盘 0.30 mm，不要求填孔盖镀。[模组手册 §9](https://documentation.espressif.com/ESP32-C3-Wroom-02_datasheet_en.pdf#page=33)明确中央地可不焊；焊接可改善散热，实际热性能需复测。
2. J4 的 A1/B12 与 A12/B1 接地焊盘保持宽长，向外露焊趾方向即背离定位孔平移 0.040 mm，并改为接地铜直连。原库定位孔到铜约 0.194 mm，不满足此项目 0.20 mm 孔边间距。没有移动信号脚、定位孔、外壳或插接面。试制前仍需以 GCT 原图与到料核实这一改动。
3. D1 与测试点仅调整 F.Fab 位号文字，避免相邻遮挡。J1 仅将一处脚 1 丝印标记缩短 0.25 mm，给 5V 文字留空间。没有改变 GH 焊盘。
4. D4/D5 共用本地 SOD-323，按 [Nexperia 图 9](https://assets.nexperia.com/documents/data-sheet/PESD5V0U1BA_BB_BL.pdf) 将焊盘改为 0.60 × 0.60 mm，中心距 2.20 mm，内侧间距 1.60 mm；去除双向器件不需要的极性标记，调整装配文字，保留 STEP 变换。**不要用这份无极性标记的封装给单向二极管换库。**
5. U5 的 SOT-583-8 取自标准库，焊盘 0.67 × 0.30 mm、排距 1.48 mm、脚距 0.50 mm，对应 [TI 的 DRL0008 封装图](https://www.ti.com/lit/ds/symlink/tps2116.pdf#page=23)。按完整料号采购，不要换成无引脚封装。

若更新库，不要用系统同名文件直接覆盖这些差异。
