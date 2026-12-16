# 封装库和归属

工程内符号为本项目按手册定义；独立符号表和封装表均使用 KiCad 项目相对路径。PCB 中已嵌入封装，原理图中已嵌入符号。厂商资料不在包内。J3、J4、L1 包含按外形图绘制的简化 STEP，仅用于预览，非模具或干涉判定依据；其余模型按 KiCad 10 标准路径引用。

硬件目录内的 Blackbox.pretty 是 [KiCad 官方 footprint 库](https://gitlab.com/kicad/libraries/kicad-footprints) 中 18 个封装的本地快照，加上按讯普及顺络图纸独立绘制的卡座和电感，原作者为 KiCad Libraries Contributors，沿用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 及 [KiCad 电路设计例外](https://www.kicad.org/libraries/license/index.html)。本说明和库内修改按相同库条款保留。原库及文件名见 scripts/design.py 的原库名及 origin 字段，冻结步骤在 scripts/freeze.py。库许可不自动改变整个电路设计的授权方式。

相较于本机 KiCad 标准库的改动：

1. [ESP32-S3-WROOM-1-N8 手册](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)：U1 的天线越界，保留全层禁布区，清理板外丝印。41 脚为 3.9 mm 方形地焊盘，保留九格锡膏窗，删去原库焊盘内十二个 Ø0.20 mm 通孔，板上另放八个 Ø0.60/0.30 mm 地过孔，铜环离地焊盘 0.35 mm，不要求填孔。乐鑫说明 EPAD 焊接有助于散热但非强制，注意锡量，验证热性能。
2. 以 [HRO TYPE-C-31-M-12 / C165948](https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948) 2020.12.08 原图重置 USB-C 焊盘与孔位，不沿用旧版同名库的安装尺寸。以左侧 PCB 边 x=0 为准，定位孔内退 5.79，SMD 中线内退 6.86，端子焊盘长 1.14、信号宽 0.30、电源/地宽 0.60。壳槽内退 6.29/2.11，宽 0.60，长 1.70/1.40，孔环加宽到 0.25。调整壳体丝印，GND 接铜直连。
3. [讯普 TF-115-BCP9 / C720505](https://datasheet.lcsc.com/datasheet/pdf/4984ee798bc5c722ade09ad3ca73a067.pdf?productCode=C720505) 的接点、4 个接地片、2 个 Ø1 mm 定位孔按原图独立绘制，脚本见 scripts/tf_footprint.py。坐标原点为 1 脚。CD 即 9 脚，悬空不读。壳体和外伸卡位用于空间提示。
4. D3–D6 均为 [UMW PESD5V0U1BA](https://www.umw-ic.com/static/pdf/ea096b4569a7723c33b147887e252158.pdf)，采用自定手焊焊盘 0.80 × 0.60 mm、中心距 2.20 mm；封装外跨 2.30–2.80 mm、管脚宽 0.25–0.40。已去掉极性符号，不得挪给单向器件。D1、D7、测试点调整装配文字。J1 左外加强脚庭院宽度缩到约 0.25，焊盘不变，缩短脚 1 标记。[讯普 TS-1088-AR02016](https://datasheet.lcsc.com/datasheet/pdf/0475ac02febf455ca9ddcfb380b0df0d.pdf?productCode=C720477) 上方丝印为标注留位，焊盘 1.05 × 2.0，中心距 4.45。
5. Q1 和 Q2 按 [Nexperia PDTC114ET](https://assets.nexperia.com/documents/data-sheet/PDTC114ET.pdf) 使用 SOT-23 1=IN、2=GND、3=OUT。与同封装 ESD 双管必须对照位号。两只 [B140HW-7](https://www.diodes.com/datasheet/download/B140HW.pdf) 采用 SOD-123。通用 STEP 外观不能确定真实激光字码、极性或供应商品牌。

背面 WDR、鲸鱼娘、ヨルシカ标识和日文来自 [已确认的 Rev C 原 PCB](https://github.com/YunMo-yanyu/blackbox-logger-pcb/blob/3f2809d4c1479f4101074a9e2e59e3636405f5aa/hardware/Blackbox.kicad_pcb)，为适应缩板调整位置，以原生 KiCad 文字和 7,487 个填充区域保存在 scripts/rear.inc。沿用原图不表示取得第三方标识或图案的商业授权。

工程使用 KiCad 10.0.8。scripts/design.py 是器件和连接定义，schematic.py 生成原理图，board.py 调用 routes.py 写入明确走线与保留图案。局部辅助线使用过路径搜索后固定为显式线段。脚本会覆盖源图，若要重建请在副本上进行：先运行 /usr/bin/python3 scripts/schematic.py，再 /usr/bin/python3 scripts/board.py，最后 bash scripts/check_release.sh。已编辑源图时只运行最后一步，勿重新生成。检查脚本不重绘预览。

显式重建封装时，先用 scripts/freeze.py 读取 KiCad 10 标准库，再用 scripts/tf_footprint.py 和 scripts/sunlord_footprint.py 重建卡座和电感。请使用已随工程冻结的版本，避免库更新导致差异。scripts/envelopes.py 可用 CadQuery 重建本地预览模型；scripts/render.sh 配合 KiCad 标准 STEP 库和 Inkscape 重绘正背面与铜层图；scripts/change_map.py 的接口图需要 Noto Sans CJK SC 字体。孔槽、外伸和装配公差仍以器件正式图纸和实物为准。

可选验证：`scripts/mechanical.py` 使用 CadQuery 和 sexpdata，设置 KICAD10_3DMODEL_DIR 指向 KiCad 官方 STEP 根目录后运行。所有实装模型的姿态直接取自 PCB。以 XY 外包矩形排除相距 1.20 mm 及以上的对，其余交给 OCC 计算实体间距。此法不替代量规、焊点、壳体和装插检查。

本次在空目录中只复制冻结库、库表、模型及脚本，重新生成并执行检查，见 reports/Rebuild.txt。原理图、符号库、实装 BOM 逐字节相同；KiCad 新建 PCB 对象有随机 UUID，导出顺序和时间可能变化。若需独立比较，安装 Gerbonara 和 Shapely 2 后运行 `python3 scripts/compare_rebuild.py /path/to/rebuilt-copy`。按极性合并图元，弧线多边形近似，在 1 nm 网格上比较，单层覆盖异或差异阈值 0.00001 mm²；非二进制相等或制造保证。只用已审查导出的原始 Gerber 包。

参考沿革：沿用旧版从 [OpenLog Artemis](https://github.com/sparkfun/OpenLog_Artemis) 借鉴的卡电源分域思路，保留接口旁保护。ESP32-S3 原生 USB 的引脚、阻值、检测和启动均按本版厂商资料重新确定，而不是照搬其他开发板。主工程和制板包不包含第三方固件。


## Rev H 与 G 版对照

基线是 [Rev G 源码 20f178e](https://github.com/YunMo-yanyu/blackbox-logger-pcb/tree/20f178e1a67e61f0b0770c696b3afc4f7faaf81d)。在本工程根目录运行 `/usr/bin/python3 scripts/verify_delta.py /path/to/RevG`，传入含 hardware、scripts 和 outputs 的旧版完整目录。结果见 [Delta-G-H](../reports/Delta-G-H.txt)。除了 U9 订货信息，C1、C2 的位置、方向和局部走线有变化。用与独立复建相同的 Python 环境运行 `python3 scripts/compare_fab.py /path/to/RevG` 可重算[制板几何差异](../reports/Fab-Delta-G-H.txt)。正反面、铜层与采购定位图均取自工程；3D 通用外观不代表器件实物标记。L1 简化 STEP 仍为 4.00 × 4.00 × 1.80 mm 包络，按[顺络图纸](Interfaces.md)绘制。

若仅需重绘采购清单，运行 `python3 scripts/buying_guide.py`，需要 Inkscape、Noto Sans CJK SC 字体、FontTools、ReportLab 和 pypdf。位号数量来自逐件装配表。店铺链接为人工复核的采购线索，不随库存自动更新。
