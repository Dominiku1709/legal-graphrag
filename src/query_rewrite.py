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

# Hai vi du mau do Claude tu viet (06/11/2026), KHONG lay tu dev/test/bo bo sung (tests/test_query_rewrite.py kiem voi dev).
SYSTEM_TACH = """Bạn giúp tra cứu pháp luật Việt Nam về bảo vệ dữ liệu cá nhân và an ninh mạng.
Nhiệm vụ: tách câu hỏi của người dùng thành các câu hỏi con để tìm điều luật.
QUY TẮC:
1. Mỗi câu con chỉ hỏi MỘT ý. Tối đa 3 câu con. Câu hỏi chỉ có một ý thì trả đúng 1 câu con.
2. Mỗi câu con hỏi về MỘT quy định pháp luật cụ thể, dùng chữ của văn bản luật: hành vi bị cấm, mức phạt, quyền hoặc nghĩa vụ của chủ thể dữ liệu, trách nhiệm của bên xử lý dữ liệu. Ví dụ "bị lộ thông tin" -> "làm lộ dữ liệu cá nhân". Không chép lại câu của người hỏi.
3. KHÔNG thêm chủ thể, đối tượng hay lĩnh vực mà câu hỏi không nhắc tới. Giữ nguyên con số, thời điểm và tình huống trong câu hỏi. Không thêm ý mới, không trả lời câu hỏi.
4. Chỉ trả về JSON đúng dạng: {"cau_con": ["...", "..."]}

VÍ DỤ:
CÂU HỎI: Công ty gọi điện quảng cáo dù tôi không đăng ký thì có phạt được không?
JSON: {"cau_con": ["Sử dụng dữ liệu cá nhân để quảng cáo khi chưa có sự đồng ý của chủ thể dữ liệu có phải hành vi bị cấm không?", "Mức phạt đối với công ty sử dụng dữ liệu cá nhân để quảng cáo khi chưa có sự đồng ý của chủ thể dữ liệu?"]}
CÂU HỎI: Bạn tôi đăng ảnh tôi lên mạng không xin phép thì sao?
JSON: {"cau_con": ["Công khai hình ảnh của cá nhân trên mạng khi chưa có sự đồng ý của người đó có phải hành vi bị cấm không?", "Quyền của chủ thể dữ liệu khi hình ảnh của mình bị công khai mà không có sự đồng ý?"]}"""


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
