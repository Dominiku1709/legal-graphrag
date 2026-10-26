# -*- coding: utf-8 -*-
"""
giao_dien.py - Giao dien web (ban khung, CHUA gan chatbot). Chay trong thu muc legal-graphrag:
    streamlit run app/giao_dien.py

4 trang: Trang chu, Hoi dap (gia), Tra cuu van ban, Phuong phap.
  - Chi DOC data/corpus (documents.json, units.jsonl), khong ghi gi vao data/.
  - Hoi dap: tra_loi() tra ve noi dung mau; gan chatbot sau bang cach thay than ham nay
    (goi ChatBot().hoi(cau_hoi) cua src/chatbot.py, cung dang dict answer/citations).
  - Khong sua app/app.py (giao dien chatbot Ch.20).
"""
import json
import re
from collections import defaultdict
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "corpus"

st.set_page_config(page_title="Hỏi đáp pháp luật BVDLCN & ANM", page_icon="⚖️", layout="wide")

# Mau trang trong: xanh dam / trang, chu co chan cho tieu de
CSS = """
<style>
:root { --xanh: #0b2e59; --xanh-nhat: #e8eef6; --vang: #b8860b; --chu-phu: #5a6473; }
h1, h2, h3 { font-family: Georgia, "Times New Roman", serif; color: var(--xanh); }
[data-testid="stSidebar"] { background: var(--xanh); }
[data-testid="stSidebar"] * { color: #ffffff !important; }
.bang-dau { background: var(--xanh); color: #fff; padding: 1.4rem 1.6rem; border-radius: 6px;
            border-bottom: 4px solid var(--vang); margin-bottom: 1.2rem; }
.bang-dau h1 { color: #fff; margin: 0; font-size: 1.9rem; }
.bang-dau p { color: #dbe4f0; margin: .4rem 0 0; }
.the { background: var(--xanh-nhat); border-left: 4px solid var(--xanh); padding: .9rem 1rem;
       border-radius: 4px; margin-bottom: .8rem; }
.the-so { font-size: 1.8rem; font-weight: 700; color: var(--xanh); }
.the-nhan { color: var(--chu-phu); font-size: .9rem; }
.nhan-demo { display: inline-block; background: #fff4d6; color: #7a5a00; border: 1px solid #e6c56a;
             padding: .15rem .6rem; border-radius: 3px; font-size: .85rem; font-weight: 600; }
.ma-can-cu { font-family: Consolas, monospace; background: var(--xanh-nhat); padding: 0 .3rem; border-radius: 3px; }
.chan-trang { color: var(--chu-phu); font-size: .8rem; border-top: 1px solid #d0d7e2; padding-top: .6rem;
              margin-top: 2rem; }
</style>
"""

NHAN_HIEU_LUC = {"con_hieu_luc": "🟢 Còn hiệu lực", "het_hieu_luc": "🔴 Hết hiệu lực"}
NHAN_LOP = {"chinh": "Văn bản chính", "tuy_chon": "Văn bản liên quan", "lich_su": "Văn bản lịch sử"}


@st.cache_data
def nap_van_ban():
    return json.loads((CORPUS / "documents.json").read_text(encoding="utf-8"))


@st.cache_data
def nap_dieu():
    """-> {doc_id: [unit cap dieu theo thu tu]}; moi Dieu da co san full_text."""
    theo_vb = defaultdict(list)
    with open(CORPUS / "units.jsonl", encoding="utf-8") as f:
        for dong in f:
            u = json.loads(dong)
            if u["level"] == "dieu":
                theo_vb[u["doc_id"]].append(u)
    for ds in theo_vb.values():
        ds.sort(key=lambda u: u["order"])
    return dict(theo_vb)


def bang_dau(tieu_de, mo_ta=""):
    st.markdown(f'<div class="bang-dau"><h1>{tieu_de}</h1><p>{mo_ta}</p></div>', unsafe_allow_html=True)


def the_so(so, nhan):
    st.markdown(f'<div class="the"><div class="the-so">{so}</div><div class="the-nhan">{nhan}</div></div>',
                unsafe_allow_html=True)


def chan_trang():
    st.markdown('<div class="chan-trang">Đồ án GraphRAG-Enhanced Fine-tuned PhoBERT for Legal QA · '
                'Thông tin chỉ mang tính tham khảo, không thay thế tư vấn pháp lý.</div>', unsafe_allow_html=True)


def tim_dieu(tu_khoa, gioi_han=3):
    """Khop tu khoa don gian tren full_text cac Dieu (chi de minh hoa, KHONG phai truy hoi cua he thong)."""
    tu = [t for t in re.findall(r"\w+", tu_khoa.lower()) if len(t) > 1]
    if not tu:
        return []
    diem = []
    for ds in nap_dieu().values():
        for u in ds:
            van = (u.get("full_text") or "").lower()
            d = sum(van.count(t) for t in tu)
            if d:
                diem.append((d, u))
    diem.sort(key=lambda x: -x[0])
    return [u for _, u in diem[:gioi_han]]


def tra_loi(cau_hoi):
    """BAN GIA. Tra ve dict cung dang chinh voi ChatBot.hoi: answer, citations [{id, text}], trang_thai.
    Gan chatbot: thay than ham bang  return ChatBot().hoi(cau_hoi)  (nap ChatBot mot lan qua st.cache_resource)."""
    dieu = tim_dieu(cau_hoi)
    return {
        "answer": ("Đây là câu trả lời mẫu của bản giao diện. Chatbot (PhoBERT + GraphRAG + Qwen) chưa được kết nối, "
                   "nên hệ thống chưa trả lời câu hỏi của bạn. Dưới đây là các Điều có chứa từ khóa trong câu hỏi, "
                   "chỉ để minh họa cách hiển thị căn cứ."),
        "citations": [{"id": u["id"], "text": u.get("full_text") or ""} for u in dieu],
        "trang_thai": "demo",
    }


# ---------------------------------------------------------------- cac trang

def trang_chu():
    bang_dau("Hỏi đáp pháp luật về Bảo vệ dữ liệu cá nhân & An ninh mạng",
             "GraphRAG-Enhanced Fine-tuned PhoBERT for Legal QA")
    vb, dieu = nap_van_ban(), nap_dieu()
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        the_so(len(vb), "văn bản pháp luật")
    with c2:
        the_so(sum(1 for v in vb if v["status"] == "con_hieu_luc"), "văn bản còn hiệu lực")
    with c3:
        the_so(sum(len(ds) for ds in dieu.values()), "Điều luật")
    with c4:
        the_so(sum(1 for v in vb if v["type"] == "Luật"), "Luật · " + str(sum(1 for v in vb if v["type"] == "Nghị định"))
               + " Nghị định")

    st.subheader("Giới thiệu")
    st.write("Hệ thống trả lời câu hỏi về bảo vệ dữ liệu cá nhân và an ninh mạng dựa trên các văn bản pháp luật "
             "Việt Nam. Mỗi câu trả lời kèm mã căn cứ (ví dụ `[L91_2025.D23.K1]`) để người dùng đối chiếu "
             "nguyên văn, và được tự động kiểm tra trích dẫn trước khi hiển thị.")
    st.subheader("Các văn bản chính")
    for v in nap_van_ban():
        if v["layer"] == "chinh":
            st.markdown(f"- **{v['title']}** — hiệu lực từ {v['effective_from']} · {NHAN_HIEU_LUC.get(v['status'], '')}")
    st.info("Dùng thanh bên trái để chuyển sang **Hỏi đáp**, **Tra cứu văn bản** hoặc **Phương pháp**.")
    chan_trang()


def trang_hoi_dap():
    bang_dau("Hỏi đáp", "Đặt câu hỏi về Luật Bảo vệ dữ liệu cá nhân hoặc Luật An ninh mạng")
    st.markdown('<span class="nhan-demo">Bản demo – chưa kết nối chatbot</span>', unsafe_allow_html=True)
    st.write("")
    if "lich_su" not in st.session_state:
        st.session_state.lich_su = []
    for muc in st.session_state.lich_su:
        hien_tra_loi(muc["cau_hoi"], muc["kq"])
    cau_hoi = st.chat_input("Nhập câu hỏi, ví dụ: Dữ liệu cá nhân nhạy cảm gồm những gì?")
    if cau_hoi:
        kq = tra_loi(cau_hoi)
        st.session_state.lich_su.append({"cau_hoi": cau_hoi, "kq": kq})
        hien_tra_loi(cau_hoi, kq)
    if st.session_state.lich_su and st.button("Xóa lịch sử hỏi đáp"):
        st.session_state.lich_su = []
        st.rerun()


def hien_tra_loi(cau_hoi, kq):
    with st.chat_message("user"):
        st.write(cau_hoi)
    with st.chat_message("assistant", avatar="⚖️"):
        st.write(kq["answer"])
        if kq["citations"]:
            st.markdown("**Căn cứ**")
            for c in kq["citations"]:
                with st.expander(c["id"]):
                    st.text(c["text"][:3000])
        else:
            st.caption("Không tìm thấy Điều nào chứa từ khóa trong câu hỏi.")


def trang_tra_cuu():
    bang_dau("Tra cứu văn bản", "Danh mục văn bản pháp luật trong cơ sở dữ liệu của hệ thống")
    vb, dieu = nap_van_ban(), nap_dieu()
    c1, c2, c3 = st.columns([1, 1, 2])
    loai = c1.multiselect("Loại văn bản", sorted({v["type"] for v in vb}))
    hieu_luc = c2.selectbox("Hiệu lực", ["Tất cả", "Còn hiệu lực", "Hết hiệu lực"])
    tu_khoa = c3.text_input("Tìm trong tên văn bản hoặc nội dung Điều")

    kq = []
    for v in vb:
        if loai and v["type"] not in loai:
            continue
        if hieu_luc != "Tất cả" and (v["status"] == "con_hieu_luc") != (hieu_luc == "Còn hiệu lực"):
            continue
        ds_dieu = dieu.get(v["doc_id"], [])
        if tu_khoa:
            t = tu_khoa.lower()
            ds_dieu = [u for u in ds_dieu if t in (u.get("full_text") or "").lower()]
            if t not in v["title"].lower() and not ds_dieu:
                continue
            if t in v["title"].lower():
                ds_dieu = dieu.get(v["doc_id"], [])
        kq.append((v, ds_dieu))

    st.caption(f"{len(kq)} văn bản")
    for v, ds_dieu in kq:
        nhan = f"{v['title']}  ·  {NHAN_HIEU_LUC.get(v['status'], v['status'])}"
        with st.expander(nhan):
            st.markdown(f"**Số hiệu:** {v['number']} · **Cơ quan ban hành:** {v['issuer']} · "
                        f"**Ngày ban hành:** {v['issued']}  \n"
                        f"**Hiệu lực:** {v['effective_from']} → {v['effective_to'] or 'nay'} · "
                        f"**Nhóm:** {NHAN_LOP.get(v['layer'], v['layer'])} · **Mã:** `{v['doc_id']}`")
            if v.get("source_url"):
                st.markdown(f"[Bản gốc]({v['source_url']})" +
                            (f" · [Bản text]({v['text_source_url']})" if v.get("text_source_url") else ""))
            st.markdown(f"**{len(ds_dieu)} Điều**" + (" khớp từ khóa" if tu_khoa else ""))
            ten = [f"Điều {u['number']}. {u['heading']}" for u in ds_dieu]
            if ten:
                # chon theo ten (khong theo chi so) de doi bo loc khong lam lech lua chon cu
                chon = st.selectbox("Xem Điều", ten, key=f"dieu_{v['doc_id']}")
                u = ds_dieu[ten.index(chon)]
                if u.get("path"):
                    st.caption(" › ".join(u["path"]))
                st.text(u.get("full_text") or "")
    chan_trang()


def trang_phuong_phap():
    bang_dau("Phương pháp", "GraphRAG kết hợp PhoBERT đã fine-tune cho hỏi đáp pháp luật")
    st.subheader("Đường ống xử lý")
    st.graphviz_chart("""
digraph {
  rankdir=LR; node [shape=box, style="rounded,filled", fillcolor="#e8eef6", color="#0b2e59",
                    fontname="Arial", fontsize=11];
  q [label="Câu hỏi"]; p [label="Tiền xử lý"];
  t1 [label="Tầng 1: RRF\\n(BM25 + PhoBERT F1-D2-s42 / FAISS)"];
  g [label="GraphRAG\\n(mở rộng theo đồ thị tri thức)"];
  l [label="Qwen3.5-4B qua Ollama\\n(prompt v2)"]; c [label="Kiểm tra trích dẫn"];
  a [label="Câu trả lời / trích nguyên văn / từ chối", fillcolor="#0b2e59", fontcolor="white"];
  q -> p -> t1 -> g -> l -> c -> a;
}""")
    st.subheader("Cấu hình truy hồi đã chốt (16/10/2026)")
    st.markdown("- **Tầng 1:** RRF(BM25 k1 = 0,9, b = 0,3; PhoBERT F1-D2-s42), k = 10, n = 50, w = 2\n"
                "- **Re-ranker:** không dùng\n"
                "- **GraphRAG:** m = 5, n_seed = 3, e = 3; cạnh THAM_CHIEU + QUY_DINH_CHI_TIET, chiều ra")
    st.caption("Nguồn: docs/ch18/chot_cau_hinh.md")

    st.subheader("Kết quả trên tập dev")
    st.markdown("| Thành phần | Chỉ số | Giá trị | Nguồn |\n|---|---|---|---|\n"
                "| PhoBERT F1-D2-s42 (cặp dev) | MRR@10 | 0,5329 | docs/ch15/bang_chung |\n"
                "| PhoBERT F1-D2-s42 (cặp dev) | Accuracy@1 | 0,4036 | docs/ch15/bang_chung |\n"
                "| PhoBERT F1-D2-s42 (48 câu dev QA) | Recall@5 | 0,7222 | docs/ch15/bang_chung |\n"
                "| PhoBERT F1-D2-s42 (48 câu dev QA) | nDCG@10 | 0,6553 | docs/ch15/bang_chung |\n"
                "| Sinh câu trả lời, NB9 bản 6, ngữ cảnh v1 (50 câu dev) | Độ chính xác trích dẫn sau kiểm tra "
                "| 0,51 | docs/ch19/bien_ban_ngu_canh_v2.md |")
    st.caption("Ngữ cảnh v2 đang chờ chạy NB9c; số liệu sinh câu trả lời có thể thay đổi.")
    st.subheader("Kết quả trên tập test (Chương 21)")
    st.info("Chưa có – điền sau khi chạy Chương 21.")
    st.subheader("Nhóm thực hiện")
    st.info("Điền tên thành viên, giảng viên hướng dẫn, lớp/trường.")
    chan_trang()


st.markdown(CSS, unsafe_allow_html=True)
st.sidebar.markdown("## ⚖️ Legal GraphRAG")
st.sidebar.caption("BVDLCN & An ninh mạng")
trang = st.navigation([
    st.Page(trang_chu, title="Trang chủ", icon="🏛️", default=True),
    st.Page(trang_hoi_dap, title="Hỏi đáp", icon="💬", url_path="hoi-dap"),
    st.Page(trang_tra_cuu, title="Tra cứu văn bản", icon="📚", url_path="tra-cuu"),
    st.Page(trang_phuong_phap, title="Phương pháp", icon="🔬", url_path="phuong-phap"),
])
trang.run()
