# -*- coding: utf-8 -*-
"""ch19_danh_gia.py - Bang 19.2 tren DEV tu file finetune/ket_qua/ch19/sinh_<ten>.jsonl (ch19_sinh_dev.py).

"Truoc" = ban nhap dau tien cua LLM, cham bang check() (= he KHONG kiem tra).
"Sau"   = cau tra loi cuoi sau chinh sach 19.4 (sinh lai 1 lan, roi du phong trich nguyen van).
Bao cao rieng tung loai loi; tach loi do kiem tra BANG DO THI (E1, E3) va cac kiem tra khac (muc 19.5).
"Dat kiem tra" KHONG co nghia la dung (muc 19.3): kem do chinh xac / do phu trich dan so voi dap an.

Chay: python finetune/ch19_danh_gia.py sinh_ollama_qwen3.5_4b [sinh_khac ...] [--lap sinh_lap]
-> finetune/ket_qua/ch19/danh_gia_<ten>.{json,md}
"""
import argparse
import json
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from citation_check import citation_prf  # noqa: E402

K = ROOT / "finetune" / "ket_qua" / "ch19"
LOI = ("E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8")
CANH = ("W1", "W2", "W3", "W4")
DO_THI = ("E1", "E3")


def doc(ten):
    return [json.loads(x) for x in open(K / f"{ten}.jsonl", encoding="utf-8") if x.strip()]


def pct(a, b):
    return f"{a}/{b} ({100 * a / b:.0f}%)" if b else "—"


def tom_tat(R):
    n = len(R)
    co = [r for r in R if r["gold"]]
    npv = [r for r in R if r["type"] == "ngoai_pham_vi"]
    khac = [r for r in R if r["type"] != "ngoai_pham_vi"]

    def loai(ck):
        return {e[0] for e in ck["loi"]}

    def warn(ck):
        return {w[0] for w in ck["canh_bao"]}

    T = {"so_cau": n, "so_cau_co_can_cu": len(co)}
    for ten, ck in (("truoc", lambda r: r["first"]["check"]), ("sau", lambda r: r["check"])):
        T[ten] = {"co_loi_E1_E4": sum(bool(loai(ck(r)) & set(LOI[:4])) for r in R),
                  "co_loi_bat_ky": sum(bool(loai(ck(r))) for r in R),
                  "co_loi_do_thi": sum(bool(loai(ck(r)) & set(DO_THI)) for r in R),
                  **{e: sum(e in loai(ck(r)) for r in R) for e in LOI},
                  **{w: sum(w in warn(ck(r)) for r in R) for w in CANH}}
    tu_choi = lambda r: r["trang_thai"] == "tu_choi"
    tu_choi_1 = lambda r: r["first"]["check"].get("tu_choi", False)
    T["chinh_sach"] = {"dat_ngay_lan_1": sum(r["tries"] == 1 and not r["fallback"] for r in R),
                       "sinh_lai": sum(r["tries"] == 2 for r in R),
                       "sinh_lai_thanh_cong": sum(r["tries"] == 2 and not r["fallback"] for r in R),
                       "du_phong": sum(r["fallback"] for r in R),
                       "trang_thai": {k: sum(r["trang_thai"] == k for r in R) for k in ("tra_loi", "du_phong", "tu_choi")}}
    T["tu_choi"] = {"dung_ngoai_pham_vi": sum(tu_choi(r) for r in npv), "so_ngoai_pham_vi": len(npv),
                    "nham_trong_pham_vi": sum(tu_choi(r) for r in khac), "so_trong_pham_vi": len(khac),
                    "lan_1_dung_ngoai_pham_vi": sum(tu_choi_1(r) for r in npv),
                    "lan_1_nham_trong_pham_vi": sum(tu_choi_1(r) for r in khac)}
    T["tu_choi_mot_phan"] = {"truoc": sum(bool(r["first"]["check"].get("tu_choi_mot_phan")) for r in R),
                             "sau": sum(bool(r["check"].get("tu_choi_mot_phan")) for r in R)}
    for ten, cited in (("truoc", lambda r: r["first"]["check"]["trich_dan"]), ("sau", lambda r: r["check"]["trich_dan"])):
        pr = [citation_prf(cited(r), r["gold"]) for r in co]
        T[f"trich_dan_{ten}"] = {"P": st.mean(p for p, _ in pr), "R": st.mean(x for _, x in pr),
                                 "so_cau_khong_trich": sum(not cited(r) for r in co)}
    T["token_vao_tb"] = st.mean(r["usage"]["in_tok"] for r in R)
    T["token_ra_tb"] = st.mean(r["usage"]["out_tok"] for r in R)
    T["giay_tb"] = st.mean(r["ms"]["total"] for r in R) / 1000
    T["model"] = sorted({r["model"] for r in R})
    T["prompt_version"] = sorted({r["prompt_version"] for r in R})
    return T


def md_bang(ten, T):
    n = T["so_cau"]
    t, s, c = T["truoc"], T["sau"], T["chinh_sach"]
    L = [f"# Bảng 19.2 – Lỗi trích dẫn trên DEV ({ten})", "",
         f"Mô hình {', '.join(T['model'])}; prompt {', '.join(T['prompt_version'])}; {n} câu dev. "
         "Sinh bởi `finetune/ch19_danh_gia.py`. Chỉ dev, đã được nhìn khi soạn prompt → lạc quan; RQ3 lấy từ test ở Chương 21.", "",
         "| Chỉ số | Trước kiểm tra (bản nháp 1) | Sau chính sách 19.4 |", "|---|---|---|",
         f"| Câu có lỗi E1–E4 | {pct(t['co_loi_E1_E4'], n)} | {pct(s['co_loi_E1_E4'], n)} |",
         f"| Câu có lỗi bất kỳ (E1–E8) | {pct(t['co_loi_bat_ky'], n)} | {pct(s['co_loi_bat_ky'], n)} |",
         f"| Câu có lỗi bắt bằng đồ thị (E1, E3) | {pct(t['co_loi_do_thi'], n)} | {pct(s['co_loi_do_thi'], n)} |"]
    ten_loi = {"E1": "mã không tồn tại", "E2": "mã ngoài ngữ cảnh", "E3": "văn bản hết hiệu lực", "E4": "con số sai",
               "E5": "phủ định lệch", "E6": "nội dung không có trong đoạn", "E7": "chủ thể sai", "E8": "chế tài không có trong đoạn (mới)",
               "W1": "câu không trích dẫn", "W2": "hỗ trợ từ vựng thấp", "W3": "bỏ ngoại lệ", "W4": "câu từ chối tự viết (mới)"}
    for e in LOI + CANH:
        L.append(f"| {e} {ten_loi[e]} | {pct(t[e], n)} | {pct(s[e], n)} |")
    ct, cs = T["trich_dan_truoc"], T["trich_dan_sau"]
    tc = T["tu_choi"]
    L += ["", "| Chính sách 19.4 | Số câu |", "|---|---|",
          f"| Đạt ngay lần 1 | {pct(c['dat_ngay_lan_1'], n)} |", f"| Phải sinh lại | {pct(c['sinh_lai'], n)} |",
          f"| Sinh lại thì đạt | {c['sinh_lai_thanh_cong']}/{c['sinh_lai']} |", f"| Dùng dự phòng (trích nguyên văn) | {pct(c['du_phong'], n)} |",
          f"| Trạng thái cuối: trả lời / dự phòng / từ chối | {c['trang_thai']['tra_loi']} / {c['trang_thai']['du_phong']} / {c['trang_thai']['tu_choi']} |",
          f"| Trả lời một phần + câu từ chối (vẫn được kiểm tra), trước / sau | {T['tu_choi_mot_phan']['truoc']} / {T['tu_choi_mot_phan']['sau']} |",
          "", "| So với đáp án (câu có căn cứ) | Trước | Sau |", "|---|---|---|",
          f"| Độ chính xác trích dẫn | {ct['P']:.3f} | {cs['P']:.3f} |", f"| Độ phủ trích dẫn | {ct['R']:.3f} | {cs['R']:.3f} |",
          f"| Câu không trích mã nào | {ct['so_cau_khong_trich']} | {cs['so_cau_khong_trich']} |",
          "", f"Từ chối đúng (ngoài phạm vi): {tc['dung_ngoai_pham_vi']}/{tc['so_ngoai_pham_vi']}; "
          f"từ chối nhầm (trong phạm vi): {tc['nham_trong_pham_vi']}/{tc['so_trong_pham_vi']}. "
          f"Dev chỉ có {tc['so_ngoai_pham_vi']} câu ngoài phạm vi nên tỉ lệ từ chối đúng chưa có ý nghĩa thống kê.",
          f"Token trung bình mỗi câu (cộng mọi lần gọi): vào {T['token_vao_tb']:.0f}, ra {T['token_ra_tb']:.0f}; "
          f"thời gian trung bình {T['giay_tb']:.1f} s/câu."]
    if "lap" in T:
        L += ["", f"Lặp lại (cùng mô hình, temperature 0): {T['lap']['giong']}/{T['lap']['so_cau']} câu có bản nháp 1 giống hệt."]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ten", nargs="+")
    ap.add_argument("--lap", help="file chay lap cua ten[0] (mot phan cau) de do do on dinh")
    a = ap.parse_args()
    for ten in a.ten:
        R = doc(ten)
        T = tom_tat(R)
        if a.lap and ten == a.ten[0]:
            L = {r["qid"]: r for r in doc(a.lap)}
            g = {r["qid"]: r for r in R}
            T["lap"] = {"so_cau": len(L), "giong": sum(L[q]["first"]["answer"] == g[q]["first"]["answer"] for q in L if q in g),
                        "khac": sorted(q for q in L if q in g and L[q]["first"]["answer"] != g[q]["first"]["answer"])}
        ra = ten.replace("sinh_", "danh_gia_")
        (K / f"{ra}.json").write_text(json.dumps(T, ensure_ascii=False, indent=1), encoding="utf-8")
        m = md_bang(ten, T)
        (K / f"{ra}.md").write_text(m, encoding="utf-8")
        print(m)


if __name__ == "__main__":
    main()
