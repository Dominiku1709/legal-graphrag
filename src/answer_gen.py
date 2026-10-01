# -*- coding: utf-8 -*-
"""
answer_gen.py - Sinh cau tra loi co trich dan (Chuong 19).
  build_prompt(...)      : prompt 4 phan (vai tro + quy tac, doan luat co ma, cau hoi, dinh dang)
  generate_llm(...)      : goi LLM (Anthropic). CHUA chay thu trong tai lieu (khong co API key).
  generate_extractive(...): cau tra loi "trich nguyen van" khong can LLM - dung de chay thu duong ong,
                           va lam phuong an du phong khi cau tra loi cua LLM khong qua kiem tra (Ch.19, muc 19.5)
"""
import os

REFUSAL = "Không tìm thấy căn cứ trong các văn bản mà hệ thống đang có để trả lời câu hỏi này."
DISCLAIMER = "Thông tin chỉ nhằm tra cứu, không thay thế tư vấn pháp lý."

SYSTEM = """Bạn là trợ lý tra cứu pháp luật Việt Nam về bảo vệ dữ liệu cá nhân và an ninh mạng.
QUY TẮC BẮT BUỘC:
1. CHỈ dùng thông tin trong các ĐOẠN LUẬT được cung cấp. Không dùng kiến thức bên ngoài.
2. Mỗi câu khẳng định phải kết thúc bằng mã căn cứ trong ngoặc vuông, ví dụ [L91_2025.D23.K1]. Chỉ dùng mã có trong ĐOẠN LUẬT.
3. Giữ nguyên các ĐIỀU KIỆN, NGOẠI LỆ và CON SỐ (thời hạn, mức phạt) đúng như đoạn luật. Không làm tròn, không đổi đơn vị.
4. Nếu các đoạn luật không đủ để trả lời, chỉ viết đúng câu: "{refusal}"
5. Trả lời bằng tiếng Việt, ngắn gọn, tối đa 6 câu. Không đưa lời khuyên ngoài nội dung văn bản.""".format(refusal=REFUSAL)


def build_prompt(question, context, as_of=None):
    """context: list {id, text, ly_do?}. Doan mo rong theo do thi duoc ghi chu ly do de LLM hieu vi sao co mat."""
    blocks = []
    for c in context:
        note = f" (được dẫn chiếu từ {c['ly_do']['hat_giong']})" if c.get("ly_do") else ""
        blocks.append(f"[{c['id']}]{note}\n{c['text']}")
    time_note = f"\nNgày áp dụng: {as_of}. Chỉ dùng quy định có hiệu lực vào ngày này." if as_of else ""
    user = f"ĐOẠN LUẬT:\n\n" + "\n\n".join(blocks) + f"\n\nCÂU HỎI: {question}{time_note}\n\nTRẢ LỜI:"
    return SYSTEM, user


def generate_llm(question, context, as_of=None, model="claude-sonnet-5", max_tokens=600):
    import anthropic
    system, user = build_prompt(question, context, as_of)
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    msg = client.messages.create(model=model, max_tokens=max_tokens, temperature=0,
                                 system=system, messages=[{"role": "user", "content": user}])
    return "".join(b.text for b in msg.content if b.type == "text").strip()


def generate_extractive(question, context, n=2):
    """Khong 'hieu' cau hoi: dua nguyen van n doan dau kem ma. Dung de thu duong ong va lam du phong an toan."""
    if not context:
        return REFUSAL
    parts = []
    for c in context[:n]:
        body = c["text"].split(" > ")[-1]            # bo phan duong dan ngu canh
        body = body.split(": ", 1)[-1] if body.startswith(("Khoản", "Điểm")) else body
        parts.append(f"{body.rstrip('.;')} [{c['id']}].")
    return "Theo các quy định liên quan: " + " ".join(parts)
