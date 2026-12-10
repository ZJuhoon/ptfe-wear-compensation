# C4-1 单因素试验：KEYOPT(4)=1 节点检测点（2026-11-21 03:15）

> 诊断副本，不是修正模型。口径同基线：PLANE183 轴对称，esize 0.25，PTFE MAT2 E=420/ν=0.40，钢 MAT1 E=206000/ν=0.30，μ=0.08，ASSUMED 刚性后座，线弹性。未改源 STEP、未覆盖基线；磨损/填充对照/补偿力冻结。

## 1. 模型副本与单因素变更
- 工作副本 `E:\r56_work\r56_c4k4\`；归档 `03_ANSYS工程\R56_baseline\audit\c4k4_keyopt4_nodal\`（34 个文件）。
- 基准：基线 D080（压盖 UY=-0.080 mm）独立副本。
- **唯一变更**：六组径向接触类型 8/10/12/14/16/18 的 KEYOPT(4) 由默认 0（Gauss 点检测）改为 1（节点检测）。
- **保持不变**：轴向接触类型 2/4/6 的 KEYOPT；几何、网格、材料、μ、REAL、FKN/FTOLN/ICONT/CNOF/PINB、后座/压盖/轴壳约束；未改几何尺寸或制造干涉。
- 变更前设置（基线）：KEYOPT(4)=0；变更后：KEYOPT(4)=1。生成器 `09_脚本与日志\gen_c4k4.py`；求解 `run_c4k4.py`；复核 `gen_audit_c4k4.py` + `run_audit_c4k4.py`；解析 `parse_c4k4_post.py`。

## 2. 求解状态（真实计时）
- 03:14:41→03:15:00，runner 21.1 s；MAPDL 2025 R2 v252 UP20250519，Sparse，1 核；rc=0；`RUN COMPLETED`；终态收敛。
- ERROR 0；WARNING 48；小枢轴警告 1 条；瞬态接触状态跳变 1 条（单元 2351，real 9，接触 2419 后掉线，与 C2 同一单元/对）。
- 反力平衡：N_glnd FY=-175.78 N，N_rear FY=+175.78 N（基线 ±175.790 N）；轴向链闭合。
- 环体 UX 探针：R3 [-0.001209, 0.010873]，R2 [-0.000457, 0.011385]，R1 [0.004524, 0.006821]，与基线同量级。

## 3. 径向接触结果（终态，post1 只读复核）
- 逐单元证据：`audit\c4k4_keyopt4_nodal\audit_c4k4_post.txt`；汇总 `09_脚本与日志\R56_C4K4_KEYOPT4_nodal_radial_audit.csv`。
- 120 个径向接触单元终态：STAT=0、PRES=0、CAREA=0、CNFX/CNFY 机器零；Σ|CNFX|≈1.58e-29 N/对（占位零量级，far-field 未报告接触量，不可读作求解器算出的零穿透/零间隙）。
- 轴向对终态承载：real1 PRES 和 12.427（STAT 和 36.0），real2 10.984（49.5），real3 10.934（49.5）。

## 4. 判定与边界
- **KEYOPT(4) 检测点方式（Gauss 点 vs 节点）不是基线径向零接触的原因；本因素排除。**
- 边界：本算例仅改检测点，未触及法向、间隙/穿透处理、pinball、接触刚度；PRES/CAREA/CNF 为机制诊断量，不是密封比压。
- 未做：D050/D120 工况未重复；KEYOPT(5) 自动 CNOF、KEYOPT(9) 初始穿透/间隙处理属红线禁止的“强行造接触”手段，本轮不试验；ICONT、PINB 为后续可选单因素。
