# 封装库和归属

工程内符号为本项目按手册定义；独立符号表和封装表均使用 KiCad 项目相对路径。PCB 中已嵌入封装，原理图中已嵌入符号。厂商资料不在包内。J3、J4 包含按外形图绘制的简化 STEP，仅用于预览，非模具或干涉判定依据；其余模型按 KiCad 10 标准路径引用。

硬件目录内的 Blackbox.pretty 是 [KiCad 官方 footprint 库](https://gitlab.com/kicad/libraries/kicad-footprints) 中 22 个封装的本地快照，加上按讯普图独立绘制的卡座，原作者为 KiCad Libraries Contributors，沿用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 及 [KiCad 电路设计例外](https://www.kicad.org/libraries/license/index.html)。本说明和库内修改按相同库条款保留。原库及文件名见 scripts/design.py 的原库名及 origin 字段，冻结步骤在 scripts/freeze.py。库许可不自动改变整个电路设计的授权方式。

相较于本机 KiCad 标准库的改动：

1. U1 删除悬出板边的丝印线和越界角标，重新在板上画脚 1 标记；保留多层天线禁布区、19 脚 2.9 mm 方形地焊盘和原锡膏分窗。去掉原库 12 个直径 0.20 mm 的开窗金属化热孔，在板上另布 8 个 Ø0.60/0.30 mm 常规地过孔，铜环距地焊盘 0.30 mm，不要求填孔盖镀。[模组手册 §9](https://documentation.espressif.com/ESP32-C3-Wroom-02_datasheet_en.pdf#page=33)明确中央地可不焊；焊接可改善散热，实际热性能需复测。
2. 以 [HRO TYPE-C-31-M-12 / C165948](https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948) 2020.12.08 原图重置 USB-C 焊盘与孔位，不沿用旧版同名库的安装尺寸。以局部 PCB 边 x=48.85 为准，定位孔内退 5.79，SMD 中线内退 6.86，端子焊盘长 1.14、信号宽 0.30、电源/地宽 0.60。壳槽内退 6.29/2.11，宽 0.60，长 1.70/1.40，孔环加宽到 0.25。调整壳体丝印，GND 接铜直连。
3. [讯普 TF-115-BCP9 / C720505](https://datasheet.lcsc.com/datasheet/pdf/4984ee798bc5c722ade09ad3ca73a067.pdf?productCode=C720505) 的接点、4 个接地片、2 个 Ø1 mm 定位孔按原图独立绘制，脚本见 scripts/tf_footprint.py。坐标原点为 1 脚。CD 即 9 脚，悬空不读。壳体和外伸卡位用于空间提示。
4. D3–D6 均为 [UMW PESD5V0U1BA](https://www.umw-ic.com/static/pdf/ea096b4569a7723c33b147887e252158.pdf)，采用自定手焊焊盘 0.80 × 0.60 mm、中心距 2.20 mm；封装外跨 2.30–2.80 mm、管脚宽 0.25–0.40。已去掉极性符号，不得挪给单向器件。D1、测试点调整装配文字。J1 左外加强脚庭院宽度缩到约 0.25，焊盘不变，缩短脚 1 标记。[讯普 TS-1088-AR02016](https://datasheet.lcsc.com/datasheet/pdf/0475ac02febf455ca9ddcfb380b0df0d.pdf?productCode=C720477) 上方丝印为标注留位，焊盘 1.05 × 2.0，中心距 4.45。
5. U5 采用 0.50 mm 脚距 SOT-583-8 / DRL；U7、U10 改为两只 SOT-23-5 / DBV；U4 采用 SSOP-28（5.3 × 10.2、0.65 mm 脚距）。勿按芯片主名自动代入其它后缀。更新库前逐一比较这些差异。

背面 WDR、鲸鱼娘、ヨルシカ标识和日文来自 [已确认的 Rev C 原 PCB](https://github.com/YunMo-yanyu/blackbox-logger-pcb/blob/3f2809d4c1479f4101074a9e2e59e3636405f5aa/hardware/Blackbox.kicad_pcb)，以原生 KiCad 文字和 7,487 个填充区域保存在 scripts/rear.inc。沿用原图不表示取得第三方标识或图案的商业授权。

工程使用 KiCad 10.0.8。scripts/design.py 是器件和连接定义，schematic.py 生成原理图，board.py 调用 routes.py 写入明确走线与保留图案。局部辅助线使用过路径搜索后固定为显式线段。脚本会覆盖源图，若要重建请在副本上进行：先运行 /usr/bin/python3 scripts/schematic.py，再 /usr/bin/python3 scripts/board.py，最后 bash scripts/check_release.sh。已编辑源图时只运行最后一步，勿重新生成。检查脚本不重绘预览。

显式重建封装时，先用 scripts/freeze.py 读取 KiCad 10 标准库，再用 scripts/tf_footprint.py 补自制卡座。请使用已随工程冻结的版本，避免库更新导致差异。scripts/envelopes.py 可用 CadQuery 重建本地预览模型；scripts/render.sh 配合 KiCad 标准 STEP 库和 Inkscape 重绘正背面与铜层图。孔槽、外伸和装配公差仍以器件正式图纸和实物为准。scripts/cost.py 只重算固定样本，不联网更新价格。
