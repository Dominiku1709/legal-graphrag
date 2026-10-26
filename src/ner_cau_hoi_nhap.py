# -*- coding: utf-8 -*-
"""ner_cau_hoi_nhap.py - Doc nhan NHAP cho ~300 cau hoi huan luyen (cau hinh C, Chuong 11) va kiem tra.

Vao : data/ner/cau_hoi_train_300.json      [[ma, cau_hoi], ...]
      data/ner/cau_hoi_train_nhap_*.txt     dong "ma :: NHAN|cum ; NHAN|cum|n"  (n = lan xuat hien thu n, tinh tu 1;
                                            bo trong n = lan xuat hien ke tiep chua dung cua cung cum)
Ra  : data/ner/cau_hoi_train.jsonl          {"id","text","entities":[{label,start,end,text}],"nguon"}
Kiem: nhan hop le, cum co trong cau (khop dung chu hoa/thuong), n ton tai, khong chong lan, du 300 ma, khong trung ma.
Nhan do Claude soan nhap -> phai co Bac duyet truoc khi dung huan luyen cau hinh C (khai bao o 23.5).
Chay: python src/ner_cau_hoi_nhap.py
"""
import glob
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NHAN = {"CHU_THE", "CO_QUAN", "KHAI_NIEM", "THOI_HAN", "MUC_PHAT"}


def vi_tri(text, cum):
    out, i = [], text.find(cum)
    while i >= 0:
        out.append(i)
        i = text.find(cum, i + 1)
    return out


def doc_dong(ma, text, phan):
    ents, da_dung, loi = [], {}, []
    for p in [x.strip() for x in phan.split(";") if x.strip()]:
        f = [x.strip() for x in p.split("|")]
        if len(f) not in (2, 3) or f[0] not in NHAN:
            loi.append(f"{ma}: sai dinh dang '{p}'")
            continue
        nhan, cum = f[0], f[1]
        vt = vi_tri(text, cum)
        if not vt:
            loi.append(f"{ma}: khong thay '{cum}' trong cau")
            continue
        if len(f) == 3:
            n = int(f[2])
            if not 1 <= n <= len(vt):
                loi.append(f"{ma}: '{cum}' chi co {len(vt)} lan, khong co lan {n}")
                continue
            s = vt[n - 1]
        else:
            con = [v for v in vt if v not in da_dung.get(cum, set())]
            if not con:
                loi.append(f"{ma}: het lan xuat hien cua '{cum}'")
                continue
            s = con[0]
        da_dung.setdefault(cum, set()).add(s)
        ents.append({"label": nhan, "start": s, "end": s + len(cum), "text": cum})
    ents.sort(key=lambda e: e["start"])
    for a, b in zip(ents, ents[1:]):
        if b["start"] < a["end"]:
            loi.append(f"{ma}: chong lan '{a['text']}' / '{b['text']}'")
    return ents, loi


def main():
    cau = dict(map(tuple, json.load(open(ROOT / "data/ner/cau_hoi_train_300.json", encoding="utf-8"))))
    nhap, loi = {}, []
    for fp in sorted(glob.glob(str(ROOT / "data/ner/cau_hoi_train_nhap_*.txt"))):
        for dong in open(fp, encoding="utf-8"):
            if not dong.strip() or dong.startswith("#"):
                continue
            ma, _, phan = dong.rstrip("\n").partition("::")
            ma = ma.strip()
            if ma in nhap:
                loi.append(f"{ma}: trung ma")
            if ma not in cau:
                loi.append(f"{ma}: ma khong co trong cau_hoi_train_300.json")
                continue
            ents, l = doc_dong(ma, cau[ma], phan)
            loi += l
            nhap[ma] = ents
    thieu = [m for m in cau if m not in nhap]
    loi += [f"{m}: chua co nhan" for m in thieu]
    if loi:
        print("\n".join(loi))
        sys.exit(1)
    with open(ROOT / "data/ner/cau_hoi_train.jsonl", "w", encoding="utf-8") as f:
        for ma, text in cau.items():
            f.write(json.dumps({"id": "Q:" + ma, "text": text, "entities": nhap[ma],
                                "nguon": "claude_nhap_cho_bac_duyet"}, ensure_ascii=False) + "\n")
    dem = {}
    for e in (e for v in nhap.values() for e in v):
        dem[e["label"]] = dem.get(e["label"], 0) + 1
    co = sum(1 for v in nhap.values() if v)
    print(f"OK {len(nhap)} cau, {co} cau co thuc the, {sum(dem.values())} thuc the: {dem}")


if __name__ == "__main__":
    main()
