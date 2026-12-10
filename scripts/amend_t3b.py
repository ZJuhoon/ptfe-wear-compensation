# -*- coding: utf-8 -*-
import io
p = r"E:\R56_PTFE_WEAR_ANALYSIS\08_报告\R56_T3b_wear_validation_record_20261121.md"
amend = ("\n> **修订注记（2026-11-21 T5a/T5b）**：第 5 节“0.545 系数标定残差”判定已被后续复核推翻——"
         "0.545 由单步模型压力与滑移同步渐增的加载历程解释：逐子步积分比值 1.005，"
         "两步模型比值 1.02–1.06；K 不做调整，0.545 不得作为经验修正因子。"
         "详见 R56_T5b_two_step_residual_closure_20261121.md。\n")
b = io.open(p, encoding="utf-8-sig").read()
if "T5a/T5b" not in b:
    io.open(p, "a", encoding="utf-8-sig", newline="\n").write(amend)
print("ok")
