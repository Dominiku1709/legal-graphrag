# Du lieu demo (CHUA DOI CHIEU)
L91_2025__text_atld.txt: ban text Luat 91/2025/QH15 lay tu trang dang lai atld.vn,
chi dung de tai lap so lieu trong tai lieu huong dan Chuong 8-12.
KHONG dung lam corpus chinh thuc: phai doi chieu voi PDF ky so (Chuong 6).

Tai lap (tu thu muc goc repo):
  1. Chuyen file txt thanh docx roi dat vao data/raw/L91_2025__text_atld.docx
     (python -c "import docx;d=docx.Document();[d.add_paragraph(l) for l in open('data/demo/L91_2025__text_atld.txt',encoding='utf-8').read().split('\n')];d.save('data/raw/L91_2025__text_atld.docx')")
  2. Tao data/corpus/documents.json (xem tai lieu Chuong 10), roi:
     python src/parse_legal.py all && python src/ner_rules.py && python src/extract_refs.py
     python src/build_graph.py && python src/check_ontology.py && python src/expected_cq.py
