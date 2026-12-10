# R56 夜间自主运行日志（2026-11-21）

## 启动前检查（2026-11-21 02:13:49）
- 执行环境：本地 DESKTOP-9PT618I，Windows，pwsh 7；MAPDL 2025 R2（v252，Build 25.2 UP20250519）。
- 求解器进程：仅许可证守护 ansyslmd(PID 44040)；两个孤儿 AnsysWBU(PID 15224/36800) 保持不动；无存活 MAPDL/python 求解进程。
- 磁盘：C 76.7 GB 空闲，E 538.0 GB 空闲；项目目录 `E:\R56_PTFE_WEAR_ANALYSIS` 存在且可读写。
- 睡眠：交流/直流睡眠索引均为 0（从不睡眠）。
- 工作 ASCII 目录：`E:\r56_work\`；中文路径仅用于最终归档。
- 红线：不改 STEP/基线/历史诊断；不启动 323.9 万单元三维正式模型；不改 PTFE 参数、μ、行程；不启动磨损/填充对照/补偿力。

## 任务顺序
1. audit3b：120 个径向接触单元 ISOLID 归属 + 实际 NX/NY + 目标段对应审计。
2. C1a：R3 外圆—壳体刚性 pilot 目标段单道环阳性对照。
3. C1b：R3 内唇—主轴刚性 pilot 单独验证。
4. 若未恢复：离线诊断（ISOLID/法向/ISEG/投影/对照差异），形成根因候选清单。
5. 每算例独立目录与 Jobname；归档 inp/db/out/rst/日志；夜间进度报告落 `08_报告`。

## 夜间轮次进展（截至 2026-11-21 02:50）
- 02:19 C1a 完成：D050 未压合；D080 外圆接触检出（连续带 e726–e738，PRES 0.0494–0.6102 MPa，CNFX 合计 103.38 N），阳性对照成立。记录 `C1a_outer_pilot_record_20261121.md`。
- 02:24 C1b 完成：D080 内唇全开放；D120 仅 e720/e721 局部接触（CNFX 合计 -4.993 N）。记录 `C1b_inner_pilot_record_20261121.md`。
- 02:35 H1 三环刚性 pilot 变体 D080/D120：自由体奇异，轴向链未闭合，反力/压力机器零；未作为对照证据，记录 `H1_3ring_pilot_variant_record_20261121.md`；H1b 待下一轮。
- 02:45 audit3b（ISOLID 归属/几何法向）与 solmat（材料归属交叉核对）工作副本归档至 `audit\audit3b_isolid_normal\`。
- 待办：H1b 保留被动轴/壳实体再换目标；求解器实际 NX/NY 取证；按新口径出径向间隙表；C2/C3/C4 单因素依次排队；磨损/填充对照/补偿力冻结中。

## 夜间轮次进展（截至 2026-11-21 02:58）
- 02:50 H1b（保留 area5/6 被动实体与 UX=0，仅径向目标换刚性 pilot）D080：17.0 s，ERROR 3 / WARNING 519，刚体位移 UY 1.461e6 超限；R3 +1.774e6、R2 -2.354e5 刚体平动，轴向链未闭合，反力/压力机器零；判定未通过、不作对照证据，记录 `H1b_pilot_variant_passive_record_20261121.md`，29 个文件归档 `audit\c1h1b_pilot_variant_passive\`。D120 未重复求解。
- 02:56 D050/D120 逐节点径向间隙表产出（`R56_radial_gap_pernode_D050.csv` / `R56_radial_gap_pernode_D120.csv`，各 126 行）；外圆三对在三个工况均处过闭合方向，内唇随行程张开；与既有 UX 极值探针一致。
- 求解器当前空闲，无存活求解进程；许可证守护与两个孤儿 WBU 未动。
- 待办：先排除变体生成器差异并复核基线 real1 初始贴合，再排 C2 角色互换；求解器实际 NX/NY 仍未取出；C3 实体面级法向、C4 单因素依次排队；磨损/填充对照/补偿力继续冻结。

## 夜间轮次进展（截至 2026-11-21 03:00）
- 03:00 巡检快照：求解器空闲；仅 ansyslmd(PID 44040) 与两个孤儿 AnsysWBU(15224/36800) 运行，未动；无 python/MAPDL 求解进程；C 76.8 GB、E 537.5 GB 空闲。
- 03:05 基线 D050/D080/D120 径向接触 PENE/IGAP/GGAP/CNF 只读复核：120 单元全部机器零量级；已注明 far-field 占位零限制，证据归档 audit3b_isolid_normal（basgap_*.txt + note）。
- 文档核实：NX/NY 法向仅 .out 可用、不入 rst；既有 deck 未打印，rst 无法回填，下一轮求解批次需开启接触单元输出。
- 03:00 cron 巡检任务 Active，下次触发 05:00（UNTIL 10:00）。

## 夜间轮次进展（截至 2026-11-21 03:02）
- 命令级 diff：H1b 与基线 prep7 轴向建对/约束/几何一致，差异仅径向目标换手工 pilot + pilot 节点约束 + cncheck。
- 定位 H1b 首个小枢轴节点 24815（r=16.100, y=-12.450）在壳体被动体 area6；被动体仅 UX=0、无 UY 约束、不挂接触，属孤立浮动体。下一轮变体：被动体整体固定或移除。
- 标定双块 vs 基线环簇接触定义核对落盘 `audit\contact_definition_compare_calib_baseline.md`：建对流程一致，差异在载荷路径/唇边角点/多体目标映射。
- 基线三工况径向 PENE/IGAP/GGAP/CNF 复核完成，机器零；far-field 占位零限制已注明。
- 求解器空闲；cron Active，下次 05:00。

## 夜间轮次进展（截至 2026-11-21 03:05）
- 环境复核：睡眠/休眠索引 0（从不），混合睡眠关闭；C 82.4 GB、E 577.2 GB 空闲；E 盘可写；仅 ansyslmd(PID 44040) 与两个孤儿 AnsysWBU(15224/36800)，未动；无 MAPDL/python 求解进程。
- 离线审计新增：六对目标段轴向覆盖 COVERED（目标面 y[-18.450,-1.450] 全包络接触边），目标节点 x 精确 r=11.000/16.000；120 个接触边全部竖直直边，无斜 V 面混入；baseline out 九对均识别为 deformable-deformable，pinball 0.21004–0.23551 mm。证据 `09_脚本与日志\R56_radial_target_segment_span_audit.csv`、`R56_radial_contact_edge_shape_audit.csv`。
- 排除项更新：目标段覆盖不足、目标位置偏置、接触边型混入、配对识别失败均排除；候选集中在 C1 可变形目标体变形/段投影、C3 实体面级法向/角点、C4 接触设置单因素、C5 设计物理口径。
- cron 巡检 Active，下次 05:00（UNTIL 10:00）；求解器空闲，未启动新算例。

## 夜间轮次进展（截至 2026-11-21 03:13）
- C2 角色互换对照完成：独立副本 `E:\r56_work\r56_c2\`（归档 `audit\c2_roleswap\`，35 文件），仅 radial real4–9 交换 CONTA172/TARGE169 归属，轴向对/BC/几何/网格/材料/μ/默认设置不变。
- D080 03:08:32→03:08:52（18.7 s，rc=1），终态 FORCE 收敛，反力 ±175.81 N（基线 ±175.790），轴向链闭合；早期子步节点 5676 UY=1.51e6 回退后恢复（ERROR 3/WARNING 40/枢轴 41）。
- 径向六对终态 STAT=0、PRES=0、CAREA=0、CNF 机器零（Σ|CNFX|≈5.36e-29 N/对）；瞬态 e2351(real9) 接触 2419 后掉线。判定：角色归属排除（C2 排除）。
- 节点 5676（r=16.000,y=-4.700，壳体被动体）终态 UY=8.6446e5，既有 UX-only 半约束浮动，与环链隔离。
- 记录 `09_脚本与日志\C2_roleswap_radial_record_20261121.md`；汇总 `R56_C2_roleswap_radial_audit.csv`；脚本 gen_c2/run_c2/gen_audit_c2/run_audit_c2/parse_c2_post 已归档 09。
- 求解器当前空闲；下一步排队：C4 单因素逐个试验（KEYOPT(4) 检测点优先），每次独立副本、只改一个因素；C3 法向待实际法向取证后再议。

## 夜间轮次进展（截至 2026-11-21 03:16）
- C4-1 单因素完成：独立副本 `E:\r56_work\r56_c4k4\`（归档 `audit\c4k4_keyopt4_nodal`，34 文件）；仅径向 KEYOPT(4) 0→1 节点检测，其余基线默认。
- D080 03:14:41→03:15:00（21.1 s，rc=0），终态收敛，0 ERROR / WARNING 48；反力 ±175.78 N，轴向链正常；120 径向单元终态 STAT/PRES/CNF 机器零（Σ|CNFX|≈1.58e-29 N/对）。判定：检测点方式排除。
- 离线补充：目标段轴向覆盖 COVERED、接触边全竖直直边、九对均被识别 deformable-deformable（见 span/edge CSV）；CONTA172 n3 为边中节点，实体面级内侧面取向需另取 PLANE183 节点序 dump，本轮未取。
- 红线维持：KEYOPT(5) 自动 CNOF、KEYOPT(9) 初始穿透/间隙处理不试验；未改 PTFE 参数/μ/行程；未加人工干涉。

## 夜间轮次进展（截至 2026-11-21 03:25）
- C3 面朝向离线审计完成：prep7 只读，resume audit3b.db 副本；接触面 120 CONTA172 外法向/实体侧别 20/20 对全部匹配，目标侧 408 TARGE169 实体内部侧别 68/对全部 OK；面朝向排除。
- ISEG 复核：基线 D080 六对 ISEG 均机器零（阈值 1e-6），终态未投影到目标段。
- 产物：audit\c3_face_orientation\；CSV R56_radial_solid_face_orientation_audit.csv、R56_radial_target_solid_side_audit.csv；记录 C3_face_orientation_record_20261121.md。
- 红线维持：未求解新工况、未改 PTFE 参数/μ/行程、未加人工干涉；KEYOPT(5)/KEYOPT(9) 不试验。

## 夜间轮次进展（截至 2026-11-21 03:28）
- C4-2 PINB 单因素完成：独立副本 `E:\r56_work\r56_c4pinb\`（归档 `audit\c4pinb_pinball2`，33 文件）；仅径向 real4–9 PINB 因子 1.0→2.0。
- D080 03:26:47→03:27:06（20.1 s，rc=0），第 11 平衡迭代收敛，0 ERROR / WARNING 47；反力 ±175.79 N，轴向链正常；120 径向单元终态 STAT/PRES/CNF 机器零（Σ|CNFX|≈1.578e-29 N/对）。判定：检测带因子排除。
- 红线维持：未加人工干涉、未改 PTFE 参数/μ/行程；KEYOPT(5)/KEYOPT(9) 不试验；ICONT 留作后续唯一可选单因素。

## 夜间轮次进展（截至 2026-11-21 03:35）
- 基线被动体漂移取证（直接读 rb_d080.rst）：主轴 343/466 节点 UY=-574.721 mm，壳体 343/466 节点 UY=+5168.411 mm；环带目标边 57/99 漂移；基线含 rigid-body motion 警告。
- C5 对照变体：area5/6 改 UX+UY=0，03:32:16→03:32:34（18.1 s，rc=1，6 ERROR），刚体位移超限中止；节点 3/254 UY>1e6，R2/R3 环堆自由体奇异。判定：被动体浮动非唯一根因，模态在环堆轴向链。变体未收敛，零结果不作对照证据。
- 归档：audit\c5_passive_drift、audit\c5fix_passive_fullfix；CSV R56_baseline_passive_body_disp_rst.csv；记录 C5_passive_body_and_fix_record_20261121.md。
- 红线维持：未改 PTFE 参数/μ/行程、未加人工干涉；未收敛结果未写成接触结论；磨损/填充对照/补偿力继续冻结。

## 夜间轮次进展（截至 2026-11-21 03:34）
- C3 面朝向离线审计完成：120 接触单元外法向/形心侧别 20/20 对匹配，408 目标段实体内部侧别 68/对 OK；面朝向/内部侧别/实体归属排除。CSV：`R56_radial_solid_face_orientation_audit.csv`、`R56_radial_target_solid_side_audit.csv`；记录 `C3_face_orientation_record_20261121.md`。
- C4-2 PINB 因子 2.0 单因素 D080：03:26:47→03:27:06，20.1 s，rc=0，0 ERROR/47 WARNING；反力 ±175.79 N，轴向链正常；120 径向单元终态 STAT/PRES/CAREA/CNF 机器零，Σ|CNFX|≈1.578e-29 N/对；检测带因子排除。CSV `R56_C4PINB_Pinball2_radial_audit.csv`；记录 `C4PINB_Pinball2_record_20261121.md`。
- C5 被动体取证：基线 rb_d080.rst 主轴 343/466 节点 UY=-574.721 mm、壳体 343/466 节点 UY=+5168.411 mm；环带目标边 57/99 漂移。全约束对照变体（area5/6 UX+UY=0）03:32:16→03:32:34，18.1 s，rc=1，6 ERROR，节点 3/254 UY>1e6，未收敛；环堆 R3/R2 自由体奇异，被动体 UY 自由模态非唯一根因，奇异模态位于轴向接触链早期未闭合。CSV `R56_baseline_passive_body_disp_rst.csv`；记录 `C5_passive_body_and_fix_record_20261121.md`。
- 03:34 复核：求解器空闲，无存活 MAPDL/python 进程；ansyslmd PID 44040、孤儿 WBU PID 15224/36800 未动；C 76.7 GB / E 537.2 GB 空闲；cron 巡检 18032180427266 Active（05:00/07:00/09:00 触发）。
- 待办：下一轮先在单/双道环复现轴向 V 面链闭合再扩三环；求解器实际 NX/NY 法向取证；ICONT 为唯一可选剩余单因素（KEYOPT(5)/KEYOPT(9) 禁止）；磨损/填充对照/补偿力继续冻结。

## 05:00 cron 巡检（系统时钟 03:40:48）
- 进程：无存活 MAPDL/python 求解进程；ansyslmd PID 44040 守护；孤儿 WBU PID 15224/36800 未动。内存空闲 15.5/31.4 GB；C 76.6 GB、E 537.2 GB。
- 阶段：未磨损基准接触诊断；05/06 目录为空，磨损/补偿继续冻结。
- 有效结果：基线 D050/D080/D120 rc=0 收敛，轴向反力 ±22.173 / ±175.790 / ±432.950 N；径向六对 STAT/PRES/CAREA/CNF 机器零；无有效径向接触压力；磨损量/补偿力无。I050 rc=1 废弃诊断不作证据。
- 本轮无新增求解；快照 `08_报告\Progress_20261121_0500.md`。下一巡检 07:00。

## 07:00 cron 巡检（系统时钟 05:11:32）
- 进程：无存活 MAPDL/python 求解进程；ansyslmd PID 44040 守护；孤儿 WBU PID 15224/36800 未动。内存空闲 15.3/31.4 GB；C 76.3 GB、E 537.2 GB。
- 无新算例、无 rst/out 刷新；最新产物停留 03:32:34（r56_c5fix）。05/06 目录为空，磨损/补偿继续冻结。
- 有效结果不变：基线 D050/D080/D120 rc=0 收敛，轴向反力 ±22.173 / ±175.790 / ±432.950 N；径向六对机器零；无有效径向接触压力；磨损量/补偿力无。
- 快照 `08_报告\Progress_20261121_0700.md`。下一巡检 09:00（夜间最后一次），届时刷新夜间报告定稿版。

## 09:00 cron 巡检（系统时钟 07:15:50，夜间收尾）
- 进程：无存活 MAPDL/python 求解进程；ansyslmd PID 44040 守护；孤儿 WBU PID 15224/36800 未动。内存空闲 15.3/31.4 GB；C 76.0 GB、E 537.2 GB。
- 无新算例、无 rst/out 刷新；05/06 目录为空，磨损/补偿继续冻结。
- 有效结果不变：基线 D050/D080/D120 rc=0 收敛，轴向反力 ±22.173 / ±175.790 / ±432.950 N；径向六对机器零；无有效径向接触压力；磨损量/补偿力无。
- 定稿报告：`08_报告\Night_Run_Report_R56_20261121_0715.md`；收尾快照 `08_报告\Progress_20261121_0900.md`；interim 版 0250 保留。
- 夜间轮次结束：待人工复核后再决定单/双道环链复现、法向取证与图纸口径确认；ICONT 待复核，未试。

## 09:04 cron 巡检（夜间末次收尾，系统时钟 2026-11-21 09:04:03）
- 进程：无存活 MAPDL/python 求解进程；ansyslmd PID 44040 守护；孤儿 WBU PID 15224/36800 未动。内存空闲 15.1/31.4 GB；C 76.1 GB、E 537.2 GB。
- 无新算例、无 rst/out 刷新；工作副本最新产物停留 03:32:34（r56_c5fix）。05/06 目录为空，磨损/补偿继续冻结。
- 有效结果不变：基线 D050/D080/D120 rc=0 收敛，轴向反力 ±22.173 / ±175.790 / ±432.950 N；径向六对机器零；无有效径向接触压力；磨损量/补偿力无。
- 快照 `08_报告\Progress_20261121_0904.md`；定稿报告 07:15 版不变。cron UNTIL 10:00:00，夜间轮次结束。
