# -*- coding: utf-8 -*-
import io
p = r"E:\R56_PTFE_WEAR_ANALYSIS\08_报告\R56_final_delivery_gap_status_20261121.md"
s = io.open(p, encoding="utf-8-sig").read()

old_h = "### 9.2 v2 求解与接触状态（rc=0，0 ERROR，185 WARNING）"
new_h = "### 9.2 v2 求解与接触状态（rc=0，0 ERROR；WARNING 分类见 `R56_F1_gate_review_20261121.md` 第 5 节）"
s = s.replace(old_h, new_h)

old_b1 = "- 径向 real4（内唇—主轴）：20 接触单元终态 STAT=1 开放，PRES=0、CAREA=0、CNFX/CNFY=0；PENE 约 -14.4 ~ -21.8 µm（负向，口径待与文档符号复核），IGAP 机器零。"
new_b1 = "- 径向 real4（内唇—主轴）：20 接触单元终态 STAT=1 开放，PRES=0、CAREA=0、CNFX/CNFY=0；IGAP 机器零（初始共线 g0=0）；当前几何间隙 GGAP −1.441～−7.753 µm（负=开口），坐标法间隙 +1.439～+7.838 µm，两口径一致。旧版误读为 -14.4～-21.8 µm，系小数位换算错误，已作废。"
s = s.replace(old_b1, new_b1)

old_b2 = "- 内唇节点 UX=+1.44 ~ +7.84 µm（向 +r 方向、朝固定主轴移动）；主轴节点 UX/UY=0。"
new_b2 = "- 内唇节点 UX=+1.439 ~ +7.838 µm（**+r 方向，向外远离主轴**；旧版“朝主轴移动”方向判断错误，已按逐节点坐标法更正）；主轴目标节点 UX/UY≈机器零。"
s = s.replace(old_b2, new_b2)

old_b3 = "- 内唇向主轴方向移动但接触力仍为零：需继续核查目标段投影、接触法向、PENE/GGAP 符号口径，确认是检测投影未命中还是几何/加载本身未形成密封比压。"
new_b3 = "- 复核结论（详见 `R56_F1_gate_review_20261121.md`）：目标段投影正确（20 段全部落在 bore 竖边 r=11.000）；PENE/GAP/IGAP/GGAP 口径已按官方定义核对；无接触是零过盈、无内压、刚性后座假定边界下的自洽结果。门禁未通过的首要缺口是初始径向配合几何未按真实图纸确认，其次为介质压力工况与真实后座支承。"
s = s.replace(old_b3, new_b3)

io.open(p, "w", encoding="utf-8-sig", newline="\n").write(s)
print("patched", p)
print("remaining old wording:", "朝固定主轴" in s, "14.4 ~ -21.8" in s)
