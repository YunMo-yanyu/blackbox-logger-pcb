# 封装库和归属

工程内符号为本项目按手册定义；独立符号表和封装表均使用 KiCad 项目相对路径。PCB 中已嵌入封装，原理图中已嵌入符号。没有捆绑厂商数据表或 STEP 模型。可选 3D 模型按 KiCad 10 标准路径引用。

硬件目录内的 Blackbox.pretty 是 [KiCad 官方 footprint 库](https://gitlab.com/kicad/libraries/kicad-footprints) 中 19 个封装的本地快照，原作者为 KiCad Libraries Contributors，沿用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 及 [KiCad 电路设计例外](https://www.kicad.org/libraries/license/index.html)。本说明和库内修改按相同库条款保留。原库及文件名在 scripts/design.py 的 origin 字段，冻结步骤在 scripts/freeze.py。库许可不自动改变整个电路设计的授权方式。

相较于本机 KiCad 标准库的改动：

1. U1 删除悬出板边的丝印线和越界角标，重新在板上画脚 1 标记；保留封装本身的多层天线禁布区和热孔。
2. J4 的 A1/B12 与 A12/B1 接地焊盘保持宽长，向外露焊趾方向即背离定位孔平移 0.040 mm，并改为接地铜直连。原库定位孔到铜约 0.194 mm，不满足此项目 0.20 mm 孔边间距。没有移动信号脚、定位孔、外壳或插接面。试制前仍需以 GCT 原图与到料核实这一改动。
3. D1 与测试点仅调整 F.Fab 位号文字，避免相邻遮挡。其余封装电气几何沿用原库。若更新库，不要用系统同名文件直接覆盖这些差异。
