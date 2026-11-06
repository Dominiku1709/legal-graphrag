# -*- coding: utf-8 -*-
"""query_rewrite.py - P+ buoc B1 "HIEU" (docs/p_plus/dac_ta.md muc 2). KHONG dung trong he P da chot.

  hieu(question, llm, max_y=4, max_truy_van=2) -> (ke_hoach, ke_hoach_du_phong)
    llm(system, user) -> str   (pipeline_plus dung llm_backends.call: cung Qwen, temperature 0, seed 42)
    ke_hoach = {"pham_vi", "y": [{"y_id", "noi_dung", "truy_van", "loai", "trong_luat"}]}
    JSON loi / khong hop le (hop_le_ke_hoach) / LLM loi -> ke_hoach_du_phong(cau goc), co = True.
PROMPT_HIEU dung nguyen van dac ta muc 2.2; phan truoc "Câu hỏi: {cau_hoi}" la system, phan sau la user.
"""
import json
import re

LOAI = ("cam", "phat", "quyen", "nghia_vu", "thu_tuc", "dinh_nghia", "khac")
PHAM_VI = ("trong", "mot_phan", "ngoai")
MAX_KY_TU_TRUY_VAN = 200

PROMPT_HIEU = """Bạn phân tích câu hỏi của người dân về pháp luật Việt Nam (bảo vệ dữ liệu cá nhân, an ninh mạng)
để tra cứu văn bản luật. KHÔNG trả lời câu hỏi. Chỉ trả về JSON đúng mẫu, không viết gì khác.

Quy tắc:
1. Tách câu hỏi thành các Ý mà người hỏi cần biết (tối đa 4). Mỗi ý chỉ hỏi về một quy định.
2. Không thêm người, tổ chức, lĩnh vực hay tình tiết mà câu hỏi không nhắc tới.
3. Với mỗi ý, viết 1–2 "truy_van" bằng cách nói của văn bản luật: dùng các cụm như
   "hành vi bị nghiêm cấm", "xử phạt vi phạm hành chính", "mức phạt tiền", "quyền của chủ thể dữ liệu",
   "nghĩa vụ của bên kiểm soát dữ liệu", "sự đồng ý của chủ thể dữ liệu", "làm lộ, mất dữ liệu cá nhân".
   Không chép lại nguyên câu của người hỏi; sửa chữ không dấu, viết tắt thành chữ đầy đủ.
4. "loai": cam (hành vi bị cấm), phat (mức phạt, hình thức xử lý), quyen, nghia_vu, thu_tuc (trình tự, hồ sơ, thời hạn),
   dinh_nghia, khac.
5. "trong_luat": false nếu ý hỏi về kỹ thuật, khả năng xảy ra, lời khuyên thực tế, hoặc ngoài lĩnh vực trên.
   Vẫn giữ ý đó trong danh sách.
6. Người hỏi kể tình huống: tách thành ý "hành vi trong tình huống có vi phạm quy định không" và,
   nếu họ hỏi hậu quả, ý "bị xử lý thế nào".

Ví dụ 1
Câu hỏi: cty cứ gọi điện quảng cáo dù tôi ko đăng ký, có phạt đc ko
JSON: {"pham_vi":"trong","y":[
 {"noi_dung":"Gửi quảng cáo khi chưa có sự đồng ý của người nhận có vi phạm không","truy_van":["quảng cáo, tiếp thị khi chưa có sự đồng ý của chủ thể dữ liệu","gọi điện thoại quảng cáo không được sự đồng ý"],"loai":"cam","trong_luat":true},
 {"noi_dung":"Mức phạt đối với hành vi gửi quảng cáo không có sự đồng ý","truy_van":["xử phạt hành vi xử lý dữ liệu cá nhân để quảng cáo, tiếp thị không có sự đồng ý"],"loai":"phat","trong_luat":true}]}

Ví dụ 2
Câu hỏi: bạn tôi đăng ảnh tôi lên facebook ko xin phép, tôi làm gì được, mà ảnh đó có xóa vĩnh viễn được không
JSON: {"pham_vi":"mot_phan","y":[
 {"noi_dung":"Đăng ảnh cá nhân của người khác khi chưa được đồng ý có vi phạm không","truy_van":["xử lý dữ liệu cá nhân của người khác khi chưa có sự đồng ý","hình ảnh cá nhân là dữ liệu cá nhân"],"loai":"cam","trong_luat":true},
 {"noi_dung":"Người bị đăng ảnh có quyền yêu cầu gì","truy_van":["quyền của chủ thể dữ liệu yêu cầu xóa dữ liệu cá nhân"],"loai":"quyen","trong_luat":true},
 {"noi_dung":"Ảnh đã đăng có xóa vĩnh viễn khỏi mạng được không","truy_van":["xóa vĩnh viễn hình ảnh trên mạng xã hội"],"loai":"khac","trong_luat":false}]}

Câu hỏi: {cau_hoi}
JSON:"""

SYSTEM_HIEU, _MAU_USER = PROMPT_HIEU.rsplit("\n\nCâu hỏi: {cau_hoi}", 1)
_MAU_USER = "Câu hỏi: {cau_hoi}" + _MAU_USER


def user_hieu(question):
    return _MAU_USER.replace("{cau_hoi}", question)


def _json(text):
    """Doi tuong JSON dau tien trong text (Qwen co the boc trong ```json ... ```)."""
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except ValueError:
        return None


def ke_hoach_du_phong(question):
    return {"pham_vi": "trong", "y": [{"y_id": "1", "noi_dung": question, "truy_van": [question], "loai": "khac",
                                       "trong_luat": True}]}


def hop_le_ke_hoach(d, max_y=4, max_truy_van=2):
    """-> ke hoach da chuan hoa (y_id, truy van cat <= max_truy_van cau, moi cau <= 200 ky tu) hoac None neu khong hop le:
    sai khoa / kieu, pham_vi la, 0 hoac > max_y y, loai la, y khong co truy van khong rong."""
    if not isinstance(d, dict) or d.get("pham_vi") not in PHAM_VI or not isinstance(d.get("y"), list):
        return None
    if not 1 <= len(d["y"]) <= max_y:
        return None
    ys = []
    for i, y in enumerate(d["y"], start=1):
        if not isinstance(y, dict):
            return None
        nd, tv, loai, tl = y.get("noi_dung"), y.get("truy_van"), y.get("loai"), y.get("trong_luat")
        if not isinstance(nd, str) or not nd.strip() or not isinstance(tv, list) or loai not in LOAI or not isinstance(tl, bool):
            return None
        tv = [t.strip()[:MAX_KY_TU_TRUY_VAN] for t in tv if isinstance(t, str) and t.strip()][:max_truy_van]
        if not tv:
            return None
        ys.append({"y_id": str(i), "noi_dung": nd.strip(), "truy_van": tv, "loai": loai, "trong_luat": tl})
    return {"pham_vi": d["pham_vi"], "y": ys}


def hieu(question, llm, max_y=4, max_truy_van=2):
    try:
        kh = hop_le_ke_hoach(_json(llm(SYSTEM_HIEU, user_hieu(question))), max_y, max_truy_van)
    except Exception:  # noqa: BLE001  (LLM loi / het thoi gian -> du phong)
        kh = None
    return (kh, False) if kh else (ke_hoach_du_phong(question), True)
