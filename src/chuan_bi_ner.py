# -*- coding: utf-8 -*-
"""chuan_bi_ner.py - Chuan bi du lieu cho thi nghiem NER A/B/C (Chuong 11, muc 11.6.4; nhiem vu 11.4).

Thiet ke (ghi truoc khi chay, xem docs/ch11/thiet_ke_thi_nghiem.md):
  * Gold van ban = 120 don vi trong data/ner/mau_gan_nhan.json. MOI DIEU chua mot don vi gold bi loai khoi train/dev
    (khong chi rieng don vi do) de tranh ro ri giua cac khoan cung Dieu (muc 11.10).
  * Silver con lai chia theo DIEU (split_ner.py, seed 42): 15% Dieu -> dev, con lai -> train. Khong co "test silver":
    danh gia that chi tren gold gan tay.
  * 300 cau hoi huan luyen (cau_hoi_train.jsonl): 60 cau (Random(42)) vao dev chung, 240 cau vao train cua C.
    Dev giong het nhau cho B va C -> quy tac chon checkpoint nhu nhau.
  * Gold cau hoi = 100 cau test QA: chi dua NOI DUNG cau hoi (khong nhan) vao tep du doan.
  * Cau hinh A (quy tac) du doan ngay tai day: van ban mode="van_ban", cau hoi mode="cau_hoi".
Tach tu: pyvi (giong text_norm.segment(backend='pyvi'); 0/4056 doan bi normalize_text doi noi dung).
Ra: data/ner/thi_nghiem/{train_B,train_C,dev}_bio.jsonl, du_doan_vao.jsonl, pred_A.jsonl, thong_ke.json
Chay: python src/chuan_bi_ner.py
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ner_bio import to_bio  # noqa: E402
from ner_rules import tag  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
NER = ROOT / "data/ner"
OUT = NER / "thi_nghiem"


def dieu(uid):
    return ".".join(uid.split(".")[:2])


def bio_rows(rows):
    from pyvi import ViTokenizer
    out, broken = [], 0
    for r in rows:
        words = ViTokenizer.tokenize(r["text"]).split()
        tags, b = to_bio(r["text"], r["entities"], words)
        broken += b
        out.append({"id": r["id"], "words": words, "tags": tags})
    return out, broken


def ghi(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    silver = [json.loads(x) for x in open(NER / "silver.jsonl", encoding="utf-8")]
    mau = json.load(open(NER / "mau_gan_nhan.json", encoding="utf-8"))
    gold_dv = mau["van_ban_co_goi_y"] + mau["van_ban_gan_doi"]
    gold_dieu = {dieu(u) for u in gold_dv}
    cau_q = [json.loads(x) for x in open(NER / "cau_hoi_train.jsonl", encoding="utf-8")]
    qa_test = {json.loads(x)["qid"]: json.loads(x)["question"] for x in open(ROOT / "data/qa/qa_test.jsonl", encoding="utf-8")}

    # kiem tra: khong cau hoi huan luyen nao la cau test
    test_txt = set(qa_test.values())
    assert not [r for r in cau_q if r["text"] in test_txt], "cau hoi huan luyen trung cau test"
    assert not [r for r in cau_q if r["id"].startswith("Q:dev:") and r["id"][6:] in mau["cau_hoi_test"]]

    con = [r for r in silver if dieu(r["id"]) not in gold_dieu]
    ds_dieu = sorted({dieu(r["id"]) for r in con})
    random.Random(42).shuffle(ds_dieu)
    dev_dieu = set(ds_dieu[:round(len(ds_dieu) * 0.15)])
    s_train = [r for r in con if dieu(r["id"]) not in dev_dieu]
    s_dev = [r for r in con if dieu(r["id"]) in dev_dieu]

    q = sorted(cau_q, key=lambda r: r["id"])
    random.Random(42).shuffle(q)
    q_dev, q_train = q[:60], q[60:]

    (b_train, br1), (b_dev_s, br2), (b_qtr, br3), (b_qdev, br4) = (bio_rows(x) for x in (s_train, s_dev, q_train, q_dev))
    ghi(OUT / "train_B_bio.jsonl", b_train)
    ghi(OUT / "train_C_bio.jsonl", b_train + b_qtr)
    ghi(OUT / "dev_bio.jsonl", b_dev_s + b_qdev)

    by_id = {r["id"]: r for r in silver}
    vao = [{"id": u, "text": by_id[u]["text"], "tap": "gold_van_ban"} for u in gold_dv] + \
          [{"id": k, "text": qa_test[k], "tap": "gold_cau_hoi"} for k in mau["cau_hoi_test"]]
    ghi(OUT / "du_doan_vao.jsonl", vao)
    ghi(OUT / "pred_A.jsonl", [{"id": r["id"], "text": r["text"], "tap": r["tap"],
                                "entities": tag(r["text"], "van_ban" if r["tap"] == "gold_van_ban" else "cau_hoi")}
                               for r in vao])

    def dem(rows):
        return dict(Counter(t[2:] for r in rows for t in r["tags"] if t.startswith("B-")))

    tk = {"gold_dieu_loai": len(gold_dieu), "silver_tong": len(silver), "silver_bi_loai": len(silver) - len(con),
          "train_silver_don_vi": len(s_train), "dev_silver_don_vi": len(s_dev), "dev_dieu": len(dev_dieu),
          "train_dieu": len(ds_dieu) - len(dev_dieu), "cau_hoi_train_C": len(q_train), "cau_hoi_dev": len(q_dev),
          "thuc_the_train_B": dem(b_train), "thuc_the_cau_hoi_train_C": dem(b_qtr), "thuc_the_dev": dem(b_dev_s + b_qdev),
          "thuc_the_bi_tach_tu_cat_ngang": br1 + br2 + br3 + br4,
          "du_doan_vao": dict(Counter(r["tap"] for r in vao)),
          "kiem_tra_ro_ri": {"don_vi_gold_trong_train_dev": sum(1 for r in s_train + s_dev if r["id"] in set(gold_dv)),
                             "dieu_gold_trong_train_dev": len({dieu(r["id"]) for r in s_train + s_dev} & gold_dieu)}}
    assert tk["kiem_tra_ro_ri"]["dieu_gold_trong_train_dev"] == 0
    (OUT / "thong_ke.json").write_text(json.dumps(tk, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(tk, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
