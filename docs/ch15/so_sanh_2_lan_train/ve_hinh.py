# -*- coding: utf-8 -*-
"""Ve 2 hinh cho bao cao so sanh 2 lan train tu so_lieu.json. Chay: python ve_hinh.py <thu_muc chua so_lieu.json>"""
import json, os, statistics as st, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
D = sys.argv[1]
s = json.load(open(os.path.join(D, "so_lieu.json"), encoding="utf-8"))
XANH, CAM, MUC, LUOI = "#2563EB", "#D97706", "#374151", "#E5E7EB"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#9CA3AF", "axes.spines.top": False,
                     "axes.spines.right": False})

# Hinh 1: R@5 tren 48 cau dev QA theo cau hinh, 2 lan train (diem = tung seed, gach = trung binh)
cauhinh = ["F1-D1", "F1-D2", "F1-D3", "F2-D1", "F2-D2", "F2-D3", "F3-D1", "F3-D2", "F3-D3"]
fig, ax = plt.subplots(figsize=(9, 4.2), dpi=200)
for i, c in enumerate(cauhinh):
    for j, (v, mau, ten) in enumerate((("v1", XANH, "V2 – 10/10 (chính thức)"), ("v5", CAM, "V2_5 – 11/10 (W&B)"))):
        xs = [s["qa_dev"][m][v]["don"]["R@5"] for m in s["mo_hinh"] if m.startswith(c + "-")]
        x = i + (-0.17 if j == 0 else 0.17)
        ax.scatter([x] * len(xs), xs, s=28, color=mau, zorder=3, edgecolor="white", linewidth=0.8, label=ten if i == 0 else None)
        ax.hlines(st.mean(xs), x - 0.13, x + 0.13, color=mau, linewidth=2.2, zorder=2)
ax.axhline(s["qa_dev"]["_baseline"]["v1"]["M2"]["R@5"], color=MUC, linestyle="--", linewidth=1)
ax.text(8.45, s["qa_dev"]["_baseline"]["v1"]["M2"]["R@5"] + 0.008, "M2 (e5) – baseline mạnh nhất", ha="right", fontsize=8, color=MUC)
ax.set_xticks(range(len(cauhinh)), cauhinh)
ax.set_ylabel("R@5 trên 48 câu dev QA")
ax.grid(axis="y", color=LUOI, linewidth=0.8); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="lower right", fontsize=8.5)
fig.tight_layout(); fig.savefig(os.path.join(D, "hinh1_r5_cau_hinh.png")); plt.close(fig)

# Hinh 2: loss F1-D2 (3 seed): duong = W&B cua V2_5 (moi 0,06 epoch); doan ngang xanh = V2 (output notebook ghi loss
# TRUNG BINH moi khoang 500 buoc: epoch 0-1,48 va 1,48-2,96); doan ngang cam = trung binh W&B tren cung khoang
fig, ax = plt.subplots(figsize=(9, 4), dpi=200)
kieu = {"F1-D2-s42": "-", "F1-D2-s43": "--", "F1-D2-s44": ":"}
for m, ls in kieu.items():
    run = next(w for w in s["wandb"][m] if w["khop_output_v5"])
    e, l = zip(*sorted(run["loss"]))
    ax.plot(e, l, ls, color=CAM, linewidth=1.4, label=f"V2_5 {m} (W&B)")
    pts = s["nb_log"]["v1"][m]["loss"]
    for (e1, l1), x0 in zip(pts, (0, pts[0][0])):
        ax.hlines(l1, x0, e1, color=XANH, linewidth=2.4, zorder=3,
                  label="V2: loss trung bình mỗi nửa (output notebook)" if (m == "F1-D2-s42" and x0 == 0) else None)
        tb = [l for e, l in run["loss"] if x0 + 1e-3 < e <= e1 + 1e-3]
        ax.hlines(sum(tb) / len(tb), x0, e1, color=CAM, linewidth=1.2, linestyles="dashdot", zorder=2,
                  label="V2_5: trung bình W&B cùng khoảng" if (m == "F1-D2-s42" and x0 == 0) else None)
ax.set_xlabel("epoch"); ax.set_ylabel("train loss")
ax.grid(color=LUOI, linewidth=0.8); ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=8.5)
fig.tight_layout(); fig.savefig(os.path.join(D, "hinh2_loss_F1D2.png")); plt.close(fig)
print("ok")
