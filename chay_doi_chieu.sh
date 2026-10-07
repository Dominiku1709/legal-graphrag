#!/usr/bin/env bash
# Chuong 6 - doi chieu ban text (.docx) voi ban goc (PDF quet). KHONG nam trong chay_corpus.sh vi can PDF (~170 MB)
# va Tesseract tieng Viet, OCR mat ~15 phut / lan. Ket qua (OCR, ket luan, bien ban) da nam san trong goi:
#   data/interim/ocr/, data/interim/ocr2/, docs/ch06/.
# Chi can chay lai khi co PDF moi hoac ban text moi.
#
# Can: tesseract + goi 'vie' (apt install tesseract-ocr-vie), thu muc tessdata_best_int (TESS_BEST) va tessdata 4.0.0
# (co dong co legacy) - ca hai lay tu goi npm @tesseract.js-data/vie; pip install pymupdf pytesseract pillow rapidfuzz.
set -e
PDF_DIR=${1:?"Dung: bash chay_doi_chieu.sh <thu muc chua 12 file PDF, ten = ma thuvienphapluat, vd 625628.pdf>"}
TESS_BEST=${TESS_BEST:-/home/claude/tessdata/best}
python src/nap_pdf.py "$PDF_DIR"                                   # dua PDF vao data/raw/<doc_id>.pdf, kiem ma bam
python src/check_pdf.py data/raw/*.pdf --json docs/check_pdf.json  # lop chu cua PDF (Chuong 5 muc 5.6) -> documents.json
for f in data/raw/*.pdf; do
  d=$(basename "$f" .pdf)
  python src/ocr_pdf.py "$f" --out "data/interim/ocr/${d}__ocr.txt" --dpi 300 --psm 4                          # lan 1
  python src/ocr_pdf.py "$f" --out "data/interim/ocr2/${d}__ocr.txt" --dpi 300 --psm 4 --denoise --tessdata "$TESS_BEST"  # lan 2
done
python src/doi_chieu_pdf.py                  # can chinh, phan loai: trinh_bay / ocr_sai (OCR lan 2 khop) / can_soat
for f in data/raw/*.pdf; do
  python src/soat_anh.py "$(basename "$f" .pdf)"   # doc lai tung vung chu; cho con lai -> anh soat bang mat
done
echo "Soat anh trong docs/ch06/anh_soat/, ghi ket luan: python src/ghi_ket_luan.py <doc_id> <so_anh> <nguoi_soat> [stt=ket_luan:ghi_chu ...]"
echo "Sau khi het cho 'can_soat': python src/doi_chieu_pdf.py && python src/bien_ban_doi_chieu.py"
