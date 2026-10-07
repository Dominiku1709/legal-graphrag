#!/usr/bin/env bash
# Chay lai toan bo phan LAM THU phuong phap (BAO_CAO_PHUONG_PHAP.md) - khong can LLM, khong can GPU.
# Can: pip install -r requirements.txt ; Node 18+ va (cd thu_nghiem/token && npm install) cho buoc dem token.
# Phan can LLM that / mo hinh HuggingFace: thu_nghiem/colab_thu_nghiem.ipynb.
set -e
python src/extract_refs.py && python src/build_graph.py          # do thi (Ch.10): data/graph/
python src/validate_qa.py data/qa/qa_thu.xlsx --out data/qa/qa_thu.jsonl || true   # bo thu: [LOI] >30% cau LLM goi y la CO Y
python thu_nghiem/chay_truy_hoi.py  > /dev/null                 # baseline truy hoi + GraphRAG -> ket_qua/truy_hoi.md
python thu_nghiem/tinh_token.py     > /dev/null                 # token + chi phi             -> ket_qua/token.md
rm -rf data/runs/llm
python thu_nghiem/chay_llm.py --models extractive               # dau-cuoi khong LLM
python thu_nghiem/danh_gia_llm.py --out thu_nghiem/ket_qua/llm_extractive.md \
       --tieu-de "Chạy thử đầu–cuối không cần LLM (bộ sinh trích nguyên văn)" > /dev/null
python thu_nghiem/thu_ao_giac.py    > /dev/null                 # chong ao giac               -> ket_qua/ao_giac.md
python thu_nghiem/vi_du_dau_ra.py   > /dev/null                 # vi du dau ra                -> ket_qua/vi_du_dau_ra.json
python -m pytest -q tests/
