# -*- coding: utf-8 -*-
"""Tao notebooks/nb10_ch21_test.ipynb - Chuong 21: chay TAP TEST MOT LAN tren Kaggle (GPU T4).
Input: dataset legal-graphrag-nb10 (tu scripts/tao_goi_nb10.py) + output notebook2 Version 1 (mo hinh F1-D2-s42 ban V2)."""
import json
from pathlib import Path
D = Path(__file__).resolve().parent
nb9 = json.load(open(D / "nb9_ch19_qwen.ipynb", encoding="utf-8"))
md = lambda s: {"cell_type": "markdown", "metadata": {}, "source": s}
code = lambda s: {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s}

A = r'''# A. Chep code + du lieu, tim mo hinh V2, cai thu vien, cai Ollama
import glob, os, shutil, subprocess, time, json
src = glob.glob('/kaggle/input/**/legal-graphrag/BAN_NB10.txt', recursive=True)
assert src, 'Chua Add Input dataset legal-graphrag-nb10 (tu kaggle_nb10.zip)'
if not os.path.exists('/kaggle/working/legal-graphrag'):
    shutil.copytree(src[0].rsplit('/', 1)[0], '/kaggle/working/legal-graphrag')
os.chdir('/kaggle/working/legal-graphrag')
print(open('BAN_NB10.txt', encoding='utf-8').read())
assert os.path.exists('data/qa/qa_test.jsonl') and os.path.exists('docs/ch21/ma_bam_chot.txt') and os.path.exists('docs/ch21/mau_cham_nguoi.txt')
assert any(d.startswith('DA DUYET:') for d in open('docs/ch21/ke_hoach.md', encoding='utf-8').read().splitlines()), 'Ke hoach chua duyet'
# Mo hinh: chi nhan ban V2 (10/10/2026) theo train_log
ung = []
for p in glob.glob('/kaggle/input/**/F1-D2-s42/train_log.json', recursive=True):
    t = json.load(open(p))
    ung.append((p, t.get('phut'), t['dev']['dev_cosine_mrr@10']))
print(ung)
v2 = [p for p, ph, m in ung if ph == 6.0 and m == 0.5329019579648675]
assert len(v2) >= 1, 'KHONG THAY mo hinh F1-D2-s42 ban V2 (phut 6.0, MRR 0.5329019579648675). Add Input: output notebook2 Version 1'
if not os.path.exists('finetune/models/F1-D2-s42'):
    shutil.copytree(v2[0].rsplit('/', 1)[0], 'finetune/models/F1-D2-s42')
!pip install -q pyvi==0.1.1 rank-bm25==0.2.2 pyyaml faiss-cpu==1.15.1 sentence-transformers==5.7.0 transformers==5.16.1
!apt-get -qq install -y zstd > /dev/null 2>&1; curl -fsSL https://ollama.com/install.sh | sh > /tmp/ollama_install.log 2>&1; tail -2 /tmp/ollama_install.log
!ollama --version
assert shutil.which('nvidia-smi'), 'CHUA BAT GPU!'
'''
B = "".join(nb9["cells"][3]["source"])
B = B.replace("ollama pull qwen3.5:4b > /dev/null 2>&1; ollama pull qwen3.5:2b > /dev/null 2>&1; ollama list",
              "ollama pull qwen3.5:4b > /dev/null 2>&1; ollama list")
B = B.replace("finetune/ket_qua/ch19/moi_truong_v2_v1.txt", "data/runs/moi_truong_nb10.txt").replace("os.makedirs('finetune/ket_qua/ch19', exist_ok=True)", "os.makedirs('data/runs', exist_ok=True)")
B = B.split("def nen():")[0] + r'''ds = subprocess.run(['ollama', 'list'], capture_output=True, text=True).stdout
assert 'd8b0f5e9760c' in ds, 'Qwen3.5-4B KHAC digest d8b0f5e9760c da dung o Ch.19'

def nen():
    os.system('cp /kaggle/working/ollama_serve.log data/runs/ 2>/dev/null; rm -f /kaggle/working/ket_qua_nb10_test.zip; '
              'zip -qr /kaggle/working/ket_qua_nb10_test.zip data/runs docs/ch21 finetune/ket_qua/ch20 data/index/M2-e5/kiem_dev.json data/index/M2-e5/meta.json')

def chay(lenh):
    with open('data/runs/log_nb10.txt', 'a', encoding='utf-8') as f:
        p = subprocess.Popen(lenh, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for dong in p.stdout:
            print(dong, end=''); f.write(dong); f.flush()
    if p.wait() != 0:
        nen()
        raise RuntimeError(f'LOI: {lenh} (da nen ket_qua_nb10_test.zip)')
'''
C = r'''# C. Kiem tra truoc khi cham vao test: ma bam + truy hoi PhoBERT that tren DEV giong Ch.19
chay('python scripts/ma_bam_chot.py --kiem')
chay('python finetune/ch20_kiem_tra_ai.py truy_hoi')
kq = json.load(open(sorted(glob.glob('finetune/ket_qua/ch20/truy_hoi_*.json'))[-1]))
print('vector top10 giong NB5:', kq['vector_top10_giong_NB5'], '| ngu canh giong Ch19:', kq['ngu_canh_giong_Ch19'])
assert int(kq['ngu_canh_giong_Ch19'].split('/')[0]) >= NGUONG_NGU_CANH, 'Truy hoi tren Kaggle KHAC Ch.19 -> DUNG, gui ket qua cho Claude, KHONG chay test'
'''
cells = [
    md("# NB10 – Chương 21: chạy TẬP TEST một lần\n\n"
       "Cài đặt: **GPU T4**, **Internet On**. **Add Input**: (1) dataset `legal-graphrag-nb10` (từ `kaggle_nb10.zip`); "
       "(2) **output của notebook2 Version 1** (chứa `F1-D2-s42` bản V2 ngày 10/10). Chạy bằng **Save Version → Save & Run All**.\n\n"
       "Kế hoạch đã duyệt: `docs/ch21/ke_hoach.md`. Notebook DỪNG trước khi chạm vào test nếu: kế hoạch chưa duyệt, mã băm khác bản chốt, "
       "không thấy mô hình V2, Qwen khác digest, hoặc truy hồi trên dev khác Ch.19.\n\n"
       "**Chỉ chạy notebook này MỘT lần.** Sự cố kỹ thuật giữa chừng: xem mục 6 của kế hoạch."),
    code("# Cau hinh - PHAI KHOP docs/ch21/ke_hoach.md muc 3\nHE = ['P', 'B1', 'B1v', 'A1', 'A2', 'A3', 'B0']   # 7 he da chot (ke hoach muc 3)\nNGUONG_NGU_CANH = 49      # muc 6 cua ke hoach"),
    code("!nvidia-smi"),
    code(A), code(B),
    md("## C – Kiểm tra trước khi chạy test"), code(C),
    md("## D – Nạp lại mô hình mỗi lần gọi (như Ch.19)"),
    code("os.environ['OLLAMA_REQ_KEEP_ALIVE'] = '0'\nprint('OLLAMA_REQ_KEEP_ALIVE =', os.environ['OLLAMA_REQ_KEEP_ALIVE'])"),
    md("## D2 – Chỉ mục M2 cho hệ A2 (mã hóa 4.056 đoạn bằng multilingual-e5-base; DỪNG nếu R@5 dev khác Ch.13 quá 1/48)"),
    code("if 'A2' in HE:\n    chay('python finetune/ch21_chay.py --chuan_bi_m2')\n    print(open('data/index/M2-e5/kiem_dev.json', encoding='utf-8').read())"),
    md("## E – Chạy TEST (một lần)"),
    code("chay('python finetune/ch21_chay.py --tap test --ke_hoach docs/ch21/ke_hoach.md --he ' + ' '.join(HE))"),
    md("## F – Bảng kết quả + phiếu chấm người (ẩn danh)"),
    code("chay('python finetune/ch21_thong_ke.py --tap test --he ' + ' '.join(HE))\n"
         "chay('python finetune/ch21_phieu_cham.py --tap test --he P B1 --mau docs/ch21/mau_cham_nguoi.txt --out docs/ch21/phieu_cham.xlsx')"),
    md("## E2 – Bộ đánh giá bổ sung (88 câu AI luật VN) – chỉ chạy nếu gói có `data/qa_bo_sung/qa_moi.jsonl`\n\n"
       "Giữ kín như test, chạy MỘT lần (`BO_SUNG_DA_CHAY_<hệ>.json`). `ch21_chay.py` tự DỪNG nếu file không nằm trong mã băm chốt "
       "hoặc còn câu chưa được người duyệt. Hệ chạy phải khớp mục 'Đánh giá bổ sung' của kế hoạch."),
    code("HE_BO_SUNG = ['P', 'B1']   # PHAI KHOP ke hoach muc 'Danh gia bo sung'\n"
         "if os.path.exists('data/qa_bo_sung/qa_moi.jsonl'):\n"
         "    chay('python finetune/ch21_chay.py --tap bo_sung --ke_hoach docs/ch21/ke_hoach.md --he ' + ' '.join(HE_BO_SUNG))\n"
         "    chay('python finetune/ch21_thong_ke.py --tap bo_sung --he ' + ' '.join(HE_BO_SUNG))\n"
         "else:\n"
         "    print('Khong co bo bo sung trong goi -> bo qua')"),
    md("## G – Nén: `ket_qua_nb10_test.zip` (tab Output). Gửi `phieu_cham.xlsx` cho người chấm; `phieu_cham_khoa.json` giữ riêng."),
    code("nen()\n!ls -la /kaggle/working/ket_qua_nb10_test.zip; wc -l data/runs/e2e_*.jsonl"),
]
nb = dict(nb9)
nb["cells"] = cells
json.dump(nb, open(D / "nb10_ch21_test.ipynb", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
