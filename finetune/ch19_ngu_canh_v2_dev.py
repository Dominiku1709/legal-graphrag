# -*- coding: utf-8 -*-
"""ch19_ngu_canh_v2_dev.py - Do anh huong cua NGU_CANH_VERSION v2 (answer_gen, 25/10/2026) tren 50 cau DEV, KHONG goi LLM.
  1. v1 tai lap dung Kaggle: prompt (sha) cua ca 50 cau trung sinh_v2_qwen4b.jsonl (NB9 20/10).
  2. v2: bao nhieu cau co doan chi co cau dan trong ngu canh (prompt doi), do dai prompt tang bao nhieu.
  3. 5 cau du phong cua Ch.19 (trang_thai du_phong): cau trich nguyen van v1 vs v2 + ket qua kiem tra trich dan.
Chi DEV. Ra: finetune/ket_qua/ch19/ngu_canh_v2_dev.json + .md"""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "finetune"))
import answer_gen  # noqa: E402
from citation_check import check  # noqa: E402
from ch18_graphrag_dev import he_thong  # noqa: E402

sha = lambda s: hashlib.sha1(s.encode("utf-8")).hexdigest()[:12]
K = {json.loads(x)["qid"]: json.loads(x) for x in open(ROOT / "finetune/ket_qua/ch19/sinh_v2_qwen4b.jsonl", encoding="utf-8")}
he, qa = he_thong()
ct, n_khop_v1, doi = [], 0, []
for q in qa:
    info, ids, ctx = he.retrieve(q["question"], q["as_of"])
    cset = {c["id"] for c in ctx}
    hl = lambda u: he.valid_at(u, info["as_of"])
    r = {"qid": q["qid"]}
    for v in ("v1", "v2"):
        answer_gen.NGU_CANH_VERSION = answer_gen.TRICH_VERSION = v
        _, user = answer_gen.build_prompt(info["text_norm"], ctx, info["as_of"])
        r[f"sha_{v}"], r[f"ky_tu_{v}"] = sha(user), len(user)
        if K[q["qid"]]["trang_thai"] == "du_phong":
            ex = answer_gen.generate_extractive(q["question"], ctx)
            rep = check(ex, cset, he.g, he.vt, hl, cau_hoi=q["question"])
            r[f"du_phong_{v}"] = {"cau_tra_loi": ex, "dat": rep["dat"], "loi": sorted({e[0] for e in rep["loi"]}),
                                  "canh_bao": sorted({w[0] for w in rep["canh_bao"]}), "trich_dan": rep["trich_dan"]}
    r["doan_chi_cau_dan"] = [c["id"] for c in ctx if answer_gen.chi_co_cau_dan(he.text[c["id"]])]
    r["v1_khop_kaggle"] = r["sha_v1"] == K[q["qid"]]["prompt_user_sha"]
    if "du_phong_v1" in r:
        r["v1_du_phong_khop_kaggle"] = r["du_phong_v1"]["cau_tra_loi"] + "\n\n" + answer_gen.DISCLAIMER == K[q["qid"]]["final_answer"]
    n_khop_v1 += r["v1_khop_kaggle"]
    ct.append(r)
answer_gen.NGU_CANH_VERSION = answer_gen.TRICH_VERSION = "v2"
anh = [r for r in ct if r["sha_v1"] != r["sha_v2"]]
kq = {"so_cau": len(ct), "v1_prompt_khop_kaggle": f"{n_khop_v1}/{len(ct)}",
      "v2_so_cau_prompt_doi": len(anh), "cau_prompt_doi": [r["qid"] for r in anh],
      "ky_tu_prompt_v1_max": max(r["ky_tu_v1"] for r in ct), "ky_tu_prompt_v2_max": max(r["ky_tu_v2"] for r in ct),
      "ky_tu_tang_tb_cau_doi": round(sum(r["ky_tu_v2"] - r["ky_tu_v1"] for r in anh) / max(1, len(anh))),
      "du_phong": {r["qid"]: {"v1_khop_kaggle": r["v1_du_phong_khop_kaggle"], "v1_dat": r["du_phong_v1"]["dat"],
                              "v2_dat": r["du_phong_v2"]["dat"], "v2_loi": r["du_phong_v2"]["loi"],
                              "v2_canh_bao": r["du_phong_v2"]["canh_bao"]} for r in ct if "du_phong_v1" in r},
      "chi_tiet": ct}
out = ROOT / "finetune/ket_qua/ch19/ngu_canh_v2_dev.json"
out.write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in kq.items() if k != "chi_tiet"}, ensure_ascii=False, indent=1))
