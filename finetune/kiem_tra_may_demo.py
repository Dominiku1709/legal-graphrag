# -*- coding: utf-8 -*-
"""kiem_tra_may_demo.py - Chuong 20: kiem tra may demo cua nhom (Windows 11, RTX 4050 Laptop 6 GB) truoc khi lam giao dien.

Chay DUNG duong ong Ch.19 da chot (finetune/ch19_sinh_dev.py, prompt v2, qwen3.5:4b, temperature 0, seed 42, num_ctx 8192,
keep_alive 0 nhu NB9) tren mot so cau DEV, roi:
  1. ghi moi truong: Windows/Python, GPU + driver, phien ban Ollama, ID mo hinh (phai la d8b0f5e9760c nhu Kaggle);
  2. do VRAM cao nhat trong luc chay (nvidia-smi, 0,5 giay/lan) va mo hinh co nam 100% tren GPU khong (ollama ps);
  3. so voi ket qua Kaggle (finetune/ket_qua/ch19/sinh_v2_qwen4b.jsonl):
       - ngu canh (danh sach ma doan luat) giong het?  (kiem tra truy hoi + GraphRAG tren Windows nhu Kaggle; so MA thay
         vi prompt vi tu 25/10/2026 answer_gen.NGU_CANH_VERSION v2 doi cach trinh bay doan luat trong prompt)
       - ban nhap / ban cuoi giong het?  (khac GPU nen co the lech vai cau - chi ghi nhan, khong sua gi)
       - trang thai (tra loi / tu choi / du phong) giong?
  4. thoi gian moi cau.

CHI DEV. Khong doc qa_test. Ket qua chi dung de biet may demo co du khong - KHONG thay ket qua Ch.19 / Ch.21.

Chay (trong thu muc legal-graphrag, Ollama dang mo):
  python finetune/kiem_tra_may_demo.py            # 10 cau dau cua dev (~3-5 phut)
  python finetune/kiem_tra_may_demo.py --tat_ca   # ca 50 cau dev (~10-15 phut)
-> finetune/ket_qua/ch20/may_demo/bao_cao_<thoi gian>.json + .txt
"""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL = "qwen3.5:4b"
ID_CHOT = "d8b0f5e9760c"            # digest tren Kaggle (moi_truong_v2_v1.txt)
OLLAMA_CHOT = "0.40.6"              # phien ban Ollama tren Kaggle
KAGGLE = ROOT / "finetune" / "ket_qua" / "ch19" / "sinh_v2_qwen4b.jsonl"
OUT = ROOT / "finetune" / "ket_qua" / "ch20" / "may_demo"


def lenh(args, timeout=30):
    """Chi lay stdout. Ollama 0.40.9 tren Windows in them dong 'ERROR ... mlx_compile_cache_new_' ra stderr (23/10) -
    bo qua stderr, tru khi stdout rong."""
    try:
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return r.stdout.strip() or r.stderr.strip()
    except Exception as e:  # noqa: BLE001
        return f"LOI: {e}"


def moi_truong():
    mt = {"he_dieu_hanh": platform.platform(), "python": platform.python_version()}
    if shutil.which("nvidia-smi"):
        mt["gpu"] = lenh(["nvidia-smi", "--query-gpu=name,driver_version,memory.total,memory.used", "--format=csv,noheader"])
    else:
        mt["gpu"] = "KHONG THAY nvidia-smi (chua cai driver NVIDIA?)"
    mt["ollama_version"] = lenh(["ollama", "--version"]) if shutil.which("ollama") else "KHONG THAY ollama"
    mt["ollama_list"] = lenh(["ollama", "list"]) if shutil.which("ollama") else ""
    return mt


def vram_dang_dung():
    s = lenh(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], timeout=10)
    try:
        return int(s.splitlines()[0].strip())
    except Exception:  # noqa: BLE001
        return None


class TheoDoi(threading.Thread):
    """Lay VRAM moi 0,5 giay va 'ollama ps' moi 2 giay trong luc chay."""

    def __init__(self):
        super().__init__(daemon=True)
        self.dung = threading.Event()
        self.vram = []
        self.ps = set()

    def run(self):
        i = 0
        while not self.dung.is_set():
            v = vram_dang_dung()
            if v is not None:
                self.vram.append(v)
            if i % 4 == 0:
                for d in lenh(["ollama", "ps"], timeout=10).splitlines()[1:]:
                    if MODEL in d:
                        self.ps.add(" ".join(d.split()[2:-1]) if len(d.split()) > 4 else d)   # cot SIZE + PROCESSOR
            i += 1
            time.sleep(0.5)


def doc(p):
    return {json.loads(x)["qid"]: json.loads(x) for x in open(p, encoding="utf-8")}


VRAM_CAN = 4200                     # MiB can trong de qwen3.5:4b nam tron tren GPU (uoc tinh tu log Kaggle, xem Ch.20)


def kiem_thu_vien():
    thieu = []
    for m in ("rank_bm25", "pyvi", "networkx", "numpy", "yaml"):
        try:
            __import__(m)
        except ImportError:
            thieu.append(m)
    if thieu:
        sys.exit(f"Dung: Python dang chay ({sys.executable}) thieu thu vien {thieu}.\n"
                 f"Chay: \"{sys.executable}\" -m pip install -r requirements.txt  roi chay lai.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tat_ca", action="store_true", help="chay ca 50 cau dev (mac dinh 10 cau dau)")
    ap.add_argument("--bo_qua_vram", action="store_true", help="van chay du VRAM trong it (chi de thu)")
    a = ap.parse_args()
    kiem_thu_vien()
    OUT.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%d_%H%M%S")

    mt = moi_truong()
    print(json.dumps(mt, ensure_ascii=False, indent=1))
    canh_bao = []
    if "KHONG THAY" in mt["gpu"]:
        sys.exit("Dung: khong thay GPU NVIDIA. Cai driver NVIDIA moi nhat roi chay lai.")
    if "KHONG THAY" in mt["ollama_version"]:
        sys.exit("Dung: chua cai Ollama hoac chua co trong PATH.")
    if OLLAMA_CHOT not in mt["ollama_version"]:
        canh_bao.append(f"Ollama khac phien ban Kaggle ({OLLAMA_CHOT}) -> cau tra loi de lech hon")
    dong = [d for d in mt["ollama_list"].splitlines() if d.split() and d.split()[0] == MODEL]
    if not dong:
        sys.exit(f"Dung: chua tai mo hinh. Chay: ollama pull {MODEL}")
    if ID_CHOT not in dong[0]:
        canh_bao.append(f"ID mo hinh {dong[0].split()[1]} KHAC ban da chot {ID_CHOT} -> khong phai cung mo hinh voi Kaggle")

    da_dung = vram_dang_dung()
    try:
        tong = int(mt["gpu"].split(",")[2].strip().split()[0])
    except Exception:  # noqa: BLE001
        tong = None
    if da_dung is not None and tong and tong - da_dung < VRAM_CAN:
        print(f"\nVRAM DANG BI CHIEM: {da_dung}/{tong} MiB, con trong {tong - da_dung} MiB (can khoang {VRAM_CAN} MiB).")
        print("Mo hinh Ollama dang nap (ollama ps):\n" + lenh(["ollama", "ps"]))
        print("Chuong trinh dung GPU (nvidia-smi):\n" + lenh(["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory",
                                                              "--format=csv,noheader"]))
        if not a.bo_qua_vram:
            sys.exit("Dung: giai phong VRAM truoc (ollama stop <ten mo hinh>, dong app nang GPU), roi chay lai.")

    kaggle = doc(KAGGLE)
    qids = [json.loads(x)["qid"] for x in open(ROOT / "data" / "qa" / "qa_dev.jsonl", encoding="utf-8")]
    qids = qids if a.tat_ca else qids[:10]

    env = {**os.environ, "LLM_SEED": "42", "OLLAMA_NUM_CTX": "8192", "OLLAMA_REQ_KEEP_ALIVE": "0",
           "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    ten = f"may_demo_{ts}"
    vram_truoc = vram_dang_dung()
    td = TheoDoi()
    td.start()
    t0 = time.time()
    p = subprocess.run([sys.executable, str(ROOT / "finetune" / "ch19_sinh_dev.py"), "--prompt", "v2",
                        "--model", f"ollama:{MODEL}", "--ra", ten, "--qid", *qids], env=env, cwd=ROOT)
    td.dung.set()
    td.join()
    if p.returncode != 0:
        sys.exit(f"ch19_sinh_dev.py loi (ma {p.returncode}) - chup man hinh loi gui lai")

    sinh = ROOT / "finetune" / "ket_qua" / "ch19" / f"sinh_{ten}.jsonl"
    may = doc(sinh)
    so = {"prompt_giong": 0, "nhap_giong": 0, "cuoi_giong": 0, "trang_thai_giong": 0}
    chi_tiet, ms = [], []
    for q in qids:
        m, k = may[q], kaggle[q]
        d = {"qid": q,
             "prompt_giong": [c["id"] for c in m["context"]] == [c["id"] for c in k["context"]],
             "nhap_giong": m["first"]["answer"] == k["first"]["answer"] if isinstance(m["first"], dict) and "answer" in m["first"] else m["first"] == k["first"],
             "cuoi_giong": m["final_answer"] == k["final_answer"],
             "trang_thai_giong": m["trang_thai"] == k["trang_thai"],
             "trang_thai": m["trang_thai"], "trang_thai_kaggle": k["trang_thai"],
             "loi_cuoi": sorted({e[0] for e in m["check"].get("loi", [])}) if isinstance(m.get("check"), dict) else None,
             "giay": round(m["ms"]["total"] / 1000, 1)}
        for x in so:
            so[x] += d[x]
        ms.append(d["giay"])
        chi_tiet.append(d)

    n = len(qids)
    vmax = max(td.vram) if td.vram else None
    tong_vram = None
    try:
        tong_vram = int(mt["gpu"].split(",")[2].strip().split()[0])
    except Exception:  # noqa: BLE001
        pass
    bc = {"thoi_gian": ts, "so_cau": n, "moi_truong": mt, "canh_bao": canh_bao,
          "vram_mib": {"truoc_khi_chay": vram_truoc, "cao_nhat": vmax, "tong": tong_vram,
                       "mo_hinh_dung_them": (vmax - vram_truoc) if (vmax and vram_truoc is not None) else None},
          "ollama_ps": sorted(td.ps),
          "giay_moi_cau": {"trung_binh": round(sum(ms) / n, 1), "cao_nhat": max(ms)},
          "giong_kaggle": {k: f"{v}/{n}" for k, v in so.items()},
          "cau_con_loi_sau_kiem_tra": [d["qid"] for d in chi_tiet if d["loi_cuoi"]],
          "tong_thoi_gian_phut": round((time.time() - t0) / 60, 1), "chi_tiet": chi_tiet, "file_sinh": sinh.name}

    ket_luan = []
    if so["prompt_giong"] < n:
        ket_luan.append("CAN XEM: ngu canh khac Kaggle o mot so cau -> truy hoi tren Windows chua giong (gui file bao cao cho Claude)")
    else:
        ket_luan.append("OK: ngu canh (truy hoi + GraphRAG) giong het Kaggle o moi cau")
    if bc["ollama_ps"] and not all("100% GPU" in x for x in bc["ollama_ps"]):
        ket_luan.append("CAN XEM: mo hinh khong nam tron tren GPU (mot phan chay CPU) -> se cham hon")
    elif bc["ollama_ps"]:
        ket_luan.append("OK: mo hinh nam 100% tren GPU")
    if vmax and tong_vram:
        ket_luan.append(f"VRAM cao nhat {vmax}/{tong_vram} MiB ({vmax / tong_vram:.0%})")
    ket_luan.append(f"Cau tra loi cuoi giong Kaggle {so['cuoi_giong']}/{n} (khac GPU nen lech vai cau la binh thuong; chi ghi nhan)")
    bc["ket_luan"] = ket_luan + canh_bao

    (OUT / f"bao_cao_{ts}.json").write_text(json.dumps(bc, ensure_ascii=False, indent=1), encoding="utf-8")
    txt = "\n".join(["KIEM TRA MAY DEMO - " + ts, *bc["ket_luan"],
                     f"Giay/cau: TB {bc['giay_moi_cau']['trung_binh']}, cao nhat {bc['giay_moi_cau']['cao_nhat']}",
                     f"Giong Kaggle: {bc['giong_kaggle']}", f"ollama ps: {bc['ollama_ps']}",
                     f"VRAM: {bc['vram_mib']}"])
    (OUT / f"bao_cao_{ts}.txt").write_text(txt, encoding="utf-8")
    print("\n" + txt)
    print(f"\nGui cho Claude 2 file: {OUT / f'bao_cao_{ts}.json'} va {sinh}")


if __name__ == "__main__":
    main()
