# -*- coding: utf-8 -*-
"""query_rewrite.py - P+ (thu nghiem, sau ch21-chot): tach cau hoi tu nhien nhieu y thanh toi da 3 cau con,
moi cau mot y, viet lai bang cach noi cua van ban luat. KHONG dung trong he P da chot (pipeline.py khong goi file nay).

  rewrite(question, llm) -> list[str]
    llm(system, user) -> str   (pipeline_plus dung llm_backends.call: cung mo hinh Qwen, temperature 0, seed 42)
    LLM tra JSON {"cau_con": [...]}. JSON loi / rong / > 3 cau / LLM loi -> [question] (quay ve cau goc).
"""
import json
import re

TOI_DA_CAU_CON = 3

SYSTEM_TACH = """Bạn giúp tra cứu pháp luật Việt Nam về bảo vệ dữ liệu cá nhân và an ninh mạng.
Nhiệm vụ: tách câu hỏi của người dùng thành các câu hỏi con để tìm điều luật.
QUY TẮC:
1. Mỗi câu con chỉ hỏi MỘT ý. Tối đa 3 câu con. Câu hỏi chỉ có một ý thì trả đúng 1 câu con.
2. Viết lại bằng cách nói của văn bản luật, ví dụ "bị lộ thông tin" -> "làm lộ dữ liệu cá nhân", "công ty" -> "tổ chức, doanh nghiệp".
3. Giữ nguyên con số, thời điểm, chủ thể và tình huống trong câu hỏi. Không thêm ý mới, không trả lời câu hỏi.
4. Chỉ trả về JSON đúng dạng: {"cau_con": ["...", "..."]}"""


def _json(text):
    """Lay doi tuong JSON dau tien trong text (Qwen co the boc trong ```json ... ```)."""
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except ValueError:
        return None


def rewrite(question, llm):
    try:
        d = _json(llm(SYSTEM_TACH, f"CÂU HỎI: {question}\n\nJSON:"))
    except Exception:  # noqa: BLE001  (LLM loi / het thoi gian -> cau goc)
        return [question]
    cc = d.get("cau_con") if isinstance(d, dict) else None
    if not isinstance(cc, list):
        return [question]
    cc = [c.strip() for c in cc if isinstance(c, str) and c.strip()]
    if not cc or len(cc) > TOI_DA_CAU_CON:
        return [question]
    return cc
