# -*- coding: utf-8 -*-
import io, os, shutil, glob

VAL = r"E:\R56_PTFE_WEAR_ANALYSIS\03_ANSYS工程\wear_validation"
SCR = r"E:\R56_PTFE_WEAR_ANALYSIS\09_脚本与日志"
WA = r"E:\r56_work\wear_validate"
WB = r"E:\r56_work\wear_twostep"
WS = r"C:\Users\zero\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.sessions\38454662102014722\agents\m_0cweqltabcb"

# T5a history artifacts
for f in ["wv_history.txt", "wv_history_summary.csv", "wv_integration_compare.txt",
          "wv_history_probe.inp", "wv_history_probe.out"]:
    shutil.copy2(os.path.join(WA, f), os.path.join(VAL, f))

# T5b two-step archive subfolder
TS = os.path.join(VAL, "two_step")
os.makedirs(TS, exist_ok=True)
for tag in ["step10", "step20", "step30"]:
    for ext in ["inp", "out"]:
        src = os.path.join(WB, "wear_twostep_%s.%s" % (tag, ext))
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(TS, "wear_twostep_%s.%s" % (tag, ext)))
    for ext in ["err", "esav"]:
        src = os.path.join(WB, "wv2_%s.%s" % (tag, ext))
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(TS, "wv2_%s.%s" % (tag, ext)))
    rst = os.path.join(WB, "wv2_%s.rst" % tag)
    if tag == "step30" and os.path.exists(rst):
        shutil.copy2(rst, os.path.join(TS, "wv2_%s.rst" % tag))
    ct = os.path.join(WB, "wv2_contact_%s.txt" % tag)
    if os.path.exists(ct):
        shutil.copy2(ct, os.path.join(TS, "wv2_contact_%s.txt" % tag))
for f in ["wv2_compare.txt", "wv2_compare.csv", "wv2_ls_probe.inp", "wv2_ls_probe.out", "wv2_ls_probe.txt"]:
    src = os.path.join(WB, f)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(TS, f))

# scripts
for f in ["probe_wv_history.py", "analyze_wv_history.py", "gen_wear_twostep.py",
          "analyze_wv_twostep.py", "probe_wv2_ls.py"]:
    shutil.copy2(os.path.join(WS, f), os.path.join(SCR, f))

print("synced")
for root, dirs, files in os.walk(VAL):
    for x in files:
        print(os.path.join(root, x))
