# -*- coding: utf-8 -*-
"""ch19_on_dinh.py - Kiem tra do on dinh cua Qwen qua Ollama (Chuong 19, CHI DEV), truoc khi chay lai NB9.

Ly do: NB9 19/10/2026 (CPU) cho thay cung prompt, temperature 0, seed 42 nhung ban nhap lan 1 khac nhau 9/10 cau
(3/10 doi ca trang thai tra_loi <-> tu_choi). Log Ollama co dung lai bo nho dem prompt giua cac cau.
Gia thuyet (chua kiem chung): bo nho dem prompt lam ket qua phu thuoc thu tu cau hoi.

Cach do: 10 cau dev dau, moi che do chay 2 luot (luot 2 di THU TU NGUOC de lich su bo nho dem khac luot 1):
  mac_dinh   : nhu NB9
  khong_dem  : OLLAMA_REQ_KEEP_ALIVE=0 (go mo hinh sau moi lan goi -> khong dung bo nho dem)
Chi goi LLM 1 lan/cau (ban nhap 1), khong kiem tra trich dan, khong sinh lai.
Chay: python finetune/ch19_on_dinh.py --model ollama:qwen3.5:4b -> finetune/ket_qua/ch19/on_dinh.{json,md}"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "finetune"))
from answer_gen import build_prompt  # noqa: E402
from ch18_graphrag_dev import he_thong  # noqa: E402
from llm_backends import call  # noqa: E402

OUT = ROOT / "finetune" / "ket_qua" / "ch19"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--n", type=int, default=10)
    a = ap.parse_args()
    he, qa = he_thong()
    qs = qa[:a.n]
    prompts = {}
    for q in qs:
        info, _, ctx = he.retrieve(q["question"], q["as_of"])
        prompts[q["qid"]] = build_prompt(info["text_norm"], ctx, info["as_of"])
    kq = {}
    for che_do, ka in (("mac_dinh", None), ("khong_dem", "0")):
        if ka is None:
            os.environ.pop("OLLAMA_REQ_KEEP_ALIVE", None)
        else:
            os.environ["OLLAMA_REQ_KEEP_ALIVE"] = ka
        kq[che_do] = {}
        for luot, thu_tu in ((1, qs), (2, list(reversed(qs)))):
            t0 = time.time()
            for q in thu_tu:
                r = call(a.model, *prompts[q["qid"]], 600)
                kq[che_do].setdefault(q["qid"], {})[luot] = {"text": r["text"], "ms": r["ms"], "tham_so": r["tham_so"]}
                print(f"{che_do} luot {luot} {q['qid']} {r['ms'] / 1000:.1f}s {r['text'][:60]!r}", flush=True)
            print(f"== {che_do} luot {luot}: {time.time() - t0:.0f} s", flush=True)
    tom = {cd: {"giong": sum(v[1]["text"] == v[2]["text"] for v in kq[cd].values()), "n": len(kq[cd]),
                "tu_choi_doi": sum(("Không tìm thấy căn cứ" in v[1]["text"]) != ("Không tìm thấy căn cứ" in v[2]["text"])
                                   for v in kq[cd].values()),
                "giay_tb": sum(x["ms"] for v in kq[cd].values() for x in v.values()) / 1000 / (2 * len(kq[cd]))}
           for cd in kq}
    (OUT / "on_dinh.json").write_text(json.dumps({"model": a.model, "tom_tat": tom, "chi_tiet": kq}, ensure_ascii=False,
                                                 indent=1), encoding="utf-8")
    md = [f"# Độ ổn định của {a.model} (temperature 0, seed 42) – {a.n} câu dev, mỗi chế độ 2 lượt (lượt 2 thứ tự ngược)", "",
          "| Chế độ | Bản nháp giống hệt giữa 2 lượt | Đổi trả lời ↔ từ chối | Giây/lần gọi (TB) |", "|---|---|---|---|"]
    for cd, x in tom.items():
        md.append(f"| {cd} | {x['giong']}/{x['n']} | {x['tu_choi_doi']} | {x['giay_tb']:.1f} |")
    (OUT / "on_dinh.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
