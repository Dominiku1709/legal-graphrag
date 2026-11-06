# -*- coding: utf-8 -*-
"""
app.py - Giao dien chatbot Chuong 20 (muc 20.3). Chay trong thu muc legal-graphrag:  streamlit run app/app.py

Dua tren app mau cua tai lieu Ch.20, sua:
  - nap mo hinh / chi muc MOT lan (st.cache_resource), khong nap lai khi doi tuy chon;
  - LLM = Qwen3.5-4B qua Ollama tren may (khong phai API Anthropic); tu chuyen "trich nguyen van" khi Ollama tat;
  - nut 👍/👎 ghi duoc (app mau dat key theo thoi gian nen nut mat sau moi lan Streamlit chay lai);
  - lich su hoi thoai hien lai ca can cu, canh bao, nut phan hoi;
  - KHONG co nut bat/tat loc hieu luc (nhom da luoc RQ4; loc luon bat nhu cau hinh da chot).
Xu ly tra loi o src/chatbot.py (bao LegalQA, khong sua pipeline.py da chot).
"""
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from chatbot import HAN_XOA_LOG, MAX_KY_TU, ChatBot, ollama_san_sang  # noqa: E402

st.set_page_config(page_title="Hỏi đáp BVDLCN & ANM", page_icon="⚖️", layout="wide")

NHAN_HIEU_LUC = {True: "🟢 còn hiệu lực", False: "🔴 hết hiệu lực"}
NHAN_NGUON = {"tang1": "tìm trực tiếp (tầng 1)", "do_thi": "đồ thị tri thức (GraphRAG)"}
NHAN_CHIEU = {"khai_niem": "khái niệm được nhắc tới", "uy_quyen": "văn bản quy định chi tiết", "anh_em": "cùng Điều"}


def mo_ta_ly_do(ld):
    """ly_do cua graph_retrieval: {hat_giong, chieu, qua} -> cau doc duoc."""
    if not ld:
        return ""
    if not isinstance(ld, dict):
        return str(ld)
    chieu, hg, qua = ld.get("chieu") or "", ld.get("hat_giong"), ld.get("qua")
    goc = chieu.replace("_buoc2", "")
    if chieu == "vao_phat" and hg:                     # P+: quy dinh xu phat dan chieu toi doan tang 1
        return f"quy định xử phạt dẫn chiếu tới {hg} (P+, chiều vào)"
    buoc = " (2 bước)" if chieu.endswith("_buoc2") else ""
    if goc == "ra" and hg:
        s = f"được {hg} dẫn chiếu tới{buoc}"
    elif goc == "vao" and hg:
        s = f"dẫn chiếu tới {hg}{buoc}"
    else:
        s = NHAN_CHIEU.get(chieu, f"liên kết đồ thị ({chieu})") + (f" của {hg}" if hg else "")
    if goc in ("ra", "vao") or not qua:
        return s
    return s + f" (qua: {qua})"


@st.cache_resource(show_spinner="Đang nạp chỉ mục, đồ thị và mô hình (chỉ làm một lần)...")
def nap_bot():
    return ChatBot()


@st.cache_data(ttl=15, show_spinner=False)
def trang_thai_ollama():
    return ollama_san_sang()


bot = nap_bot()
ss = st.session_state
ss.setdefault("lich_su", [])          # [{"role": "user"|"assistant", "content": str, "r": dict | None}]
ss.setdefault("phan_hoi", {})         # id cau tra loi -> 1 | -1

# ---------------- thanh ben ----------------
with st.sidebar:
    st.header("Cấu hình")
    ok_llm, tb_llm = trang_thai_ollama()
    lua_chon = ["Qwen3.5-4B (mô hình ngôn ngữ)", "Trích nguyên văn (không cần GPU)"]
    bo_sinh_nhan = st.radio("Bộ sinh câu trả lời", lua_chon, index=0 if ok_llm else 1,
                            help="Qwen chạy trên máy qua Ollama. Trích nguyên văn: ghép các đoạn luật tìm được, không diễn đạt lại.")
    bo_sinh = "llm" if bo_sinh_nhan == lua_chon[0] else "extractive"
    (st.success if ok_llm else st.warning)(tb_llm)
    st.caption("Tầng 1: " + ("RRF(BM25 + PhoBERT F1-D2-s42)" if bot.dung_phobert else "chỉ BM25"))
    for g in bot.ghi_chu:
        st.warning(g)
    go_loi = st.toggle("Chế độ gỡ lỗi (ngữ cảnh, kiểm tra trích dẫn, thời gian)", value=False)
    p_plus = st.toggle("Chế độ câu hỏi tự nhiên (P+, thử nghiệm)", value=False,
                       help="Tách câu hỏi nhiều ý thành tối đa 3 câu con để tìm điều luật, prompt v3. "
                            "Khác hệ đã đánh giá ở Ch.21; tắt = cấu hình đã chốt.")
    if st.button("Xoá hội thoại"):
        ss.lich_su, ss.phan_hoi = [], {}
        st.rerun()
    st.divider()
    st.caption("⚖️ Công cụ tra cứu phục vụ học tập, nghiên cứu. **Không thay thế tư vấn pháp lý.**")
    st.caption("🔒 Không nhập họ tên, số giấy tờ, số điện thoại hay thông tin cá nhân khác vào câu hỏi. Câu hỏi và câu trả "
               "lời được lưu trên máy này (đã che số điện thoại, số giấy tờ, email; không lưu địa chỉ IP, không có tài khoản) "
               f"để phân tích lỗi, và sẽ xoá sau ngày {HAN_XOA_LOG}. Mô hình ngôn ngữ chạy ngay trên máy, câu hỏi không "
               "gửi ra dịch vụ bên ngoài.")


# ---------------- hien thi mot cau tra loi ----------------
def ve_tra_loi(r):
    if r.get("loi_dau_vao"):
        st.warning(r["loi_dau_vao"])
        return
    for cb in r.get("canh_bao_he_thong", []):
        st.warning(cb)
    if r["trang_thai"] == "tu_choi":
        st.info("Hệ thống không tìm thấy căn cứ phù hợp nên không trả lời.")
    elif r["trang_thai"] == "du_phong" and r["bo_sinh"] == "llm":
        st.warning("⚠️ Câu trả lời của mô hình không qua bước kiểm tra trích dẫn; đang hiển thị nguyên văn các đoạn luật liên quan.")
    elif r["bo_sinh"] == "extractive":
        st.info("Chế độ trích nguyên văn: ghép các đoạn luật tìm được, không diễn đạt lại.")
    st.markdown(r["answer"])
    if r["citations"]:
        st.markdown("**Căn cứ** (bấm để xem nguyên văn):")
    for c in r["citations"]:
        hl = NHAN_HIEU_LUC[r["hieu_luc"].get(c["id"], True)]
        with st.expander(f"{c['vi_tri']}  ·  {hl}"):
            st.caption(f"{c['van_ban']} · hiệu lực từ {c.get('hieu_luc_tu') or '?'} · mã `{c['id']}`")
            dd = r.get("can_cu_day_du", {}).get(c["id"])
            if dd and dd["noi_dung"]:
                if dd["dieu"]:
                    st.markdown(f"**{dd['dieu']}**")
                for cd in dd["cau_dan"]:                       # cau dan cua khoan cha (muc phat, chu the...)
                    st.write(cd)
                st.write(dd["noi_dung"])
                for mc in dd["muc_con"]:                       # doan chi co cau dan: cac diem / khoan con
                    st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;{mc}")
            else:
                st.write(c["text"])
            if c.get("nguon"):
                st.caption("Đưa vào ngữ cảnh do: " + NHAN_NGUON.get(c["nguon"], c["nguon"])
                           + (f" – {mo_ta_ly_do(c['ly_do'])}" if c.get("ly_do") else ""))
    # phan hoi
    da = ss.phan_hoi.get(r["id"])
    c1, c2, c3 = st.columns([1, 1, 10])
    if c1.button("👍", key="len_" + r["id"], disabled=da is not None):
        bot.phan_hoi(r["id"], 1)
        ss.phan_hoi[r["id"]] = 1
        st.rerun()
    if c2.button("👎", key="xuong_" + r["id"], disabled=da is not None):
        bot.phan_hoi(r["id"], -1)
        ss.phan_hoi[r["id"]] = -1
        st.rerun()
    if da is not None:
        c3.caption("Đã ghi nhận phản hồi " + ("👍" if da == 1 else "👎") + ". Cảm ơn bạn!")
    if go_loi:
        with st.expander("🔧 Gỡ lỗi"):
            st.write(f"Trạng thái: `{r['trang_thai']}` · bộ sinh: `{r['bo_sinh']}` · số lần sinh: {r['tries']} · "
                     f"dự phòng: {r['fallback']} · thời gian: truy hồi {r['ms']['retrieval']} ms, tổng {r['ms']['total']} ms · "
                     f"ngày áp dụng: {r['as_of']}")
            pp = r.get("p_plus")
            if pp and pp.get("ke_hoach"):
                kh = pp["ke_hoach"]
                st.markdown(f"**P+ – kế hoạch (phạm vi: {kh.get('pham_vi')})**"
                            + (" · ⚠️ kế hoạch dự phòng (JSON lỗi → 1 ý = câu gốc)" if pp.get("ke_hoach_du_phong") else ""))
                st.dataframe([{"ý": y["y_id"], "nội dung": y["noi_dung"], "loại": y["loai"], "trong luật": y["trong_luat"],
                               "truy vấn đã dùng": " | ".join(pp.get("truy_van_da_dung", {}).get(y["y_id"], []))}
                              for y in kh["y"]], width="stretch", hide_index=True)
                kq = pp.get("kiem", {})
                st.caption(f"K1 đủ ý: {kq.get('K1')} · K2 ý thiếu căn cứ: {kq.get('K2_y_thieu') or 'không'} · "
                           f"K3 có mã khi có ngữ cảnh: {kq.get('K3')} · tìm lại: {pp.get('tim_lai') or 'không'} · "
                           f"sinh lại chặt: {pp.get('sinh_lai_chat')} · số lần gọi LLM: {pp.get('so_lan_goi_llm')}")
                st.caption("Thời gian (ms): " + ", ".join(f"{k}: {v}" for k, v in pp.get("thoi_gian_ms", {}).items())
                           + f" · max_tokens: {pp.get('max_tokens')} · token ước lượng: {pp.get('token_uoc_luong')}"
                           + f" · đoạn bị cắt vì num_ctx: {pp.get('doan_bi_cat_num_ctx') or 'không'}"
                           + (" · ⚠️ câu trả lời bị cắt do chạm max_tokens" if pp.get("bi_cat_max_tokens") else ""))
            elif pp:
                st.caption("P+: " + str(pp.get("ly_do", "")))
            st.markdown("**Ngữ cảnh đưa cho mô hình:**")
            st.dataframe([{"mã": c["id"], "nguồn": NHAN_NGUON.get(c.get("nguon"), c.get("nguon")), "lý do": mo_ta_ly_do(c.get("ly_do")),
                           **({"ý": ", ".join([c["y_id"]] + c.get("y_phu", []))} if "y_id" in c else {})}
                          for c in r["context"]], width="stretch", hide_index=True)
            st.markdown("**Kiểm tra trích dẫn (bản cuối):**")
            st.json({k: r["check"][k] for k in ("dat", "loi", "canh_bao", "trich_dan")})
            if r["first"]["answer"] != r["answer"].split("\n\nThông tin chỉ nhằm")[0]:
                st.markdown("**Bản nháp đầu tiên** và kết quả kiểm tra:")
                st.text(r["first"]["answer"])
                st.json({"loi": r["first"]["check"]["loi"], "canh_bao": r["first"]["check"]["canh_bao"]})
            st.json({"usage": r["usage"]}, expanded=False)


# ---------------- noi dung chinh ----------------
st.title("⚖️ Hỏi đáp Luật Bảo vệ dữ liệu cá nhân và An ninh mạng")
st.caption("Mỗi câu trả lời kèm căn cứ (điều, khoản, điểm) mở được nguyên văn. Thông tin chỉ nhằm tra cứu, không thay thế tư vấn pháp lý.")

for turn in ss.lich_su:
    with st.chat_message(turn["role"]):
        if turn["role"] == "user":
            st.markdown(turn["content"])
        else:
            ve_tra_loi(turn["r"])

q = st.chat_input(f"Nhập câu hỏi (tối đa {MAX_KY_TU} ký tự), ví dụ: Bị lộ dữ liệu khách hàng thì phải báo cho ai trong bao lâu?")
if q:
    ss.lich_su.append({"role": "user", "content": q, "r": None})
    with st.chat_message("user"):
        st.markdown(q)
    with st.chat_message("assistant"):
        with st.spinner("Đang tra cứu và kiểm tra trích dẫn..."):
            r = bot.hoi(q, bo_sinh, p_plus=p_plus)
        ve_tra_loi(r)
    ss.lich_su.append({"role": "assistant", "content": r.get("answer", ""), "r": r})
