# -*- coding: utf-8 -*-
"""Test quy trinh duyet tap TEST (huong A) tren DU LIEU GIA (dung qa_dev lam 'test gia') - khong dung tap test that."""
import json
import subprocess
import sys
import zipfile
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable


def _goc(tmp_path, n=6):
    qa = [json.loads(x) for x in open(ROOT / "data/qa/qa_dev.jsonl", encoding="utf-8")][:n]
    for q in qa[1:]:                      # gia lap ban 12/10: cau 0 da duyet, cac cau sau chua
        q.update(status="nhap", reviewer=None, da_duyet=False)
    qa[0].update(status="nhap", da_duyet=True)
    p = tmp_path / "goc.jsonl"
    p.write_text("".join(json.dumps(q, ensure_ascii=False) + "\n" for q in qa), encoding="utf-8")
    return p, qa


def _chay(*a):
    return subprocess.run([PY, *map(str, a)], capture_output=True, text=True, cwd=ROOT)


def _phieu(tmp_path, goc, sua):
    ph = tmp_path / "phieu.xlsx"
    r = _chay("scripts/tao_phieu_duyet_test.py", "--qa", goc, "--out", ph)
    assert r.returncode == 0, r.stderr
    wb = load_workbook(ph)
    ws = wb["QA"]
    h = [c.value for c in ws[1]]
    for row in ws.iter_rows(min_row=2):
        sua(row, h)
    wb.save(ph)
    tho = tmp_path / "tho.jsonl"
    r = _chay("src/validate_qa.py", ph, "--out", tho, "--cho_phep_llm", "test gia")
    assert r.returncode == 0, r.stdout
    out = tmp_path / "duyet.jsonl"
    return _chay("scripts/so_sanh_duyet_test.py", "--goc", goc, "--phieu", ph, "--duyet", tho, "--out", out,
                 "--bao", tmp_path / "bao.json"), out


def test_duyet_du_thi_xuat_va_bo_cau_loai(tmp_path):
    goc, qa = _goc(tmp_path)
    loai = qa[2]["qid"]
    sua = qa[3]["qid"]

    def f(row, h):
        c = {k: row[h.index(k)] for k in h}
        if c["ket_luan_duyet"].value == "da_duyet_truoc":
            return
        c["nguoi_duyet"].value = "Phúc"
        if c["qid"].value == loai:
            c["ket_luan_duyet"].value, c["trang_thai"].value, c["ly_do_duyet"].value = "loai", "loai", "mo ho"
        elif c["qid"].value == sua:
            c["ket_luan_duyet"].value, c["trang_thai"].value, c["ly_do_duyet"].value = "sua", "da_duyet", "doi do kho"
            c["do_kho"].value = "kho" if c["do_kho"].value != "kho" else "de"
        else:
            c["ket_luan_duyet"].value, c["trang_thai"].value = "giu", "da_duyet"
    r, out = _phieu(tmp_path, goc, f)
    assert r.returncode == 0, r.stdout
    moi = [json.loads(x) for x in open(out, encoding="utf-8")]
    assert len(moi) == len(qa) - 1 and loai not in {q["qid"] for q in moi}
    assert all(q["da_duyet"] for q in moi)
    assert [q["question"] for q in moi] == [q["question"] for q in qa if q["qid"] != loai]
    bao = json.loads((tmp_path / "bao.json").read_text(encoding="utf-8"))
    assert bao["da_duyet_truoc"] == 1
    assert bao["loai"] == 1 and bao["sua"] == 1 and bao["ma_sua"][sua] == ["difficulty"]


def test_chan_khi_sua_cau_hoi_hoac_chua_duyet(tmp_path):
    goc, qa = _goc(tmp_path)

    def f(row, h):
        c = {k: row[h.index(k)] for k in h}
        if c["qid"].value == qa[1]["qid"]:
            c["cau_hoi"].value = c["cau_hoi"].value + " (sua)"
            c["ket_luan_duyet"].value, c["trang_thai"].value, c["nguoi_duyet"].value = "giu", "da_duyet", "Minh"
    r, out = _phieu(tmp_path, goc, f)
    assert r.returncode == 1 and not out.exists()
    assert "cau hoi bi sua" in r.stdout and "chua duyet" in r.stdout


def test_ghi_giu_nhung_doi_can_cu_bi_chan(tmp_path):
    goc, qa = _goc(tmp_path, 3)

    def f(row, h):
        c = {k: row[h.index(k)] for k in h}
        if c["ket_luan_duyet"].value == "da_duyet_truoc":
            return
        c["ket_luan_duyet"].value, c["trang_thai"].value, c["nguoi_duyet"].value = "giu", "da_duyet", "Minh"
        c["can_cu_bo_tro"].value = "L91_2025.D2.K1"
        c["tra_loi"].value = (c["tra_loi"].value or "") + " [L91_2025.D2.K1]"
    r, _ = _phieu(tmp_path, goc, f)
    assert r.returncode == 1 and "ghi 'giu' nhung da doi" in r.stdout


def test_rq1_tu_kiem_va_cham_lai(tmp_path):
    sys.path.insert(0, str(ROOT / "src"))
    from evaluate_retrieval import evaluate
    goc = [{"qid": "Q1", "gold": ["A.D1"]}, {"qid": "Q2", "gold": ["A.D2"]}, {"qid": "Q3", "gold": []}]
    run = {"Q1": ["A.D1.K1", "X"], "Q2": ["X", "Y", "A.D2"], "Q3": ["X"]}
    tb, _ = evaluate(run, goc)
    ev = {"he": {"B1": {"tb": tb}}}
    z = tmp_path / "nb3.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("finetune/ket_qua/eval_test_test.json", json.dumps(ev))
        f.writestr("data/runs/ft_test_B1.json", json.dumps(run))
    pg, pd = tmp_path / "goc.jsonl", tmp_path / "duyet.jsonl"
    pg.write_text("".join(json.dumps(q) + "\n" for q in goc), encoding="utf-8")
    pd.write_text(json.dumps({"qid": "Q1", "gold": ["A.D1"]}) + "\n", encoding="utf-8")   # Q2 bi loai
    r = _chay("scripts/rq1_cham_lai.py", "--zip", z, "--goc", pg, "--duyet", pd, "--ra", tmp_path / "rq1")
    assert r.returncode == 0, r.stdout + r.stderr
    kq = json.loads((tmp_path / "rq1.json").read_text(encoding="utf-8"))
    assert kq["he"]["B1"]["sau_duyet"]["R@1"] == 1.0 and kq["cau_bi_loai_hoac_thanh_ngoai_pham_vi"] == 1
    ev["he"]["B1"]["tb"]["R@5"] = 0.123                                       # so da luu sai -> phai dung
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("finetune/ket_qua/eval_test_test.json", json.dumps(ev))
        f.writestr("data/runs/ft_test_B1.json", json.dumps(run))
    r = _chay("scripts/rq1_cham_lai.py", "--zip", z, "--goc", pg, "--duyet", pd, "--ra", tmp_path / "rq1b")
    assert r.returncode != 0 and "LECH" in r.stdout
