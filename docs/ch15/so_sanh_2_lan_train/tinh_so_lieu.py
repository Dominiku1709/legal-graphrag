# -*- coding: utf-8 -*-
"""So sanh 2 lan train NB2: V2 = notebook2 Version 1 (10/10/2026, CHINH THUC, da test) va V2_5 = notebook2v5 (11/10, W&B).
Chi doc file ket qua (khong train, khong doc test). Chay: python tinh_so_lieu.py <thu_muc_dau_vao> -> so_lieu.json
Dau vao (giai nen san): v1/ (ket_qua_nb2_nhe.zip), v5/ (ket_qua_nb2_v5.zip), tl_v1/ tl_v5/ (train_logs_v2*.rar),
nb_v1.ipynb, nb_v5.ipynb, wandb_tom_tat.csv, wandb_lich_su.csv, rrf_dev.json (NB5), f2_train_log.json (file Bac gui 24/10)."""
import csv, glob, json, os, re, sys, statistics as st
D = sys.argv[1]
J = lambda p: json.load(open(os.path.join(D, p), encoding="utf-8"))
MO_HINH = sorted(os.path.basename(p)[:-5] for p in glob.glob(f"{D}/tl_v1/train_logs/*.json"))
CHI_SO = ["R@1", "R@5", "R@10", "MRR@10", "nDCG@10"]
out = {"mo_hinh": MO_HINH}

# 1) 48 cau dev QA (tieu chi chon mo hinh)
qa = {}
for v in ("v1", "v5"):
    for m in MO_HINH:
        e = J(f"{v}/finetune/ket_qua/eval_dev_{m}.json")["he"]
        qa.setdefault(m, {})[v] = {"don": e[m]["tb"], "rrf": e[f"RRF(B1,{m})"]["tb"]}
    b = J(f"{v}/finetune/ket_qua/eval_dev_baseline.json")["he"]
    qa.setdefault("_baseline", {})[v] = {k: b[k]["tb"] for k in b}
    qa.setdefault("_chon", {})[v] = J(f"{v}/finetune/ket_qua/chon_mo_hinh.json")
out["qa_dev"] = qa

# 2) train_log.json (dev cap cau hoi-doan luat luc huan luyen)
tl = {}
for m in MO_HINH:
    a, b = J(f"tl_v1/train_logs/{m}.json"), J(f"tl_v5/train_logs/{m}.json")
    tl[m] = {"v1": a, "v5": b, "tham_so_giong": {k: a[k] == b[k] for k in a if k not in ("dev", "phut")}}
out["train_log"] = tl

# 3) loss + diem dev tung epoch tu output notebook
def log_nb(p, idx):
    nb = json.load(open(os.path.join(D, p), encoding="utf-8"))
    o = "".join("".join(x.get("text", "")) if isinstance(x.get("text"), list) else str(x.get("text", "")) for x in nb["cells"][idx]["outputs"])
    o = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", o).replace("\r", "\n")
    r = {}
    for ph in re.split(r"\[\d+/17\] \(uu tien \d\) TRAIN ", o)[1:]:
        ten = ph.split(":")[0]
        r[ten] = {"loss": [[float(e), float(l)] for l, e in re.findall(r"'loss': '([\d.e-]+)'.*?'epoch': '([\d.]+)'", ph)],
                  "mrr_epoch": [float(x) for x in re.findall(r"'eval_dev_cosine_mrr@10': '([\d.]+)'", ph)],
                  "train_loss": [float(x) for x in re.findall(r"'train_loss': '([\d.]+)'", ph)][:1]}
    return r
out["nb_log"] = {"v1": log_nb("nb_v1.ipynb", 11), "v5": log_nb("nb_v5.ipynb", 12)}

# 4) W&B: ghep run voi output v5 theo R@5 tren 48 cau dev
tt = list(csv.DictReader(open(os.path.join(D, "wandb_tom_tat.csv"), encoding="utf-8-sig")))
ls = list(csv.DictReader(open(os.path.join(D, "wandb_lich_su.csv"), encoding="utf-8-sig")))
wb = {}
for r in tt:
    if r["run_name"] not in MO_HINH:
        continue
    w = {k: float(r[f"qa_dev/{k}"]) for k in CHI_SO if r.get(f"qa_dev/{k}")}
    khop = lambda v: len(w) == 5 and all(abs(w[k] - qa[r["run_name"]][v]["don"][k]) < 1e-9 for k in CHI_SO)
    loss = [[float(x["train/epoch"]), float(x["train/loss"])] for x in ls if x["run_id"] == r["run_id"] and x.get("train/loss")]
    wb.setdefault(r["run_name"], []).append({"run_id": r["run_id"], "tao": r["created"], "qa_dev": w, "qa_dev_R@5": w.get("R@5"),
                                             "khop_output_v5": khop("v5"), "khop_v1": khop("v1"), "loss": loss})
out["wandb"] = wb
# loss trung binh theo 2 khoang ma V2 ghi (V2 log moi 500 buoc = trung binh khoang) vs W&B V2_5 cung khoang
lk = {}
for m in MO_HINH:
    p1 = out["nb_log"]["v1"].get(m, {}).get("loss", [])
    run = next((w for w in wb.get(m, []) if w["khop_output_v5"]), None)
    if len(p1) == 2 and run:
        mocs = [(0, p1[0][0]), (p1[0][0], p1[1][0])]
        lk[m] = [{"khoang": [a, b], "v1": p1[i][1], "v5_wandb": st.mean([l for e, l in run["loss"] if a + 1e-3 < e <= b + 1e-3])}
                 for i, (a, b) in enumerate(mocs)]
out["loss_khoang"] = lk

# 5) NB5 (Ch.16) dung mo hinh cua lan nao?
nb5 = next(x for x in J("rrf_dev.json")["bang"] if x["ten"] == "Bi-encoder F1-D2-s42")
out["nb5"] = {"nb5": {k: nb5[k] for k in CHI_SO},
              "khop_v1": all(nb5[k] == qa["F1-D2-s42"]["v1"]["don"][k] for k in CHI_SO),
              "khop_v5": all(nb5[k] == qa["F1-D2-s42"]["v5"]["don"][k] for k in CHI_SO)}
# 6) file F2-D2-s42 Bac gui 24/10 la cua lan nao?
f2 = J("f2_train_log.json")
out["f2_gui"] = {"khop_v1": f2 == tl["F2-D2-s42"]["v1"], "khop_v5": f2 == tl["F2-D2-s42"]["v5"]}

# 7) tong hop chenh lech
d_tl = [tl[m]["v5"]["dev"]["dev_cosine_mrr@10"] - tl[m]["v1"]["dev"]["dev_cosine_mrr@10"] for m in MO_HINH]
d_qa = [qa[m]["v5"]["don"]["R@5"] - qa[m]["v1"]["don"]["R@5"] for m in MO_HINH]
out["tong_hop"] = {"tl_mrr": {"tb": st.mean(d_tl), "max_abs": max(map(abs, d_tl)), "v5_cao": sum(x > 0 for x in d_tl), "v5_thap": sum(x < 0 for x in d_tl)},
                   "qa_r5": {"tb": st.mean(d_qa), "max_abs": max(map(abs, d_qa)), "v5_cao": sum(x > 1e-12 for x in d_qa),
                             "v5_thap": sum(x < -1e-12 for x in d_qa), "bang": sum(abs(x) <= 1e-12 for x in d_qa)}}
json.dump(out, open(os.path.join(D, "so_lieu.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: out[k] for k in ("nb5", "f2_gui", "tong_hop")}, ensure_ascii=False, indent=1))
print({m: [(w["tao"][11:16], round(w["qa_dev_R@5"], 4), "v5" if w["khop_output_v5"] else ("V2" if w["khop_v1"] else "khac"), len(w["loss"])) for w in wb[m]] for m in wb})
print(qa["_chon"])
