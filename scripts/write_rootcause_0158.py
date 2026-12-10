# -*- coding: utf-8 -*-
import io, os

MEMO = r"E:\R56_PTFE_WEAR_ANALYSIS\08_报告\R56_radial_contact_rootcause_20261121_0158.md"
PROG = r"E:\R56_PTFE_WEAR_ANALYSIS\08_报告\Progress_20261121_0158.md"

memo = """# R56 径向接触零压力根因分析（2026-11-21 01:58 轮次）

> 口径声明：本文所有反力/压力均来自纯 PTFE、线弹性、μ=0.08、ASSUMED 刚性后座的轴对称诊断副本（PLANE183，esize 0.25 mm），**不是最终真实装配压紧力**。未修改原始 STEP、未覆盖已归档结果、未启动 323.9 万单元正式模型。

## 1. 现象
基线 D050 / D080 / D120 三个名义压盖工况均收敛；轴向三对 V 面接触闭合并承载压盖反力（D050 -22.173/+22.173 N，D080 -175.790/+175.790 N，D120 -432.950/+432.950 N）。
六组径向接触（R3/R2/R1 内唇—主轴；R3/R2/R1 外圆—壳体）在求解后单元级探针中：
- STAT(NMISC19)=0，ISEG(NMISC23)=0（未投影到任何目标段），PENE=0，GAP=0，PRES=0，CNFX(NMISC21)=0；
- 120 个径向接触单元全部为零（证据：`03_ANSYS工程\\R56_baseline\\audit\\unit_diag\\diag_d080.out`）。

## 2. 本轮已证实并排除的因素（附证据路径）
| 编号 | 检查项 | 结论 | 证据 |
|---|---|---|---|
| E1 | REAL 配对：接触/目标同 REAL 且 >0，无内唇错配壳体、无外圆错配主轴 | 配对正确，已撤销上一轮"实常数配对错误已排除"的旧表述并逐元素重核 | `09_脚本与日志\\R56_radial_pair_attribute_audit.csv`；`audit\\attr_initial_state\\attr_audit.out` |
| E2 | 几何节点坐标：内唇/主轴 r=11.000 mm，外圆/壳体 r=16.000 mm；目标线 55（轴）、61（壳） | 两侧节点空间位置重合，初始间隙/穿透为机器零量级（1e-15～1e-16 mm） | `09_脚本与日志\\R56_radial_normal_audit.csv`；`audit\\attr_initial_state\\rb_post.out`（.RCN） |
| E3 | 节点顺序（528 个径向单元 I→J 走向）与 X 向外、Y 向上约定比对 | 全部一致 | `09_脚本与日志\\R56_radial_normal_audit.csv`；截图 `07_图表云图\\plot_in000.png`、`plot_out000.png` |
| E4 | 接触边节点是否附着到 PTFE 实体单元 | 附着正常：代表节点 22(11.0,-3.45) 由 MAT2 实体单元 381、462 拥有，非孤儿节点 | `audit\\prep7_owner\\own_prep.out` |
| E5 | 接触面（CONTA172）单边法向/节点序反转 | 反转确实生效（prep 转储确认 I/J 交换，如 1911: 22,40,41 → 40,22,41），但六组径向仍 PRES=0/STAT=0，环 UX 极值与基线完全一致 | `audit\\rev_contact_side\\rev_d080.out`、`REV_D080_*.txt`；`audit\\prep7_order\\rev_prep.out` |
| E6 | 目标面（TARGE169）单边节点序反转 | 反转后六组径向仍全零 | `audit\\rev_target_both\\revt_d080.out`、`REVT_D080_*.txt` |
| E7 | ESURF 建对模式与轴对称接触机制本身是否可用 | 双块对照：平面应力与轴对称两套独立标定 deck 均检出接触（"TOO MUCH PENETRATION AT CONTACT POINTS"，早期子步收敛），证明建对命令流程、轴对称接触求解机制可用 | `audit\\calib_planestress\\cal_A.out`；`audit\\calib_axisym\\cal_axi.out` |
| E8 | 摩擦/材料归属 | 接触单元 MAT=1，μ=0.08（mp,mu,1）；不影响接触检出的有无 | 属性审计 CSV |

## 3. 关键反直觉观察
1. CNCHECK 初始状态把 9 对中的 7 对判为 CLOSED（real4/6/7/8/9 闭，real5 开，real1 开），即初始几何上径向对是贴合的；但求解后 ISEG=0，目标段投影在加载过程中未建立。
2. 外唇边在自由膨胀下向 +X 外移：D080 外圆 UX 最大 +0.01087（R3）、+0.01139（R2）、+0.00682（R1）mm；按 g_outer 公式处于名义穿透方向，壳体目标 UX=0，但接触未提供任何反力，唇边未被径向约束（证据：`09_脚本与日志\\R56_radial_gap_probe.csv`）。
3. 双侧同时反转（接触+目标）的独立副本中，出现一次瞬态接触事件：单元 2106（real6，R1 内唇）曾与目标单元 2107 接触，随后掉线；继之单元畸变、子步 7 不收敛。说明双侧朝向可能需要联合匹配，但该副本不稳定，**不得作为修正依据**（证据：`audit\\rev_target_both\\revb_d080.out` 2189、2246 行）。

## 4. 尚未排除的候选根因（按优先级，下一轮逐项单因素验证）
- **C1 可变形目标段在多体环簇中的投影关联**（首要）：轴/壳目标边取自可变形实体边界，待对照验证重建为带 pilot 节点的刚性 TARGE169 目标段后投影是否恢复；先单道 V 环，再三环。
- **C2 接触/目标角色互换诊断**：诊断性地把环边改为目标、钢件边改为接触，判断是否为接触面/目标面侧关联问题（仅诊断，不改正式模型）。
- **C3 ESURF 实体面实际外法向（本轮新增具体线索）**：节点序一致不等于底层实体面法向已核验。环多边形 BASE 顶点按描边顺序为**顺时针**（有符号面积 -25.01 mm²），而对照组双块矩形为逆时针（+0.8 mm²）；对照组接触可检出、基线环簇不检出，面朝向差是待核验的具体方向。需 `/PSYMB,ESYS,1` 结合法向箭头逐边确认；必要时在选定节点上显式创建 CONTA172，或在独立副本中以逆时针顶点序重建环面后重新生成接触对。
- **C4 接触检测与初始状态控制关键字**：KEYOPT(4) 检测点（Gauss→Nodal）、KEYOPT(5) CNOF 自动调整、KEYOPT(9) 初始穿透/间隙处理；ICONT、PINB 按 0.25 mm 网格尺寸复核。
- **C5 设计物理口径（需图纸/企业确认，不得造接触）**：外圆在真实设计上是否本就留导向间隙；内唇在纯轴向预紧、无内压工况下是否本就不贴轴（Poisson 外扩为主）。若设计上存在间隙，不得为追求六组全闭合而人为加干涉。

## 5. 本轮遵守的红线
- 未改源 STEP；旧 R50/R55/R56 归档未覆盖；未删既有约束/接触/网格/几何。
- 未通过加 0.01～0.02 mm 人工干涉制造接触；未改 PTFE 弹性模量、摩擦系数或压盖行程掩盖拓扑问题；未执行 CNCHECK,AUTO 并采信结果。
- 两个孤儿 AnsysWBU 进程未动；未启动旧三维正式模型；求解器当前空闲。

## 6. 下一步（下一轮巡检）
1. C1：单道环 + 刚性 pilot 目标段重建径向对，小步加载验证内唇—主轴接触带与比压。
2. 若 C1 恢复接触：再按 D050→D080→D120 逐步加载，记录子步 STAT/PRES/GAP/PENE/收敛；输出最大压力、面积加权平均压力、接触带宽与分布（禁止用接触单元压力算术和冒充接触力）。
3. 若 C1 仍不检出：依次做 C2、C3、C4 单因素对照；每一步另存独立副本并留修改前后 KEYOPT/实常数差异。
4. 径向接触基准通过门禁后，才允许复制模型建立碳/石墨填充 PTFE 工况对比；Archard 磨损与补偿力计算继续冻结。
"""

prog = """# R56 巡检进度报告 2026-11-21 01:58（cron 18032180427266 本轮）

## 运行状态
- 求解器：**空闲**。无存活 MAPDL 求解进程；仅有许可证守护 ansyslmd(PID 44040) 与两个不动的孤儿 AnsysWBU(PID 15224/36800)。
- 本轮实际运行的程序与耗时（ASCII 工作目录，MAPDL 2025 R2，-np 1）：
  | 程序/副本 | 工况 | 求解状态 | 收敛状态 | 结果目录 |
  |---|---|---|---|---|
  | attr_audit（PREP7-only） | D080 拓扑 | rc=0 | 不适用（未求解） | `03_ANSYS工程\\R56_baseline\\audit\\attr_initial_state` |
  | rb_post（CNCHECK,POST 单子步） | 初始几何局部求解 | rc=0 | 初始接触诊断，非完整工况 | 同上 |
  | probe_D050/D080/D120（POST1 读既有 rst） | 三工况 | 未新求解 | 复用既有收敛 rst | `audit\\gap_probe` |
  | rev_D080（接触面反转） | D080 | rc=0, 20.8 s | 收敛；径向仍全零 | `audit\\rev_contact_side` |
  | revT_D080（目标面反转） | D080 | rc=0, 20.3 s | 收敛；径向仍全零 | `audit\\rev_target_both` |
  | revB_D080（双侧反转） | D080 | rc=1, 8.1 s | 子步 7 畸变不收敛；1 次瞬态接触后掉线 | 同上 |
  | diag_d080 单元级探针 | D080 | 读 rst | 120 个径向单元全零 | `audit\\unit_diag` |
  | cal_A～D 双块平面应力标定 | 对照 | A 部分收敛后过穿透；B/C/D 后处理报 CONT 数据缺失 | 检出接触机制可用 | `audit\\calib_planestress` |
  | cal_axi 双块轴对称标定 | 对照 | rc=1（后期子步过穿透）；早期子步收敛、检出接触 | 轴对称机制可用 | `audit\\calib_axisym` |

## 有效结果（口径：纯 PTFE 线弹性诊断，非最终压紧力）
- 基线诊断反力：D050 22.173 N；D080 175.790 N；D120 432.950 N（前后等量反向，FX 合计 0）。
- 径向接触：**无有效唇口—主轴/外圆—壳体密封比压**；六组 PRES=0、ISEG=0。
- 径向位移/间隙：见 `09_脚本与日志\\R56_radial_gap_probe.csv`（外唇边自由外移，名义穿透方向但无反力约束）。

## 本轮新增归档清单
- `03_ANSYS工程\\R56_baseline\\audit\\`：attr_initial_state、gap_probe、rev_contact_side、rev_target_both、unit_diag、calib_planestress、calib_axisym、prep7_owner、prep7_order。
- `07_图表云图\\`：plot_in000.png（内唇—主轴节点序）、plot_out000.png（外圆—壳体节点序）及对应 inp/out。
- `09_脚本与日志\\`：本轮 17 个生成/运行/探针脚本（gen_rev2.py、gen_calib.py、gen_calib_axi.py、gen_rev_prep.py、gen_own_prep.py 等）。
- 根因分析：`08_报告\\R56_radial_contact_rootcause_20261121_0158.md`。

## 未产出 / 冻结项
- 未磨损径向接触基准**未通过验收**；碳/石墨填充 PTFE 对照、0/5000/10000/15000 次 Archard 磨损、补偿位移与补偿压紧力均未启动。
- 真实磨损系数、循环定义、P1 材料冲突仍未闭环，未擅自填值。

## 下一步
按根因备忘录第 6 节：先做 C1 单道环刚性 pilot 目标段重建对照；不恢复接触则依次 C2/C3/C4 单因素验证。
"""

os.makedirs(os.path.dirname(MEMO), exist_ok=True)
io.open(MEMO, "w", encoding="utf-8", newline="\n").write(memo)
io.open(PROG, "w", encoding="utf-8", newline="\n").write(prog)
print("written:", MEMO)
print("written:", PROG)
