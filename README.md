# GraphRAG-Enhanced Fine-tuned PhoBERT for Legal QA

Nhom: Tran Hoang Phuc, Le Cao Dang Minh, Nguyen Le Hoai Bac - GVHD: Le Nhat Tung

## Cai dat nhanh
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env        # roi dien mat khau Neo4j, API key
    pytest -q                   # phai pass toan bo

## Cau truc
    data/raw       file goc (chi them, khong sua)
    data/interim   text da lam sach (sinh tu dong)
    data/corpus    documents.json, units.jsonl (dong bang theo tag corpus-vX.Y)
    data/qa        bo cau hoi-dap danh gia
    data/mini      mini corpus de kiem tra nhanh
    src            ma nguon (text_norm.py la ham chuan hoa duy nhat)
    notebooks      notebook theo chuong
    experiments    nhat ky thi nghiem (experiments.csv)
    models         checkpoint (khong commit; luu Google Drive)
    docs           san pham nop theo chuong

## Quy uoc
- Commit: [khu-vuc] mo ta ngan, vi du: [corpus] sua loi tach diem dd o ND356 Dieu 12
- Moi thi nghiem ghi 1 dong vao experiments/experiments.csv
