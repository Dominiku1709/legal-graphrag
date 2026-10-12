# -*- coding: utf-8 -*-
"""
answer_gen.py - Sinh cau tra loi co trich dan (Chuong 19).
  build_prompt(...)        : prompt cho he RAG (B1) va he de xuat (P): vai tro + 5 quy tac, doan luat co ma, cau hoi
  build_prompt_closed(...) : prompt cho baseline B0 "hoi thang LLM" (khong truy hoi) - cung quy tac trich ma de so sanh
  generate_llm(...)        : goi LLM qua llm_backends (Anthropic / Gemini / OpenAI / vLLM / Ollama)
  generate_extractive(...) : cau tra loi "trich nguyen van" khong can LLM - dung de chay thu duong ong,
                             va lam phuong an du phong khi cau tra loi cua LLM khong qua kiem tra (Ch.19, muc 19.5)
"""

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


def build_prompt_graphrag(question, ngu_canh):
    """Baseline 2 (Microsoft GraphRAG): ngu canh la bang Reports/Entities/Relationships/Sources do Local Search cua
    GraphRAG dung; ma doan luat nam trong ngoac vuong o dau moi dong cua Sources. CUNG SYSTEM voi RAG va he de xuat."""
    user = ("ĐOẠN LUẬT (ngữ cảnh do GraphRAG dựng: báo cáo cộng đồng, thực thể, quan hệ và đoạn nguồn; "
            "mã căn cứ là chuỗi trong ngoặc vuông ở đầu mỗi đoạn luật trong phần Sources):\n\n"
            f"{ngu_canh}\n\nCÂU HỎI: {question}\n\nTRẢ LỜI:")
    return SYSTEM, user


SYSTEM_CLOSED = """Bạn là trợ lý tra cứu pháp luật Việt Nam về bảo vệ dữ liệu cá nhân và an ninh mạng.
Hệ thống áp dụng các văn bản sau (mã văn bản: tên văn bản):
{danh_sach}
QUY TẮC BẮT BUỘC:
1. Trả lời theo hiểu biết của bạn về các văn bản trên.
2. Mỗi câu khẳng định phải kết thúc bằng mã căn cứ trong ngoặc vuông, dạng <mã văn bản>.D<số điều>[.K<số khoản>[.P<điểm>]], ví dụ [L91_2025.D23.K1] là khoản 1 Điều 23 của L91_2025; điểm đ viết là Pdd.
3. Giữ nguyên các ĐIỀU KIỆN, NGOẠI LỆ và CON SỐ (thời hạn, mức phạt). Không làm tròn, không đổi đơn vị.
4. Nếu không chắc chắn về căn cứ, chỉ viết đúng câu: "{refusal}"
5. Trả lời bằng tiếng Việt, ngắn gọn, tối đa 6 câu. Không đưa lời khuyên ngoài nội dung văn bản."""


def danh_sach_van_ban(docs):
    """docs: data/corpus/documents.json -> mot dong / van ban cho prompt B0. Chi van ban co toan van trong corpus
    (bo lop lich_su chi co metadata) - de B0, B1, P cung pham vi van ban."""
    return "\n".join(f"- {d['doc_id']}: {d['title']}" for d in docs if d.get("layer") != "lich_su")


def build_prompt_closed(question, docs, as_of=None):
    """Baseline B0: KHONG co doan luat; LLM tu nho. Cung quy tac trich ma de citation_check cham duoc."""
    system = SYSTEM_CLOSED.format(danh_sach=danh_sach_van_ban(docs), refusal=REFUSAL)
    time_note = f"\nNgày áp dụng: {as_of}." if as_of else ""
    return system, f"CÂU HỎI: {question}{time_note}\n\nTRẢ LỜI:"


def generate_llm(question, context, as_of=None, model="ollama:qwen3.5:4b", max_tokens=600, full=False):
    """Goi LLM voi prompt RAG. model dang '<cong>:<ten>' (xem llm_backends). full=True -> tra ve ca so token/thoi gian."""
    from llm_backends import call
    system, user = build_prompt(question, context, as_of)
    r = call(model if ":" in model else "anthropic:" + model, system, user, max_tokens)
    return r if full else r["text"]


def generate_extractive(question, context, n=2):
    """Khong 'hieu' cau hoi: dua nguyen van n doan dau kem ma. Dung de thu duong ong va lam du phong an toan."""
    if not context:
        return REFUSAL
    import re
    parts = []
    for c in context[:n]:
        body = c["text"].split(" > ")[-1]            # bo phan duong dan ngu canh
        body = body.split(": ", 1)[-1] if body.startswith(("Khoản", "Điểm", "Điều")) else body
        for sent in re.split(r"(?<=[.!?])\s+(?=[A-ZĐÀ-Ỹ])", body.strip()):   # moi cau deu mang ma -> khong co cau "mo coi"
            if sent.strip():
                parts.append(f"{sent.strip().rstrip('.;:')} [{c['id']}].")
    return "Theo các quy định liên quan: " + " ".join(parts)
