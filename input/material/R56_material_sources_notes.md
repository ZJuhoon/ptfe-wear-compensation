# R56 材料参数来源与置信标注（2026-11-21）

## 置信标注口径
- DATASHEET：厂家 TDS 实测值（牌号、配副、工况随表注明）。
- LITERATURE：公开文献/其他牌号典型值，仅作区间与敏感性参考。
- ASSUMED：无直接来源，按工程经验暂取，须在正式基准前替换。
- OLD-ARCHIVE：旧 R50/R55 归档值，仅背景参考，不作本次结论。
- MISSING：当前缺失，禁止编造厂家值；缺项在仿真中显式标 ASSUMED 并做敏感性。

## 已存厂家 TDS（02_材料参数）
1. PCI_25C_GR_LF_datasheet.pdf — PTFE Compounds Inc. 25 C/GR LF（石油焦+石墨 25±2%，深灰黑模压粉）
   - SG 2.07 g/cm³；拉伸 2100 psi；伸长率 110%；Shore D 61；载荷下变形 2.0%（ASTM D621）
   - 静摩擦 0.09 / 动摩擦 0.08（ASTM D1894，配副未注明）
   - Wear Factor 6 in³·min/(lb·ft·hr)；CTE 5.9e-5 in/in/°F
   - 缺：弹性模量、泊松比、压缩应力-应变曲线
2. PCI_25C_GR_FF_datasheet.pdf — 同系 FF 牌号（待比对）
3. AdvancedIndustrial_CarbonGraphite_PTFE.pdf — 碳石墨填充 PTFE（牌号未具名）
   - SG 2.06；拉伸 2300 psi；伸长 105%；弯曲模量 240,000 psi(≈1655 MPa)；压缩模量 85,000 psi(≈586 MPa)
   - Shore D 86；静 μ0.08 / 动 μ0.09（D3702）；连续使用温度 500°F
   - 注：Shore D 86 与 PCI 61 差异大，异牌号不互相套用；压缩模量仅作 E 区间参考。

## 文献候选（LITERATURE，未与本项目牌号绑定）
- MCG KEYLON：碳填充拉伸模量 520–550 MPa、石墨填充 425–460 MPa；弯曲模量碳 935–960、石墨 780–885 MPa。
- PMC9144413：纯 PTFE E=410 MPa、ν=0.45。
- Vital Polymers P7505 CG：23% 焦炭+2% 石墨，SG 2.070–2.120，Shore D≥62，球压硬度≥25 MPa，静 μ0.13–0.15/动 μ0.11–0.13，磨损系数 34×10⁻⁸ cm³·min/(kg·m·h)。
- nordberg PTFE C25：Shore D 63，μ0.07（P0.1 MPa/v1 m/s/Ra0.5），K 7.1×10⁻⁸ cm³·min/(kg·m·h)。
- bogadi PTFE IV 25% carbographite：Shore D≥62，SG 2.05–2.11，动 μ0.12–0.25，K 0.010–0.020（D3702）。

## 待补关键缺口
- 改性 PTFE 具体牌号/填充比例/厂家实测本构（E、ν、压缩应力-应变曲线）。
- PTFE—2Cr13 配副 Archard 磨损系数（SI，明确压力/速度/配副表面粗糙度条件）。
- 纯 PTFE 压缩应力-应变曲线；环内孔名义直径、初始过盈/配合间隙、接触带宽。
- 各 TDS 磨损因子口径核对（D3702 US 单位 ↔ ANSYS Archard K 形式），换算前不得直接代入。

## 红线
- 摩擦系数 μ ≠ 磨损系数 K，分别标注。
- 补偿力必须来自接触有限元求解，禁止用磨损深度×弹性模量估算。
- 缺实测参数标 ASSUMED，不编造厂家值；ASSUMED 与 DATASHEET/LITERATURE 分开记录。
