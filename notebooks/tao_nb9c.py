# -*- coding: utf-8 -*-
"""Tao notebooks/nb9c_ngu_canh_v2.ipynb tu nb9_ch19_qwen.ipynb (giu nguyen cach cai Ollama, tham so, keep_alive 0).
NB9c: chay lai Ch.19 DEV voi answer_gen.NGU_CANH_VERSION v2 (25/10/2026), Qwen3.5-4B, prompt v2. Khong chay test."""
import copy, json
from pathlib import Path
D = Path(__file__).resolve().parent
nb = json.load(open(D / "nb9_ch19_qwen.ipynb", encoding="utf-8"))
md = lambda s: {"cell_type": "markdown", "metadata": {}, "source": s}
code = lambda s: {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s}
A = "".join(nb["cells"][2]["source"])
A = A.replace("""assert 'ban 6' in ban and""", """assert 'ban 7' in ban and 'NGU_CANH_VERSION = "v2"' in open('src/answer_gen.py', encoding='utf-8').read() and""")
A = A.replace("(ban 6, 20/10/2026)", "(ban 7, 25/10/2026)")
B = "".join(nb["cells"][3]["source"])
B = B.replace("ollama pull qwen3.5:4b > /dev/null 2>&1; ollama pull qwen3.5:2b > /dev/null 2>&1; ollama list",
              "ollama pull qwen3.5:4b > /dev/null 2>&1; ollama list")
B = B.replace("moi_truong_v2_v1.txt", "moi_truong_nb9c.txt").replace("ket_qua_nb9_v2_v1.zip", "ket_qua_nb9c_ngu_canh_v2.zip")
B = B.replace("zip -qr /kaggle/working/ket_qua_nb9c_ngu_canh_v2.zip finetune/ket_qua/ch19",
              "zip -qr /kaggle/working/ket_qua_nb9c_ngu_canh_v2.zip finetune/ket_qua/ch19 -x \"finetune/ket_qua/ch19/sinh_v1*\" \"finetune/ket_qua/ch19/sinh_v2_qwen2b*\"")
cells = [
    md("# NB9c – Chương 19: chạy lại DEV với ngữ cảnh v2 (25/10/2026)\n\n"
       "Cài đặt: **Accelerator GPU T4**, **Internet On**. **Add Input**: dataset `legal-graphrag-nb9c` (từ `kaggle_nb9c.zip`). "
       "Chạy bằng **Save Version → Save & Run All** (khoảng 15–25 phút).\n\n"
       "Thay đổi duy nhất so với NB9 bản 6 (20/10): `answer_gen.NGU_CANH_VERSION = \"v2\"` – đoạn luật chỉ có câu dẫn (\"…sau đây:\") "
       "được kèm các điểm/khoản con khi đưa cho Qwen; trích nguyên văn giữ câu dẫn của khoản cha. Prompt hệ thống v2, mô hình, "
       "tham số, truy hồi và đồ thị **không đổi**. Quy tắc quyết định ghi trước: `docs/ch19/bien_ban_ngu_canh_v2.md`. "
       "**Không có ô nào chạy test.**"),
    copy.deepcopy(nb["cells"][1]),
    code(A), code(B),
    copy.deepcopy(nb["cells"][4]), copy.deepcopy(nb["cells"][5]),
    md("## C – Prompt v2 + ngữ cảnh v2, Qwen3.5-4B, 50 câu dev"),
    code("chay('python finetune/ch19_sinh_dev.py --prompt v2 --ngu_canh v2 --trich v2 --model ollama:qwen3.5:4b --ra v2nc_qwen4b', "
         "'log_nb9c.txt', 50, 'sinh_v2nc_qwen4b.jsonl')"),
    md("## D – Chạy lặp 10 câu đầu (độ ổn định)"),
    code("import json\nq10 = [json.loads(x)['qid'] for x in open('data/qa/qa_dev.jsonl', encoding='utf-8')][:10]\n"
         "chay('python finetune/ch19_sinh_dev.py --prompt v2 --ngu_canh v2 --trich v2 --model ollama:qwen3.5:4b --ra v2nc_qwen4b_lap --qid ' + ' '.join(q10), "
         "'log_nb9c.txt', 10, 'sinh_v2nc_qwen4b_lap.jsonl')"),
    md("## E – Bảng 19.2: ngữ cảnh v2 (mới) và v1 (NB9 20/10, có sẵn trong dataset)"),
    code("chay('python finetune/ch19_danh_gia.py sinh_v2nc_qwen4b --lap sinh_v2nc_qwen4b_lap', 'log_nb9c.txt')\n"
         "chay('python finetune/ch19_danh_gia.py sinh_v2_qwen4b', 'log_nb9c.txt')"),
    md("## F – Nén kết quả: `ket_qua_nb9c_ngu_canh_v2.zip` (tải ở tab Output, gửi Claude)"),
    code("nen()\n!ls -la /kaggle/working/ket_qua_nb9c_ngu_canh_v2.zip; wc -l finetune/ket_qua/ch19/sinh_v2nc*.jsonl"),
]
nb["cells"] = cells
for c in nb["cells"]:
    if c["cell_type"] == "code":
        c["outputs"], c["execution_count"] = [], None
json.dump(nb, open(D / "nb9c_ngu_canh_v2.ipynb", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
