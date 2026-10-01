# -*- coding: utf-8 -*-
"""
app.py - Giao dien chatbot (Chuong 20). Chay: streamlit run app/app.py
CHUA chay thu trong tai lieu (moi truong khong co streamlit); phan xu ly (pipeline.py) da chay thu.
"""
import json
import sys
import time
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from pipeline import LegalQA  # noqa: E402

st.set_page_config(page_title="Tra cứu pháp luật BVDLCN & ANM", page_icon="⚖️", layout="wide")

with st.sidebar:
    st.header("Cấu hình")
    generator = st.radio("Bộ sinh câu trả lời", ["extractive", "llm"], help="llm cần ANTHROPIC_API_KEY trong .env")
    only_valid = st.toggle("Chỉ dùng văn bản còn hiệu lực", value=True)
    show_debug = st.toggle("Hiện thông tin gỡ lỗi (ngữ cảnh, kiểm tra)", value=False)
    st.caption("Công cụ tra cứu phục vụ học tập, nghiên cứu. Không thay thế tư vấn pháp lý.")
    st.caption("Câu hỏi được lưu (không kèm thông tin định danh) để cải thiện hệ thống. Không nhập họ tên, số giấy tờ, "
               "số điện thoại hay thông tin cá nhân khác vào câu hỏi.")


@st.cache_resource
def load(generator, only_valid):
    return LegalQA({"generator": generator, "only_valid": only_valid})


qa = load(generator, only_valid)
st.title("⚖️ Hỏi đáp Luật Bảo vệ dữ liệu cá nhân và An ninh mạng")

if "history" not in st.session_state:
    st.session_state.history = []
for turn in st.session_state.history:
    with st.chat_message(turn["role"]):
        st.markdown(turn["content"])

q = st.chat_input("Nhập câu hỏi, ví dụ: Bị lộ dữ liệu khách hàng thì phải báo cho ai trong bao lâu?")
if q:
    st.session_state.history.append({"role": "user", "content": q})
    with st.chat_message("user"):
        st.markdown(q)
    with st.chat_message("assistant"):
        with st.spinner("Đang tra cứu..."):
            r = qa.answer(q)
        st.markdown(r["answer"])
        if r["fallback"]:
            st.warning("Câu trả lời tự động không qua bước kiểm tra trích dẫn; đang hiển thị nguyên văn các đoạn luật liên quan.")
        for c in r["citations"]:
            badge = "🟢 còn hiệu lực" if c["status"] == "con_hieu_luc" else f"⚪ {c['status']}"
            with st.expander(f"{c['id']}  ·  {badge}"):
                st.write(c["text"])
        col1, col2, _ = st.columns([1, 1, 8])
        ts = str(time.time())
        if col1.button("👍", key="up" + ts):
            (ROOT / "logs").mkdir(exist_ok=True)
            open(ROOT / "logs" / "feedback.jsonl", "a", encoding="utf-8").write(
                json.dumps({"q": q, "vote": 1}, ensure_ascii=False) + "\n")
        if col2.button("👎", key="down" + ts):
            (ROOT / "logs").mkdir(exist_ok=True)
            open(ROOT / "logs" / "feedback.jsonl", "a", encoding="utf-8").write(
                json.dumps({"q": q, "vote": -1}, ensure_ascii=False) + "\n")
        if show_debug:
            st.json({"analysis": r["analysis"], "context": r["context"], "check": r["check"], "ms": r["ms"]})
    st.session_state.history.append({"role": "assistant", "content": r["answer"]})
