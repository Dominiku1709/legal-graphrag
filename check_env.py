# -*- coding: utf-8 -*-
"""Kiem tra moi truong du an. Chay: python check_env.py"""
import importlib
import os
import shutil
import subprocess
import sys

OK, FAIL, WARN = "[ OK ]", "[LOI ]", "[CANH BAO]"
problems = 0


def check(label, cond, hint=""):
    global problems
    print(f"{OK if cond else FAIL} {label}" + ("" if cond else f"  -> {hint}"))
    problems += 0 if cond else 1


v = sys.version_info
check(f"Python {v.major}.{v.minor}", (3, 10) <= (v.major, v.minor) <= (3, 12), "Dung Python 3.10-3.12")
check("Dang o trong moi truong ao", sys.prefix != sys.base_prefix or "CONDA_PREFIX" in os.environ,
      "Kich hoat .venv truoc khi cai dat")

for mod in ["docx", "pdfplumber", "pymupdf", "bs4", "pandas", "openpyxl", "pyvi", "rank_bm25", "networkx", "dotenv"]:
    try:
        importlib.import_module(mod)
        check(f"thu vien {mod}", True)
    except Exception as e:
        check(f"thu vien {mod}", False, f"pip install -r requirements.txt ({e.__class__.__name__})")

for mod in ["torch", "transformers", "sentence_transformers", "faiss", "neo4j", "pytesseract", "py_vncorenlp"]:
    try:
        importlib.import_module(mod)
        print(f"{OK} thu vien {mod}")
    except Exception:
        print(f"{WARN} chua co {mod} (can tu Chuong 6/10/15; tren Colab co the da co san)")

java = shutil.which("java")
print(f"{OK if java else WARN} Java {'co' if java else 'chua cai (can cho VnCoreNLP)'}")

tess = shutil.which("tesseract")
if tess:
    langs = subprocess.run([tess, "--list-langs"], capture_output=True, text=True).stdout
    print(f"{OK if 'vie' in langs else WARN} Tesseract {'co goi vie' if 'vie' in langs else 'THIEU goi vie'}")
else:
    print(f"{WARN} Tesseract chua cai (can cho Chuong 6)")

try:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
    from text_norm import normalize_text
    check("src/text_norm.py hoat dong", normalize_text("xoá") == "xóa")
except Exception as e:
    check("src/text_norm.py hoat dong", False, str(e))

check("co file .env", os.path.exists(".env"), "cp .env.example .env roi dien gia tri")
print("\nKet qua:", "SAN SANG" if problems == 0 else f"con {problems} loi can sua")
