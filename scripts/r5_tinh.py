# -*- coding: utf-8 -*-
"""
r5_tinh.py - R5: kappa, hoi y, chot nhan va tinh chi so danh gia canh (Huong_dan_viet_paper_KG_v3/05_R5).

Dau vao : data/danh_gia/da_cham/sheet_cham_Minh.xlsx, sheet_cham_Bac.xlsx (sheet R2 da cham, Minh / Bac gui lai)
          data/danh_gia/sample_*.csv, sampling_log.json (R2); data/graph/refs.csv, unresolved.csv (kg-v1.0)
Hai buoc:
  python scripts/r5_tinh.py kappa   kiem sheet hop le; kappa TRUOC hoi y -> kappa_truoc_hoi_y.json (so chinh KHONG
                                    tinh 20 dong pilot vi hai nguoi da so sanh; them so tat_ca de tham khao);
                                    dong lech -> hoi_y_precision.csv, hoi_y_unresolved.csv, hoi_y_recall.csv
                                    (Phuc dien nhan_chot / giu + ly_do_trong_tai; chay lai KHONG mat phan da dien)
  python scripts/r5_tinh.py chot    labels_final.csv, recall_gold.csv, edge_eval.json (moi so cua muc W5)
Dong hai nguoi da dong y KHONG sua. Tang cham toan bo: precision la so chinh xac cua tong the, khong co khoang tin cay
lay mau. Kappa va Wilson 95% tinh bang thu vien chuan (khong can sklearn / statsmodels).
"""
import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DG = ROOT / "data" / "danh_gia"
IN = DG / "da_cham"
GRAPH = ROOT / "data" / "graph"
NGUOI = ("Minh", "Bac")
NHAN_P = {"DUNG", "SAI_DICH", "KHONG_PHAI"}
NHAN_U = {"NGOAI_DUNG", "TRONG_CORPUS", "KHONG_TON_TAI_DUNG", "KHONG_PHAI"}
TANG = ("THAM_CHIEU_cung_vb", "THAM_CHIEU_lien_vb", "UY_QUYEN", "QUY_DINH_CHI_TIET", "DINH_NGHIA")
TANG_MAU = {"THAM_CHIEU_cung_vb"}                       # tang lay mau -> co khoang tin cay; con lai cham toan bo
KHONG_CO = {"khong co", "không có", "khong_co", "none", "-"}
Z = 1.959963984540054


# ------------------------------------------------------------------ thong ke
def wilson(k, n):
    """Ty le va khoang Wilson 95%: (p, thap, cao)."""
    if n == 0:
        return None
    p = k / n
    d = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return round(p, 4), round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)


def kappa(a, b):
    """Cohen's kappa cho hai day nhan cung do dai."""
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return 1.0 if pe == 1 else round((po - pe) / (1 - pe), 4)


def dien_giai(k):
    if k is None:
        return None
    return "yeu" if k <= 0.40 else "trung binh" if k <= 0.60 else "dang ke" if k <= 0.80 else "gan nhu hoan toan"


# ------------------------------------------------------------------ doc du lieu
def load_csv(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def chu(v):
    return "" if v is None else str(v).strip()


def doc_sheet(path):
    """{'precision': {sid: (nhan, ghi_chu)}, 'unresolved': {sid: (nhan, dich_dung, ghi_chu)},
    'recall': {unit_id: [(dich, cum, ghi_chu)]}} - doc theo TEN cot (nguoi cham co the chen dong / doi do rong)."""
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=True)

    def rows(name):
        it = wb[name].iter_rows(values_only=True)
        head = [chu(h) for h in next(it)]
        for r in it:
            d = dict(zip(head, r))
            if any(chu(v) for v in d.values()):
                yield d
    out = {"precision": {}, "unresolved": {}, "recall": {}}
    for d in rows("precision"):
        out["precision"][chu(d["sample_id"])] = (chu(d["nhan"]).upper(), chu(d["ghi_chu"]))
    for d in rows("unresolved"):
        out["unresolved"][chu(d["sample_id"])] = (chu(d["nhan"]).upper(), chu(d["dich_dung_neu_TRONG_CORPUS"]),
                                                 chu(d["ghi_chu"]))
    for d in rows("recall"):
        out["recall"].setdefault(chu(d["unit_id"]), []).append((chu(d["dich"]), chu(d["cum_dan_chieu"]),
                                                               chu(d["ghi_chu"])))
    return out


def chuan_dich(x):
    x = x.strip().rstrip(".;,")
    if x.upper().startswith("NGOAI:"):
        return "NGOAI:" + x[6:].strip().replace("ND-CP", "NĐ-CP").replace("đ", "Đ")
    return x


def tap_dich(dong):
    """Tap dich chuan hoa cua mot don vi recall; 'khong co' -> tap rong."""
    return {chuan_dich(d) for d, _, _ in dong if d and d.lower() not in KHONG_CO}


def kiem_hop_le(nguoi, s, mau_p, mau_u, recall_cua):
    loi = []
    for ten, mau, nhan_hl, sheet in (("precision", mau_p, NHAN_P, s["precision"]),
                                     ("unresolved", mau_u, NHAN_U, s["unresolved"])):
        thieu, la = set(mau) - set(sheet), set(sheet) - set(mau)
        if thieu:
            loi.append(f"{nguoi}/{ten}: thieu sample_id {sorted(thieu)[:10]}")
        if la:
            loi.append(f"{nguoi}/{ten}: sample_id la {sorted(la)[:10]}")
        for sid, v in sheet.items():
            if v[0] not in nhan_hl:
                loi.append(f"{nguoi}/{ten}/{sid}: nhan '{v[0]}' khong hop le ({' / '.join(sorted(nhan_hl))})")
            elif v[0] not in ("DUNG", "NGOAI_DUNG") and not v[-1]:
                loi.append(f"{nguoi}/{ten}/{sid}: nhan {v[0]} phai co ghi chu")
            if ten == "unresolved" and v[0] == "TRONG_CORPUS" and not v[1]:
                loi.append(f"{nguoi}/unresolved/{sid}: TRONG_CORPUS phai ghi dich_dung_neu_TRONG_CORPUS")
    thieu = set(recall_cua) - set(s["recall"])
    if thieu:
        loi.append(f"{nguoi}/recall: thieu don vi {sorted(thieu)[:10]}")
    for u in recall_cua:
        dong = s["recall"].get(u, [])
        if dong and not any(d for d, _, _ in dong):
            loi.append(f"{nguoi}/recall/{u}: o 'dich' trong (ghi ma dich hoac 'khong co')")
    return loi


def nap():
    mau_p = {r["sample_id"]: r for r in load_csv(DG / "sample_precision.csv")}
    mau_u = {r["sample_id"]: r for r in load_csv(DG / "sample_unresolved.csv")}
    mau_r = load_csv(DG / "sample_recall.csv")
    s = {n: doc_sheet(IN / f"sheet_cham_{n}.xlsx") for n in NGUOI}
    loi = []
    for n in NGUOI:
        loi += kiem_hop_le(n, s[n], mau_p, mau_u, [r["unit_id"] for r in mau_r if r["nhom"] in ("chung", n)])
    if loi:
        print("SHEET CHUA HOP LE - sua roi chay lai:")
        print("\n".join("  " + x for x in loi))
        sys.exit(1)
    return mau_p, mau_u, mau_r, s


# ------------------------------------------------------------------ hoi y (giu phan Phuc da dien)
def ghi_hoi_y(path, rows, cols, khoa, cot_dien):
    cu = {}
    if path.exists():
        cu = {tuple(r[k] for k in khoa): r for r in load_csv(path)}
    for r in rows:
        old = cu.get(tuple(r[k] for k in khoa), {})
        for c in cot_dien:
            r[c] = old.get(c, "")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return sum(1 for r in rows if not all(r[c] for c in cot_dien))


def buoc_kappa():
    mau_p, mau_u, mau_r, s = nap()
    m, b = s["Minh"], s["Bac"]
    ids_p = sorted(mau_p)
    # 20 dong pilot da duoc hai nguoi ngoi so sanh -> khong doc lap: kappa CHINH tinh tren phan con lai
    ids_np = [i for i in ids_p if mau_p[i].get("dot") != "pilot"]

    def kp(ids):
        return {"n": len(ids), "kappa": kappa([m["precision"][i][0] for i in ids], [b["precision"][i][0] for i in ids]),
                "dong_y": sum(m["precision"][i][0] == b["precision"][i][0] for i in ids)}
    kq = {"precision": {"khong_pilot": kp(ids_np), "tat_ca": kp(ids_p)}}
    for t in TANG:
        ids = [i for i in ids_np if mau_p[i]["tang"] == t]
        d = kp(ids)
        if len(ids) < 20:
            d["kappa"] = None
        kq["precision"][t] = d
    ids_u = sorted(mau_u)
    kq["unresolved"] = {"n": len(ids_u), "kappa": kappa([m["unresolved"][i][0] for i in ids_u],
                                                        [b["unresolved"][i][0] for i in ids_u])}
    chung = [r["unit_id"] for r in mau_r if r["nhom"] == "chung"]
    hop = giao = 0
    for u in chung:
        a, c = tap_dich(m["recall"][u]), tap_dich(b["recall"][u])
        hop, giao = hop + len(a | c), giao + len(a & c)
    kq["recall_20_don_vi_chung"] = {"don_vi": len(chung), "dich_ca_hai_cung_ghi": giao, "dich_it_nhat_mot_nguoi_ghi": hop,
                                    "ty_le_trung": round(giao / hop, 4) if hop else None}
    for k in ("precision",):
        for v in kq[k].values():
            v["dien_giai"] = dien_giai(v["kappa"])
    kq["unresolved"]["dien_giai"] = dien_giai(kq["unresolved"]["kappa"])
    kq["ghi_chu"] = ("Tinh TRUOC hoi y. So chinh: precision.khong_pilot (bo 20 dong pilot da duoc hai nguoi so sanh "
                     "nen khong doc lap); tat_ca chi de tham khao. Kappa theo tang tinh tren phan khong pilot, "
                     "chi khi tang co >= 20 dong.")
    (DG / "kappa_truoc_hoi_y.json").write_text(json.dumps(kq, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
                                               newline="\n")

    lech_p = [{"sample_id": i, "tang": mau_p[i]["tang"], "loai": mau_p[i]["loai"], "nguon": mau_p[i]["nguon"],
               "dich": mau_p[i]["dich"], "cum_goc": mau_p[i]["cum_goc"],
               "nhan_Minh": m["precision"][i][0], "ghi_chu_Minh": m["precision"][i][1],
               "nhan_Bac": b["precision"][i][0], "ghi_chu_Bac": b["precision"][i][1]}
              for i in ids_p if m["precision"][i][0] != b["precision"][i][0]]
    con_p = ghi_hoi_y(DG / "hoi_y_precision.csv", lech_p, list(lech_p[0]) + ["nhan_chot", "ly_do_trong_tai"]
                      if lech_p else ["sample_id", "nhan_chot", "ly_do_trong_tai"], ["sample_id"],
                      ["nhan_chot", "ly_do_trong_tai"])
    lech_u = [{"sample_id": i, "nguon": mau_u[i]["nguon"], "dich": mau_u[i]["dich"], "cum_goc": mau_u[i]["cum_goc"],
               "nhan_Minh": m["unresolved"][i][0], "dich_dung_Minh": m["unresolved"][i][1],
               "ghi_chu_Minh": m["unresolved"][i][2], "nhan_Bac": b["unresolved"][i][0],
               "dich_dung_Bac": b["unresolved"][i][1], "ghi_chu_Bac": b["unresolved"][i][2]}
              for i in ids_u if m["unresolved"][i][0] != b["unresolved"][i][0]]
    con_u = ghi_hoi_y(DG / "hoi_y_unresolved.csv", lech_u, list(lech_u[0]) + ["nhan_chot", "dich_dung_chot",
                                                                              "ly_do_trong_tai"]
                      if lech_u else ["sample_id", "nhan_chot", "dich_dung_chot", "ly_do_trong_tai"], ["sample_id"],
                      ["nhan_chot", "ly_do_trong_tai"])
    lech_r = []
    for u in chung:
        a, c = tap_dich(m["recall"][u]), tap_dich(b["recall"][u])
        for d in sorted(a ^ c):
            lech_r.append({"unit_id": u, "dich": d, "Minh_ghi": "co" if d in a else "", "Bac_ghi": "co" if d in c else ""})
    con_r = ghi_hoi_y(DG / "hoi_y_recall.csv", lech_r, ["unit_id", "dich", "Minh_ghi", "Bac_ghi", "giu", "ly_do_trong_tai"],
                      ["unit_id", "dich"], ["giu", "ly_do_trong_tai"])
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    print(f"Dong lech can trong tai: precision {len(lech_p)} (chua dien {con_p}), unresolved {len(lech_u)} "
          f"(chua dien {con_u}), recall {len(lech_r)} (chua dien {con_r})")
    print("Phuc dien nhan_chot / giu (co|khong) + ly_do_trong_tai trong data/danh_gia/hoi_y_*.csv, roi chay: "
          "python scripts/r5_tinh.py chot")


# ------------------------------------------------------------------ chot
def doc_hoi_y(path, khoa, cot, hop_le):
    if not path.exists():
        return {}, []
    out, loi = {}, []
    for r in load_csv(path):
        k = tuple(r[x] for x in khoa)
        v = r[cot].strip().lower() if cot == "giu" else r[cot].strip().upper()
        if v not in hop_le or not r["ly_do_trong_tai"].strip():
            loi.append(f"{path.name} {k}: can {cot} trong {sorted(hop_le)} va ly_do_trong_tai")
        out[k] = r
    return out, loi


def buoc_chot():
    mau_p, mau_u, mau_r, s = nap()
    m, b = s["Minh"], s["Bac"]
    hp, l1 = doc_hoi_y(DG / "hoi_y_precision.csv", ["sample_id"], "nhan_chot", NHAN_P)
    hu, l2 = doc_hoi_y(DG / "hoi_y_unresolved.csv", ["sample_id"], "nhan_chot", NHAN_U)
    hr, l3 = doc_hoi_y(DG / "hoi_y_recall.csv", ["unit_id", "dich"], "giu", {"co", "khong"})
    loi = l1 + l2 + l3
    labels = []
    for sid, r in sorted(mau_p.items()):
        a, c = m["precision"][sid][0], b["precision"][sid][0]
        if a == c:
            nhan, nguon_nhan, ly_do = a, "dong_y", ""
        elif (sid,) in hp:
            nhan, nguon_nhan, ly_do = hp[(sid,)]["nhan_chot"].strip().upper(), "trong_tai", hp[(sid,)]["ly_do_trong_tai"]
        else:
            loi.append(f"hoi_y_precision.csv: thieu dong lech {sid} (chay lai buoc kappa)")
            continue
        labels.append({"bang": "precision", "sample_id": sid, "tang": r["tang"], "loai": r["loai"], "nguon": r["nguon"],
                       "dich": r["dich"], "rule_id": r["rule_id"], "nhan_Minh": a, "nhan_Bac": c, "nhan_cuoi": nhan,
                       "dich_dung": "", "nguon_nhan": nguon_nhan, "ly_do_trong_tai": ly_do})
    for sid, r in sorted(mau_u.items()):
        a, c = m["unresolved"][sid], b["unresolved"][sid]
        if a[0] == c[0]:
            nhan, dd, nguon_nhan, ly_do = a[0], a[1] or c[1], "dong_y", ""
        elif (sid,) in hu:
            h = hu[(sid,)]
            nhan, dd, nguon_nhan, ly_do = h["nhan_chot"].strip().upper(), h.get("dich_dung_chot", ""), "trong_tai", \
                h["ly_do_trong_tai"]
        else:
            loi.append(f"hoi_y_unresolved.csv: thieu dong lech {sid} (chay lai buoc kappa)")
            continue
        labels.append({"bang": "unresolved", "sample_id": sid, "tang": r["ly_do"], "loai": r["loai"], "nguon": r["nguon"],
                       "dich": r["dich"], "rule_id": r["rule_id"], "nhan_Minh": a[0], "nhan_Bac": c[0], "nhan_cuoi": nhan,
                       "dich_dung": dd, "nguon_nhan": nguon_nhan, "ly_do_trong_tai": ly_do})
    gold = []
    for r in mau_r:
        u = r["unit_id"]
        if r["nhom"] == "chung":
            a, c = tap_dich(m["recall"][u]), tap_dich(b["recall"][u])
            ds = set(a & c)
            for d in a ^ c:
                h = hr.get((u, d))
                if h is None:
                    loi.append(f"hoi_y_recall.csv: thieu ({u}, {d}) (chay lai buoc kappa)")
                elif h["giu"].strip().lower() == "co":
                    ds.add(d)
        else:
            ds = tap_dich(s[r["nhom"]]["recall"][u])
        gold += [{"unit_id": u, "nhom": r["nhom"], "dich": d} for d in sorted(ds)]
    if loi:
        print("CHUA CHOT DUOC:")
        print("\n".join("  " + x for x in loi))
        sys.exit(1)

    cols = list(labels[0])
    with open(DG / "labels_final.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(labels)
    refs = {(r["nguon"], r["dich"]) for r in load_csv(GRAPH / "refs.csv")}
    unres = {(r["nguon"], chuan_dich(r["dich"])) for r in load_csv(GRAPH / "unresolved.csv")}
    for g in gold:
        g["ngoai_corpus"] = "co" if g["dich"].startswith("NGOAI:") else ""
        g["bat_duoc"] = "co" if ((g["unit_id"], g["dich"]) in (unres if g["ngoai_corpus"] else refs)) else ""
    with open(DG / "recall_gold.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["unit_id", "nhom", "dich", "ngoai_corpus", "bat_duoc"], lineterminator="\n")
        w.writeheader()
        w.writerows(gold)
    print(json.dumps(tinh_chi_so(labels, gold, len(mau_r)), ensure_ascii=False, indent=1))


def tinh_chi_so(labels, gold, n_don_vi_recall):
    log = json.loads((DG / "sampling_log.json").read_text(encoding="utf-8"))
    tt = log["tong_the"]
    kq = {"phien_ban": log["phien_ban"], "commit": log["commit"], "seed": log["seed"], "precision": {}}
    p = [x for x in labels if x["bang"] == "precision"]
    for t in TANG:
        rows = [x for x in p if x["tang"] == t]
        k, n = sum(x["nhan_cuoi"] == "DUNG" for x in rows), len(rows)
        d = {"tong_the": tt[t], "so_cham": n, "dung": k, "nhan": dict(Counter(x["nhan_cuoi"] for x in rows)),
             "cach_cham": "lay mau" if t in TANG_MAU else "toan bo", "precision": round(k / n, 4) if n else None}
        if t in TANG_MAU and n:
            d["wilson95"] = list(wilson(k, n)[1:])
        else:
            d["ghi_chu"] = "cham toan bo tong the: so chinh xac, khong co khoang tin cay lay mau"
        kq["precision"][t] = d
    c, l = kq["precision"]["THAM_CHIEU_cung_vb"], kq["precision"]["THAM_CHIEU_lien_vb"]
    if c["precision"] is not None and l["precision"] is not None:
        nc, nl = c["tong_the"], l["tong_the"]
        pw = (nc * c["precision"] + nl * l["precision"]) / (nc + nl)
        lo = (nc * c["wilson95"][0] + nl * l["precision"]) / (nc + nl)
        hi = (nc * c["wilson95"][1] + nl * l["precision"]) / (nc + nl)
        kq["precision"]["THAM_CHIEU_co_trong_so"] = {
            "precision": round(pw, 4), "khoang_95": [round(lo, 4), round(hi, 4)],
            "cong_thuc": "(N_cung*p_cung + N_lien*p_lien)/(N_cung+N_lien); khoang chi do tang cung VB (lay mau)"}
    u = [x for x in labels if x["bang"] == "unresolved"]
    ng = [x for x in u if x["tang"] == "van ban ngoai corpus"]
    kq["unresolved"] = {
        "ngoai_corpus": {"tong_the": tt["unresolved_ngoai_corpus"], "so_cham": len(ng),
                         "ngoai_dung": sum(x["nhan_cuoi"] == "NGOAI_DUNG" for x in ng),
                         "ty_le_ngoai_dung_wilson95": list(wilson(sum(x["nhan_cuoi"] == "NGOAI_DUNG" for x in ng), len(ng)) or []),
                         "nhan": dict(Counter(x["nhan_cuoi"] for x in ng))},
        "khong_ton_tai": {"tong_the": tt["unresolved_khong_ton_tai"],
                          "nhan": dict(Counter(x["nhan_cuoi"] for x in u if x["tang"] != "van ban ngoai corpus"))},
        "trong_corpus_canh_bi_lo": [{"sample_id": x["sample_id"], "nguon": x["nguon"], "dich_dung": x["dich_dung"]}
                                    for x in u if x["nhan_cuoi"] == "TRONG_CORPUS"],
    }
    rec = {}
    for ten, rows in (("trong_corpus", [g for g in gold if not g["ngoai_corpus"]]),
                      ("ngoai_corpus", [g for g in gold if g["ngoai_corpus"]])):
        k, n = sum(bool(g["bat_duoc"]) for g in rows), len(rows)
        rec[ten] = {"gold": n, "bat_duoc": k, "recall_wilson95": list(wilson(k, n) or [])}
    rec["don_vi"] = n_don_vi_recall
    rec["ghi_chu"] = ("Gold = dan chieu tim bang tay (20 don vi chung da trong tai). Bat duoc: trong corpus = co dong "
                      "refs.csv cung (nguon, dich); ngoai corpus = co dong unresolved.csv cung nguon va NGOAI:<so hieu>.")
    kq["recall"] = rec
    kq["kappa_truoc_hoi_y"] = json.loads((DG / "kappa_truoc_hoi_y.json").read_text(encoding="utf-8"))
    kq["trong_tai"] = {"precision": sum(x["nguon_nhan"] == "trong_tai" for x in p),
                       "unresolved": sum(x["nguon_nhan"] == "trong_tai" for x in u)}
    (DG / "edge_eval.json").write_text(json.dumps(kq, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return kq


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    buoc = sys.argv[1] if len(sys.argv) > 1 else ""
    if buoc == "kappa":
        buoc_kappa()
    elif buoc == "chot":
        buoc_chot()
    else:
        sys.exit("Dung: python scripts/r5_tinh.py kappa | chot")
