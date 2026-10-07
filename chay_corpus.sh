#!/usr/bin/env bash
# Tai tao toan bo corpus tu data/raw + inventory.xlsx bang MOT lenh (huong dan buoc 1.2, muc 13).
# Dau ra chinh thuc (theo GVHD): MOT file data/corpus/units.jsonl cho toan bo corpus, kem data/corpus/documents.json.
# Windows: chay tung dong python ben duoi trong PowerShell.
set -e
python src/checksum.py --verify           # file goc khong bi sua
python src/inventory_to_json.py           # inventory.xlsx -> documents.json (0 [LOI])
python src/parse_legal.py all             # extract + parse + validate (So loi: 0)
python src/tach_phu_luc.py                # luu rieng phu luc -> data/phu_luc/ (khong vao corpus)
python src/build_tree.py                  # ban XEM dang cay -> data/xem_cay/ (MOT file) + doi chieu voi units.jsonl
python src/kiem_tra_thu_bac.py            # thu bac Phan > Chuong > Muc > Tieu muc > Dieu > Khoan > Diem
python src/kiem_tra_ban_giao.py           # kiem tra doc lap: thu tu, so Dieu, cay = phang, nguyen van, MOT units.jsonl, metadata
python src/parse_legal.py sample          # review_sheet.csv: 10 Dieu ngau nhien / van ban (seed 42) + 3 truong hop kho; GIU ket qua da dien
python -m pytest -q
echo "Corpus chinh thuc: data/corpus/units.jsonl (MOT file) + data/corpus/documents.json"
echo "Truoc khi gan tag: python src/kiem_tra_truoc_tag.py corpus-v1.x   (hoac: bash gan_tag_corpus.sh corpus-v1.x)"
