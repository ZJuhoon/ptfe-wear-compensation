# R56 夜间自主运行报告（2026-11-21 07:15 定稿版）

> 课题：碳/石墨填充改性 PTFE V 型密封圈磨损行为及轴向压紧力补偿仿真分析。本轮夜间轮次聚焦**未磨损基准模型六组径向接触零压力的根因诊断**；Archard 磨损、填充 PTFE 对照、磨损累计、补偿力计算全部冻结。
> 口径：纯 PTFE 线弹性诊断副本（PLANE183，esize 0.25 mm，PTFE E=420 MPa ν=0.40，钢 E=206000 ν=0.30，μ=0.08，ASSUMED 刚性后座）；所有反力/压力为机制诊断量，**不是密封比压、不是最终装配压紧力**。未改源 STEP、未覆盖基线与历史归档、未启动 323.9 万单元正式模型。

## 1. 实际执行任务及先后顺序
1. 启动前环境检查（睡眠/磁盘/许可证/进程/目录）。
2. audit3b 全量附着与法向审计结果复核归档（120 个径向 CONTA172 + 408 个 TARGE169）。
3. **C1a**：单道 R3 环外圆—刚性 pilot 壳体阳性对照（D050、D080）。
4. **C1b**：单道 R3 环内唇—刚性 pilot 主轴单独验证（D080、D120）。
5. **H1**：三环上下文刚性 pilot 目标段隔离变体（D080、D120）——未通过，见第 6 节。
6. **H1b**：保留基线被动轴/壳实体与 UX=0 的刚性 pilot 目标变体（D080）——未通过，见第 6 节。
7. **C2**：六组径向对接触/目标角色互换独立对照（D080）。
8. **C4-1**：KEYOPT(4) 检测点单因素试验（径向 Gauss→节点检测，D080）。
9. **C4-2**：PINB 检测带因子 1.0→2.0 单因素试验（径向 real4–9，D080）。
10. **C3 面朝向离线审计**（接触面/目标侧实体内部侧别与外法向）。
11. **C5**：基线被动体 UY 漂移取证 + 被动体 UX+UY 全约束对照变体（D080，未收敛）。
12. 离线诊断：基线接触结果统计复核；D050/D080/D120 逐节点径向间隙表；目标段覆盖/接触边型审计；证据归档；根因候选清单更新。

## 2. 算例运行台账（真实起止与时长）
| 算例 | Jobname | 起止时间 | 时长 | 求解器 | 收敛 | ERROR / WARNING |
|---|---|---|---|---|---|---|
| C1a D050（-0.050） | c1a_d050 | 02:19:18→02:19:22 | 4.9 s | MAPDL 2025 R2 v252 UP20250519，Sparse，1 核 | 8 子步收敛 | 0 / 1 |
| C1a D080（-0.080） | c1a_d080 | 02:19:22→02:19:28 | 6.0 s | 同上 | 8 子步收敛（末子步 CUM ITER=17） | 0 / 1 |
| C1b D080（-0.080） | c1b_d080 | 02:22:42→02:22:48 | 6.0 s | 同上 | 8 子步收敛 | 0 / 1 |
| C1b D120（-0.120） | c1b_d120 | 02:22:48→02:22:54 | 6.5 s | 同上 | 9 子步收敛 | 0 / 1 |
| H1 D080（-0.080） | c1r_d080 | 02:35:37→02:35:52 | 16.8 s | 同上 | 名义 8 子步收敛，但判据极松（DISP 准则 1.647e5，MAX DOF INC≈1e-9）；子步2 刚体位移报错后回退 | 3 / 515 |
| H1 D120（-0.120） | c1r_d120 | 02:35:56→02:36:08 | 14.9 s | 同上 | 子步5 一次未完成后完成；刚体位移报错 | 3 / 508 |
| H1b D080（-0.080） | h1b_d080 | 02:50:05→02:50:21 | 17.0 s | 同上 | 未收敛有效解；节点 19009 UY=1.461e6 刚体位移超限后回退；D120 未重复求解 | 3 / 519 |
| C2 角色互换 D080（-0.080） | c2_d080 | 03:08:32→03:08:52 | 18.7 s | 同上 | 终态 FORCE 收敛；早期子步节点 5676 UY=1.51e6 刚体位移回退后恢复；DISP 判据偏松 2.161e5 | 3 / 40 |
| C4-1 KEYOPT(4)=1 节点检测 D080 | c4k4_d080 | 03:14:41→03:15:00 | 21.1 s | 同上 | 终态收敛；0 ERROR；1 条瞬态接触跳变（e2351/real9）；1 条小枢轴警告 | 0 / 48 |
| C4-2 PINB 因子 2.0 D080 | c4pinb_d080 | 03:26:47→03:27:06 | 20.1 s | 同上 | 第 11 平衡迭代收敛；0 ERROR；48 条小枢轴/pivot 警告 | 0 / 47 |
| C5 被动体全约束 D080 | c5fix_d080 | 03:32:16→03:32:34 | 18.1 s | 同上 | **未收敛**；刚体位移超限中止；节点 3 UY=1.02e6、节点 254 UY=1.38e6 | 6 / 35 |

环境快照（07:15 复核）：许可证守护 ansyslmd PID 44040；两个孤儿 AnsysWBU PID 15224/36800 全程未动；无存活 MAPDL/python 求解进程；内存空闲 15.3/31.4 GB；C 盘 76.0 GB 空闲，E 盘 537.2 GB 空闲；睡眠/休眠索引 0，混合睡眠关闭。
收尾巡检（03:40 / 05:11 / 07:15 三轮 cron）：无新算例启动、无 rst/out 刷新，最新工作目录产物停留 03:32:34（r56_c5fix）；基线与各对照结论与本报告一致，未作改动。

## 3. C1a / C1b 径向接触是否恢复
### C1a 外圆—刚性壳体
- **D050：未恢复**。19 单元 STAT=3、1 单元 STAT=1；PRES max 2.98e-12 MPa（机器零），CNF 全零；环 UX 机器零量级；轴向反力机器零。本单道环布置下 -0.050 行程尚未压合轴向 V 面。
- **D080：接触被检出（阳性对照成立）**。13/20 单元 STAT=2 连续带 e726–e738；PRES 0.0494–0.6102 MPa（max 0.6102，e738 靠后座端）；CAREA≈25.11 mm²/单元；CNFX 合计 103.38 N（max 15.337 N/单元），CNFY 合计约 -6.98 N；反力 N_glnd FY=-397.26 N、N_rear FY=+388.96 N，轴向残余 8.30 N（≈2.1%）；环 UX -0.00605~+0.000889 mm。
- 判定：同一算法/同一 ESURF 建对流程/同一默认设置下，刚性 pilot 目标可检出外圆连续接触带、正压力、非零面积与接触反力。**接触面一侧与接触算法本身排除**；基线零接触更可能集中在可变形钢壳体/主轴目标面的段定义、节点映射、变形或位置。

### C1b 内唇—刚性主轴
- **D080：未恢复**。20 单元全部 STAT=1 开放；PRES/CAREA/CNF 全零；反力 glnd -359.20 / rear +359.20 N 完全平衡；环 UX -3.31e-05~+8.79e-03 mm。
- **D120：仅局部接触，不计整条内唇恢复**。e720、e721 两单元 STAT=2（后端尖点）：e720 PRES=0.2544 MPa、CAREA=17.276、CNFX=-4.396、CNFY=-0.353；e721 PRES=0.03459 MPa、CAREA=8.634、CNFX=-0.597、CNFY=-0.0483；CNFX 合计 -4.993 N、CNFY -0.401 N；其余 18 单元开放；反力 glnd -1189.8 / rear +1189.3 N，残余 0.5 N（≈0.04%）。
- 判定：刚性 pilot 主轴在大行程下可检出局部内唇接触；D080 内唇不闭合是该载荷水平下的力学状态，不是接触对失效。

### C2 径向角色互换（独立对照，未恢复）
- 独立副本 `audit\c2_roleswap\`；仅 real4–9 交换 CONTA172/TARGE169 归属（接触侧移到钢件 line55/61，目标段移到 PTFE 唇边），轴向对、几何、网格、材料、μ、BC 与默认接触设置全部不变。
- 终态反力 ±175.81 N（基线 ±175.790 N），轴向链闭合；环体 UX 与基线探针同量级。
- 六组径向对终态 STAT 全 0、PRES=0、CAREA=0、CNFX/CNFY 机器零（Σ|CNFX|≈5.36e-29 N/对）；CNCHECK 初始 radial 4–9 CLOSED；瞬态 e2351(real9) 曾接触 2419 后掉线。
- 判定：**角色归属不是根因**。接触算法、ESURF 建对流程、接触面一侧、接触/目标角色归属均已排除；嫌疑集中到可变形钢件目标面段定义/映射/变形（C1）、实体面级法向/角点（C3）、接触设置单因素（C4）、设计物理口径（C5）。
- 边界：CONTA 置钢件侧非 MAPDL 推荐布置，仅诊断对照；壳体被动体节点 5676（r=16.000,y=-4.700）终态 UY=8.64e5，为既有 UX-only 半约束浮动，与环链隔离，不作环体奇异证据。

### C4-1 KEYOPT(4)=1 节点检测点（单因素，未恢复）
- 独立副本 `audit\c4k4_keyopt4_nodal\`；仅径向类型 8/10/12/14/16/18 的 KEYOPT(4) 由默认 0（Gauss 点）改为 1（节点检测）；轴向对、几何、网格、材料、μ、REAL、其余 KEYOPT/实常数与全部 BC 不变。
- 终态反力 ±175.78 N（基线 ±175.790 N），轴向链闭合；环 UX 与基线同量级。
- 120 个径向接触单元终态 STAT=0、PRES=0、CAREA=0、CNF 机器零（Σ|CNFX|≈1.58e-29 N/对）。
- 判定：**检测点方式不是根因，KEYOPT(4) 排除。** 边界：未触及法向、间隙/穿透处理、pinball、接触刚度；KEYOPT(5) 自动 CNOF、KEYOPT(9) 初始穿透/间隙处理属红线禁止的强行造接触手段，本轮不试验。

### C4-2 PINB 检测带因子 2.0（单因素，未恢复）
- 独立副本 `audit\c4pinb_pinball2\`；仅径向 real4–9 实常数 PINB（实常数 5）由默认因子 1.0 改为 2.0；轴向对、几何、网格、材料、μ、BC、其余实常数与全部 KEYOPT 不变。
- 终态反力 ±175.79 N（基线 ±175.790 N），轴向链闭合；环 UX 与基线同量级（R3 外 +0.010874 mm）。
- 120 个径向接触单元终态 STAT=0、PRES=0、CAREA=0、CNF 机器零（Σ|CNFX|≈1.578e-29 N/对）。
- 判定：**pinball 检测带因子不是根因，PINB 排除。** 边界：仅放大检测带几何范围，未改接触刚度/法向/间隙穿透处理；ICONT 未试；KEYOPT(5)/KEYOPT(9) 不试验。

### C5 被动体漂移取证与全约束对照（变体未收敛，不作接触证据）
- 基线 rst 取证：主轴 area5 466 节点 343 个 UY=-574.721 mm，壳体 area6 466 节点 343 个 UY=+5168.411 mm；环带目标边各 99 节点中 57 个漂移、42 个近零；基线 out 含 rigid-body motion 警告。
- 对照变体：独立副本 `audit\c5fix_passive_fullfix\`，仅 area5/6 由 UX=0 改为 UX+UY=0；求解 18.1 s 后刚体位移超限中止（rc=1，6 ERROR），R2 UY≈4.92e5、R3 UY≈1.33e6；轴向链与径向六对在中止前全零。
- 判定：**被动体 UY 自由模态不是唯一根因**；全约束被动体后环堆 R3/R2 仍刚体超限，奇异模态位于环堆轴向接触链早期未闭合。被动体浮动为叠加因素。变体未收敛，其零结果不用于判定目标侧假设。

### C3 实体面朝向 / 内侧面离线审计（prep7 只读，已排除）
- 复用基线 D080 数据库副本，prep7 转储 120 个径向 CONTA172 与 408 个 TARGE169 所属 PLANE183 的四角节点坐标，离线计算实体形心相对接触边的侧别与边外法向。
- 接触面侧：六对各 20 单元，外法向与期望径向全部匹配（内唇 nx=-1、外圆 nx=+1），实体形心均位于唇边正确一侧（内唇形心 r>11、外圆形心 r<16），20/20 全部 OK。
- 目标侧：六对各 68 段单元，主轴目标边实体形心 r<11、壳体目标边实体形心 r>16，68/对全部 OK。
- 附带 ISEG 复核：基线 D080 六对接触单元 ISEG 均为机器零（7.89e-30 量级，非真实段号），终态未投影到目标段；与既有 post 结果一致。
- 判定：**ESURF 实体面朝向错误、内部侧别错误、实体归属错误排除**。法向仍为坐标几何推算值，求解器实际 NX/NY 未取证。

## 4. 关键结果明细（基线 D080 复核 + 本轮对照）
### 基线三环 D080（audit3b_post，120 个径向接触单元）
- STAT=0 全部 120 个；ISEG≈7.89e-31（未投影到任何目标段）；PRES max≈7.89e-31 MPa；Σ|CNFX|≈1.58e-29 N；PENE/IGAP/GGAP 同为机器零量级（D050/D080/D120 三工况一致，逐单元 txt 见 `audit\audit3b_isolid_normal\basgap_d050/d080/d120.txt`，说明 `baseline_radial_gap_pene_note.md`）。
- 解读限制：far-field 单元一般不向 rst 报告接触量，PENE/IGAP/GGAP 的机器零是未报告占位零，不能读作求解器算出的零穿透/零间隙；几何间隙以逐节点 g_geom CSV 为准。
- 轴向链闭合承载：反力 ±175.790 N（D050 ±22.173 N，D120 ±432.950 N）。
- D080 逐节点几何径向间隙 g_geom（正=张开，负=过闭合；与 MAPDL CONT:GAP 分列）：
  - 外圆三对全部处于过闭合方向：R3 -0.01087~-0.00371 mm，R2 -0.01139~-0.00600 mm，R1 -0.00682~-0.00537 mm；
  - 内唇：R3 -0.00121~+0.00217 mm，R2 -0.000458~+0.00496 mm，R1 +0.00452~+0.00605 mm。
  - 悖论：外唇边按几何位移处于过闭合方向，求解器却未提供任何径向反力，唇边未被径向约束。
- D050 / D120 逐节点 g_geom 包络（同口径 CSV，正=张开、负=过闭合）：
  - D050：外圆 R3 -0.00182~-0.00053、R2 -0.00183~-0.00076、R1 -0.00083~-0.00066 mm（均过闭合方向）；内唇 R3 -0.000498~+0.000342、R2 -0.000473~+0.000699、R1 +0.000552~+0.000741 mm。
  - D120：外圆 R3 -0.02493~-0.00830、R2 -0.02662~-0.01456、R1 -0.01687~-0.01330 mm（过闭合加深）；内唇 R3 -0.00231~+0.00471、R2 +0.000304~+0.01182、R1 +0.01120~+0.01501 mm。
  - 外唇边在 D050/D080/D120 三个工况均处于名义过闭合方向，但径向反力始终机器零。

### H1 三环变体（未通过，不作对照证据）
- 轴向 real1/2/3 求解后 STAT=0、PRES=0 全未闭合；R3 全体 UY=+2.383326e6、R2 全体 UY=-2.624894e6（反向刚体平动），R1 UY≈0，压盖 UY=-0.080 行程已施加。
- 反力机器零：D080 N_glnd -4.778e-10 / N_rear +1.151e-11 N；D120 +5.917e-10 / +7.200e-12 N。
- 径向 PRES 5.59e-12 MPa、CNF≈1e-11 N 机器零；环 UX 1e-10~1e-9 mm。
- 机理（假设，未证实）：变体移除了基线主轴/壳体被动矩形实体及其 UX=0 约束，轴向 V 面闭合前 R3/R2 在 UY 方向为自由体，接触链未闭合即进入刚体平移奇异模态。

### H1b 被动实体保留变体（未通过，不作对照证据）
- 保留 area5/6 被动矩形与 UX=0，仅径向目标换手工 TARGE169 pilot 分段；D080 单工况。CNCHECK 初始 real1 OPEN，real2/3 与径向 4–9 CLOSED。
- 复核：R3 全体 UY=+1.774066e6、R2 全体 UY=-2.354397e5、R1 UY≈0；轴向 real1/2/3 STAT=3、PRES=3.136e-12 MPa、CNFY=0；径向外圆 PRES=5.59e-12 MPa、CNFX≈-9.66e-11 N，内唇机器零；反力机器零。
- 判定：保留被动实体与 UX=0 未恢复轴向传力路径，R3/R2 仍自由体奇异；变体含手工 pilot 构造差异，生成器缺陷未排除。其零结果不能归因于目标侧定义，也不否定 C1a/C1b 结论。

## 5. 已排除 / 已证实项（本轮证据链）
- 已排除（03:05 补）：目标段轴向覆盖不足——六对目标面 y 向均覆盖对应接触边全包络（COVERED），目标节点 x 精确落在 r=11.000 / 16.000；120 个接触边全部为竖直直边（x 恒定，无斜 V 面混入），轴向带宽与标定双块直边同型；九对接触均被求解器识别为 deformable-deformable pair，pinball 0.210–0.236 mm。证据 `09_脚本与日志\R56_radial_target_segment_span_audit.csv`、`R56_radial_contact_edge_shape_audit.csv`。
- 已排除（03:23 C3 面朝向审计）：接触面/目标侧 ESURF 实体面朝向与内部侧别——120 接触单元外法向/形心侧别全部正确，408 目标段实体内部侧别全部正确；目标段建对层面覆盖与节点归属已核。
- 已排除：REAL 配对错误；内唇错配壳体/外圆错配主轴；节点几何不重合（内 r=11.000、外 r=16.000，初始间隙/穿透 1e-15~1e-16）；接触边孤儿节点；接触面单边法向/节点序反转；目标面单边节点序反转；轴对称接触机制本身（双块标定平面应力/轴对称均检出接触）；ISOLID 实体归属（120 接触=MAT2 PTFE 环，408 目标=MAT1 钢件，零错配）；接触侧节点序与几何右法向（528 单元全部匹配）。
- 仍未取证：求解器实际接触面法向 NX/NY。官方文档 Table 172.2：NX/NY 表面法向分量 O=Y（仅 .out）、R=-（不入 rst），且 Table 172.3 无对应 ETABLE 序列号；现有基线 deck 未请求逐单元接触量打印，故无法从既有 rst 回填。现有 CSV 的 nx/ny 为 I/J 坐标推算的几何右法向，不能冒充求解器实际法向；下一轮如需取证，须在求解批次中开启接触单元结果输出并在 .out 留存。

## 6. 失败任务及原因
| 任务 | 状态 | 原因（已取证） |
|---|---|---|
| H1 三环刚性 pilot 变体 D080/D120 | 未通过/不可用 | 移除被动轴/壳实体后环体自由体奇异；轴向链未闭合；刚体位移 UY 超 1e6 限值；反力/压力机器零。变体径向零结果不能归因于目标侧定义，也不否定 C1a/C1b 结论。 |
| H1b 被动实体保留 pilot 变体 D080 | 未通过/不可用 | 命令级 diff 确认轴向建对与约束同基线；径向目标换手工 pilot 后，保留的轴/壳被动体仅 UX=0、无 UY 约束且不挂接触，为 UY 孤立浮动体（首个小枢轴节点 24815，r=16.100, y=-12.450，在壳体 area6 内）；叠加环体轴向链未闭合，R3/R2 刚体平动 UY 超限；反力/压力机器零。不能用于判定目标侧假设。 |
| C2 角色互换 D080 | 完成，未恢复接触 | 互换后径向六对终态仍 STAT/PRES/CNF 机器零；反力平衡、轴向链正常；角色归属排除。早期子步一次刚体位移回退，终态收敛。 |
| C4-1 KEYOPT(4)=1 节点检测 D080 | 完成，未恢复接触 | 120 径向单元终态仍 STAT/PRES/CNF 机器零；反力平衡、轴向链正常；检测点方式排除。 |
| C4-2 PINB 因子 2.0 D080 | 完成，未恢复接触 | 120 径向单元终态仍 STAT/PRES/CNF 机器零；反力 ±175.79 N 平衡、轴向链正常；检测带因子排除。 |
| C5 被动体 UX+UY 全约束 D080 | 未收敛/不可用 | 刚体位移超限中止（节点 3/254 UY>1e6）；环堆 R3/R2 自由体奇异；被动体全约束未消除环堆模态。中止前径向零结果不作对照证据。 |
| C3 面朝向离线审计 | 完成，排除面朝向根因 | prep7 只读转储，无求解；120 接触 + 408 目标实体侧别/外法向全部匹配。首次 deck 误用 file/resume 语法报 db 不存在，改 `resume,'audit3b','db'` 后 rc=0。 |
| 求解器实际 NX/NY 提取 | 未完成 | 现有输出通道未提供逐单元实际法向；需另选取证途径（如单元坐标方向复核或显式建元对照），本轮未强行推算。 |

## 7. 产物与路径
### E 盘归档（项目目录 `E:\R56_PTFE_WEAR_ANALYSIS\`）
- C1a：`03_ANSYS工程\R56_baseline\audit\c1a_outer_pilot\`（inp/out/db/rst/err/mntr/ldhi/log、radial/ring txt、gen_c1a.py、summarize_c1a.py）；记录 `09_脚本与日志\C1a_outer_pilot_record_20261121.md`。
- C1b：`03_ANSYS工程\R56_baseline\audit\c1b_inner_pilot\`（同名产物 + gen_c1b.py）；记录 `09_脚本与日志\C1b_inner_pilot_record_20261121.md`。
- H1 变体：`03_ANSYS工程\R56_baseline\audit\c1_3ring_pilot_variant\`（inp/out/db/rst/err/mntr/ldhi/log、各对 txt、audit_ax/body/node 复核 txt、gen_c1_3ring.py、audit_3ring.py）；记录 `09_脚本与日志\H1_3ring_pilot_variant_record_20261121.md`。
- H1b 变体：`03_ANSYS工程\R56_baseline\audit\c1h1b_pilot_variant_passive\`（29 个文件：h1b_d080 inp/out/db/rst/err/mntr/ldhi/log/stat、axial/body/径向 txt、audit_h1b 复核）；记录 `09_脚本与日志\H1b_pilot_variant_passive_record_20261121.md`；生成器 `09_脚本与日志\gen_h1b.py`、复核 `audit_h1b.py`。
- C5 被动体取证/对照：`03_ANSYS工程\R56_baseline\audit\c5_passive_drift\`（passive_dump inp/out/txt）、`audit\c5fix_passive_fullfix\`（c5fix_d080 全套 + 各对/ring txt、precheck.json）；记录 `09_脚本与日志\C5_passive_body_and_fix_record_20261121.md`；CSV `09_脚本与日志\R56_baseline_passive_body_disp_rst.csv`；脚本 `gen_passive_dump.py`、`run_passive_dump.py`、`parse_passive_base.py`、`gen_c5fix.py`、`run_c5fix.py`。
- C4-2 PINB：`03_ANSYS工程\R56_baseline\audit\c4pinb_pinball2\`（c4pinb_d080 全套 inp/out/db/rst/err/mntr/ldhi/log/stat、audit_c4pinb 复核 post txt、各对聚合 txt、ring txt、precheck.json）；记录 `09_脚本与日志\C4PINB_Pinball2_record_20261121.md`；汇总 `09_脚本与日志\R56_C4PINB_Pinball2_radial_audit.csv`；脚本 `gen_c4pinb.py`、`run_c4pinb.py`、`gen_audit_c4pinb.py`、`run_audit_c4pinb.py`、`parse_c4pinb_post.py`。
- C4-1 KEYOPT(4)：`03_ANSYS工程\R56_baseline\audit\c4k4_keyopt4_nodal\`（c4k4_d080 全套 inp/out/db/rst/err/mntr/ldhi/log/stat、audit_c4k4 复核 post txt、各对聚合 txt、run_status.json、precheck.json）；记录 `09_脚本与日志\C4K4_KEYOPT4_nodal_record_20261121.md`；汇总 `09_脚本与日志\R56_C4K4_KEYOPT4_nodal_radial_audit.csv`；脚本 `gen_c4k4.py`、`run_c4k4.py`、`gen_audit_c4k4.py`、`run_audit_c4k4.py`、`parse_c4k4_post.py`。
- C2 角色互换：`03_ANSYS工程\R56_baseline\audit\c2_roleswap\`（c2_d080 inp/out/db/rst/err/mntr/ldhi/log/stat、audit_c2 复核 deck/post/node5676 txt、各对聚合 txt、run_status.json、precheck.json）；记录 `09_脚本与日志\C2_roleswap_radial_record_20261121.md`；逐单元汇总 `09_脚本与日志\R56_C2_roleswap_radial_audit.csv`；脚本 `gen_c2.py`、`run_c2.py`、`gen_audit_c2.py`、`run_audit_c2.py`、`parse_c2_post.py`。
- C3 面朝向审计：`03_ANSYS工程\R56_baseline\audit\c3_face_orientation\`（faceori/faceori_tgt inp/out/err/log、nodes/coord txt）；记录 `09_脚本与日志\C3_face_orientation_record_20261121.md`；CSV `09_脚本与日志\R56_radial_solid_face_orientation_audit.csv`、`R56_radial_target_solid_side_audit.csv`；脚本 `gen_faceori.py`、`run_faceori.py`、`parse_faceori.py`、`gen_faceori_tgt.py`、`run_faceori_tgt.py`、`parse_faceori_tgt.py`、`check_iseg.py`。
- 标定 vs 基线接触定义核对：`03_ANSYS工程\R56_baseline\audit\contact_definition_compare_calib_baseline.md`（建对命令/单元/REAL/材料/μ/默认设置一致；差异在载荷路径、唇边角点几何、多体目标映射）。
- audit3b 附着/法向审计：`03_ANSYS工程\R56_baseline\audit\audit3b_isolid_normal\`（audit3b inp/out/db/rst/err/mntr/ldhi/log/stat、prep/post txt、solmat 归属交叉核对、gapdump 与脚本、basgap_d050/d080/d120 接触 PENE/IGAP/GGAP/CNF 复核 txt 与 `baseline_radial_gap_pene_note.md`）。
- 审计 CSV：`09_脚本与日志\R56_radial_pair_attribute_audit.csv`、`R56_radial_normal_audit.csv`、`R56_radial_isolid_normal_audit.csv`、`R56_radial_gap_probe.csv`、`R56_radial_gap_pernode_D050.csv`、`R56_radial_gap_pernode_D080.csv`、`R56_radial_gap_pernode_D120.csv`（生成器 `gen_gapdump_d50_d120.py`）；basgap 复核脚本 `gen_baseline_gap.py`、`summarize_basgap.py`；H1b 定位脚本 `identify_node.py`、`diff_decks.py`；目标覆盖/边型审计 `audit_target_span.py`、`audit_contact_edge.py`。
- 根因报告：`08_报告\R56_radial_contact_rootcause_20261121_0158.md`、`08_报告\R56_radial_contact_rootcause_addendum_20261121_0250.md`。
- 夜间日志：`09_脚本与日志\night_run_log_20261121.md`。

### ASCII 工作副本（MAPDL 输入/输出，中文路径挂起超时）
- 基线 `E:\r56_work\r56_base\`；C1a `E:\r56_work\r56_c1a\`；C1b `E:\r56_work\r56_c1b\`；H1 `E:\r56_work\r56_c1_3ring\`；H1b `E:\r56_work\r56_h1b\`；audit3b `E:\r56_work\r56_audit3b\`；材料归属 `E:\r56_work\r56_solmat\`；C2 `E:\r56_work\r56_c2\`；C4-1 `E:\r56_work\r56_c4k4\`；C4-2 `E:\r56_work\r56_c4pinb\`；C3 面朝向 `E:\r56_work\r56_faceori\`；被动体取证 `E:\r56_work\r56_passive\`；C5 全约束对照 `E:\r56_work\r56_c5fix\`。

## 8. 尚未解决的问题与建议下一步
1. **变体通路修复（首要）**：C5 已证被动体全约束不能消除环堆模态；下一轮先在单道/双道环复现轴向 V 面链闭合（压盖—R3—R2—R1—后座），再扩三环；复核基线 real1 初始 OPEN 与 R3/R2 自由漂移因果链。被动轴/壳在真实装配中的轴向支承（剖分环/机身）仍待图纸确认。
2. ~~C2 接触/目标角色互换诊断~~ **已完成（03:08）**：D080 独立副本互换径向角色，终态径向仍零接触；角色归属排除。
3. ~~C3 实体面级外法向复核~~ **已完成（03:23）**：实体形心侧别与边外法向 120/120、408/408 匹配，面朝向排除；剩余未取证仅为求解器实际 NX/NY（不入 rst）。
4. C4 单因素：~~KEYOPT(4) 检测点~~ **已排除（03:15）**；~~PINB 检测带因子~~ **已排除（03:27，因子 2.0 仍不恢复接触）**；KEYOPT(5)/KEYOPT(9) 属禁止的强行造接触手段，不试验；ICONT 属初始间隙自动闭合，与红线“不加人工干涉造接触”存在冲突，列为待人工复核项，本轮未试。
5. 取证缺口：求解器实际 NX/NY 法向；目标段编号—投影对应（C1a 中 ISEG 恒记首段 740，刚性 pilot 下该字段语义待核）。D050/D080/D120 逐节点几何间隙表已产出。
6. 待图纸/企业确认（不可造接触）：外圆设计上是否本留导向间隙；纯预紧无内压时内唇是否本就不贴轴；环内孔名义直径与初始配合状态；P1(A22-22) 身份/材料冲突；改性 PTFE 牌号/填充比例/实测本构、硬度、Archard K/m/n。
7. 红线维持：不启动旧三维正式模型；不改 PTFE 参数/μ/压盖行程掩盖拓扑；不加人工干涉；不将轴向 V 面反力冒充径向密封比压；假设值与实测/手册值分列；磨损、填充对照、补偿力继续冻结，直至径向接触基准通过门禁。
