# -*- coding: utf-8 -*-
"""Test P+ (pipeline_plus.LegalQAPlus) voi LLM gia, khong can GPU/Ollama.
  - Co tat (mac dinh): ngu canh va prompt GIONG HET LegalQA da chot tren 5 cau dev dau (chi de kiem tra code, khong bao cao).
  - Co bat: gop ngu canh theo thu tu cau con, bo trung, toi da toi_da_doan; prompt nhan cau hoi goc + SYSTEM_V3;
    cat theo num_ctx khong cat doan tang 1 cua cau con 1."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import llm_backends  # noqa: E402
import pipeline  # noqa: E402
import pipeline_plus  # noqa: E402
from query_rewrite import SYSTEM_TACH  # noqa: E402

DEV5 = [json.loads(x) for x in open(ROOT / "data/qa/qa_dev.jsonl", encoding="utf-8") if x.strip()][:5]
CFG = {**pipeline.cau_hinh_phan_iv("F1-D2-s42"), "dense_model": None, "dense_index": None, "generator": "llm", "log": None}
Q2 = "Doanh nghiệp để rò rỉ dữ liệu người dùng thì báo cơ quan nào, mức xử phạt ra sao?"
CAU_CON = ["Thông báo vi phạm bảo vệ dữ liệu cá nhân cho cơ quan nào?", "Mức phạt hành vi làm lộ dữ liệu cá nhân?"]


@pytest.fixture(scope="module")
def he():
    return pipeline.LegalQA(CFG)          # BM25 (khong can PhoBERT) - du de so sanh hai lop tren cung chi muc


def llm_gia(ghi):
    """Ghi lai (system, user) moi lan goi; tach cau -> JSON 2 cau con; sinh -> trich ma dau tien trong ngu canh."""
    def call(model, system, user, max_tokens=600):
        ghi.append((system, user))
        if system == SYSTEM_TACH:
            t = json.dumps({"cau_con": CAU_CON}, ensure_ascii=False)
        else:
            m = re.search(r"^\[([A-Za-z0-9_.]+)\]", user.split("ĐOẠN LUẬT:", 1)[-1].strip(), re.M)
            t = f"Có [{m.group(1)}]." if m else "Không tìm thấy."
        return {"text": t, "in_tok": len(user) // 3, "out_tok": 5, "ms": 1.0, "tham_so": {"gia": True}}
    return call


def test_co_tat_giong_het_legalqa(he, monkeypatch):
    plus = pipeline_plus.LegalQAPlus.tu(he)
    assert plus.cfg["tach_cau"] is False and plus.cfg["prompt"] == "v2"
    for q in DEV5:
        a, b = [], []
        monkeypatch.setattr(llm_backends, "call", llm_gia(a))
        ra = he.answer(q["question"], as_of=q.get("as_of"))
        monkeypatch.setattr(llm_backends, "call", llm_gia(b))
        rb = plus.answer(q["question"], as_of=q.get("as_of"))
        assert ra["context"] == rb["context"], q["qid"]
        assert a == b and a, q["qid"]                             # prompt (system, user) moi lan goi giong het
        assert ra["answer"] == rb["answer"] and "p_plus" not in rb


def test_khoi_tao_rieng_co_tat_giong_het(he):
    plus = pipeline_plus.LegalQAPlus(CFG)
    for q in DEV5:
        assert he.retrieve(q["question"], q.get("as_of"))[1] == plus.retrieve(q["question"], q.get("as_of"))[1], q["qid"]


def test_co_bat_gop_ngu_canh_va_prompt_cau_goc(he, monkeypatch):
    ghi = []
    monkeypatch.setattr(llm_backends, "call", llm_gia(ghi))
    plus = pipeline_plus.LegalQAPlus.tu(he, tach_cau=True, prompt="v3")
    r = plus.answer(Q2)
    pp = r["p_plus"]
    assert pp["cau_con"] == CAU_CON and (pp["m"], pp["e"]) == (3, 2)
    ids = [c["id"] for c in r["context"]]
    assert len(ids) == len(set(ids)) <= 12
    so = [c["cau_con"] for c in r["context"]]
    assert so == sorted(so) and so[0] == 1                         # theo thu tu cau con
    # ngu canh cua tung cau con = build_context(m=3, e=2) cua cau con do, bo doan da co o cau truoc
    ky_vong, da_co = [], set()
    for i, cq in enumerate(CAU_CON, start=1):
        ii = pipeline.analyze(cq)
        for c in pipeline.build_context(ii["text_truy_hoi"], he.first_stage, he.g, he.ids, he.status_at(r["as_of"]),
                                        ii["refs"] + ([x for x in pipeline.analyze(Q2)["refs"] if x not in ii["refs"]] if i == 1 else []),
                                        m=3, e=2, n_seed=he.cfg["n_seed"], cfg={"only_valid": True, **he.cfg.get("do_thi", {})},
                                        entities=ii.get("entities", ())):
            if c["id"] not in da_co:
                da_co.add(c["id"])
                ky_vong.append(c["id"])
    assert ids == ky_vong[:12]
    sinh = [(s, u) for s, u in ghi if s != SYSTEM_TACH]
    assert sinh and sinh[0][0] == pipeline_plus.SYSTEM_V3
    assert "CÂU HỎI: " + pipeline.analyze(Q2)["text_norm"] in sinh[0][1]     # prompt sinh nhan cau hoi GOC
    khoi = "CÁC Ý CẦN TRẢ LỜI:\n" + "\n".join(f"{k}. {y}" for k, y in enumerate(CAU_CON, start=1))
    assert khoi + "\n\nCÂU HỎI: " in sinh[0][1]                       # khoi cac y, ngay truoc CÂU HỎI, dung thu tu
    lan = r["usage"]["lan_goi"][0]
    assert lan["ky_tu_prompt"] == len(sinh[0][0]) + len(sinh[0][1]) and lan["token_uoc_luong"] > 0


def test_toi_da_doan(he, monkeypatch):
    monkeypatch.setattr(llm_backends, "call", llm_gia([]))
    r = pipeline_plus.LegalQAPlus.tu(he, tach_cau=True, toi_da_doan=4).answer(Q2)
    assert len(r["context"]) == 4


def test_cat_theo_num_ctx_giu_tang1_cau_con_dau(he, monkeypatch):
    monkeypatch.setattr(llm_backends, "call", llm_gia([]))
    day_du = pipeline_plus.LegalQAPlus.tu(he, tach_cau=True).retrieve(Q2)[1]
    monkeypatch.setenv("OLLAMA_NUM_CTX", "1200")                 # ngan sach rat nho -> phai cat
    info, ctx_ids, _ = pipeline_plus.LegalQAPlus.tu(he, tach_cau=True).retrieve(Q2)
    giu = [c["id"] for c in ctx_ids]
    bi_cat = info["p_plus"]["doan_bi_cat"]
    assert bi_cat and set(giu) | set(bi_cat) == {c["id"] for c in day_du}
    assert all(c["id"] in giu for c in day_du if c["cau_con"] == 1 and c["nguon"] == "tang1")
    vt = {c["id"]: i for i, c in enumerate(day_du)}
    assert [vt[x] for x in bi_cat] == sorted((vt[x] for x in bi_cat), reverse=True)   # cat tu cuoi danh sach


def llm_mt(ghi, stop=None, out_tok=5):
    """LLM gia ghi max_tokens moi lan goi sinh (khong tinh lan tach cau); stop / out_tok gia lap ly do dung."""
    goc = llm_gia([])

    def call(model, system, user, max_tokens=600):
        r = goc(model, system, user, max_tokens)
        if system != SYSTEM_TACH:
            ghi.append(max_tokens)
            r = {**r, "out_tok": out_tok, **({"stop": stop} if stop is not None else {})}
        return r
    return call


def test_max_tokens_p_600_p_plus_900(he, monkeypatch):
    p, tat, bat = [], [], []
    monkeypatch.setattr(llm_backends, "call", llm_mt(p))
    he.answer(Q2)
    monkeypatch.setattr(llm_backends, "call", llm_mt(tat))
    r_tat = pipeline_plus.LegalQAPlus.tu(he).answer(Q2)
    monkeypatch.setattr(llm_backends, "call", llm_mt(bat))
    r = pipeline_plus.LegalQAPlus.tu(he, tach_cau=True, prompt="v3").answer(Q2)
    assert set(p) == set(tat) == {600} and set(bat) == {900}
    assert "max_tokens" not in r_tat["usage"]                       # co tat: usage giong het P
    assert r["usage"]["max_tokens"] == 900 and r["p_plus"]["max_tokens"] == 900
    assert all(u["max_tokens"] == 900 for u in r["usage"]["lan_goi"])


@pytest.mark.parametrize("stop, out_tok, ky_vong", [("length", 900, True), ("stop", 120, False),
                                                    (None, 900, True), (None, 120, False)])
def test_co_bi_cat_max_tokens(he, monkeypatch, stop, out_tok, ky_vong):
    monkeypatch.setattr(llm_backends, "call", llm_mt([], stop=stop, out_tok=out_tok))
    r = pipeline_plus.LegalQAPlus.tu(he, tach_cau=True, prompt="v3").answer(Q2)
    assert r["usage"]["bi_cat_max_tokens"] is ky_vong and r["p_plus"]["bi_cat_max_tokens"] is ky_vong
    assert r["usage"]["lan_goi"][0]["bi_cat_max_tokens"] is ky_vong


def test_v3_khong_tach_cau_khong_co_khoi_cac_y(he, monkeypatch):
    ghi = []
    monkeypatch.setattr(llm_backends, "call", llm_gia(ghi))
    pipeline_plus.LegalQAPlus.tu(he, prompt="v3").answer(Q2)
    assert ghi and all("CÁC Ý CẦN TRẢ LỜI" not in u for _, u in ghi)


def llm_sinh(tra_loi_dau, tra_loi_lai, ghi):
    """LLM gia: tach cau -> CAU_CON; sinh lan thuong -> tra_loi_dau; prompt co GHI_CHU_CO_NGU_CANH -> tra_loi_lai.
    "{ma}" duoc thay bang ma doan dau tien trong ngu canh."""
    def call(model, system, user, max_tokens=600):
        if system == SYSTEM_TACH:
            t = json.dumps({"cau_con": CAU_CON}, ensure_ascii=False)
        else:
            ghi.append(user)
            ma = re.search(r"^\[([A-Za-z0-9_.]+)\]", user.split("ĐOẠN LUẬT:", 1)[-1].strip(), re.M).group(1)
            t = (tra_loi_lai if pipeline_plus.GHI_CHU_CO_NGU_CANH in user else tra_loi_dau).replace("{ma}", ma)
        return {"text": t, "in_tok": 100, "out_tok": 10, "ms": 1.0, "tham_so": {"gia": True}}
    return call


KQD = "Các văn bản không quy định về thông báo khi làm lộ dữ liệu."


def test_khong_trich_khi_co_ngu_canh_sinh_lai_co_ma(he, monkeypatch):
    ghi = []
    monkeypatch.setattr(llm_backends, "call", llm_sinh(KQD, "Có, phải thông báo [{ma}].", ghi))
    r = pipeline_plus.LegalQAPlus.tu(he, tach_cau=True, prompt="v3").answer(Q2)
    assert len(ghi) == 2 and pipeline_plus.GHI_CHU_CO_NGU_CANH not in ghi[0] and pipeline_plus.GHI_CHU_CO_NGU_CANH in ghi[1]
    assert r["trang_thai"] == "tra_loi" and r["check"]["trich_dan"] and r["tries"] == 2
    assert r["first"]["answer"] == KQD                                # ban nhap dau van giu de doi chieu
    assert r["p_plus"]["khong_trich_khi_co_ngu_canh"] and r["p_plus"]["sinh_lai_co_ma"]
    assert len(r["usage"]["lan_goi"]) == 2 and r["usage"]["in_tok"] == 200
    assert r["usage"]["lan_goi"][1]["ghi_chu_co_ngu_canh"] is True
    assert all(c[0] != pipeline_plus.CANH_BAO_KHONG_TRICH for c in r["check"]["canh_bao"])


def test_khong_trich_sinh_lai_van_khong_co_ma(he, monkeypatch):
    ghi = []
    monkeypatch.setattr(llm_backends, "call", llm_sinh(KQD, KQD, ghi))
    r = pipeline_plus.LegalQAPlus.tu(he, tach_cau=True, prompt="v3").answer(Q2)
    assert len(ghi) == 2 and r["context"]
    assert r["trang_thai"] == "tu_choi" and not r["check"]["trich_dan"]
    assert r["answer"].startswith(KQD) and r["tries"] == 1               # giu ket qua lan dau
    assert any(c[0] == pipeline_plus.CANH_BAO_KHONG_TRICH for c in r["check"]["canh_bao"])
    assert r["p_plus"]["khong_trich_khi_co_ngu_canh"] and not r["p_plus"]["sinh_lai_co_ma"]
    assert len(r["usage"]["lan_goi"]) == 2


def test_co_ma_va_cau_khong_quy_dinh_la_tra_loi_khong_sinh_lai(he, monkeypatch):
    ghi = []
    monkeypatch.setattr(llm_backends, "call", llm_sinh("Có, phải thông báo [{ma}]. " + KQD, "khong dung", ghi))
    r = pipeline_plus.LegalQAPlus.tu(he, tach_cau=True, prompt="v3").answer(Q2)
    assert len(ghi) == 1 and r["trang_thai"] == "tra_loi"
    assert not r["p_plus"]["khong_trich_khi_co_ngu_canh"] and r["p_plus"]["cau_khong_quy_dinh"] == [KQD]


def test_system_v3_chi_dung_cau_khong_quy_dinh_cho_tung_y():
    assert "CHỈ dùng cho từng ý không có đoạn luật nào liên quan" in pipeline_plus.SYSTEM_V3
    assert "Không dùng câu này để kết luận cho cả câu hỏi" in pipeline_plus.SYSTEM_V3
    assert "PHẢI nêu quy định đó kèm mã" in pipeline_plus.SYSTEM_V3


def test_system_v3_gioi_han_so_cau():
    assert "mỗi ý tối đa 3 câu, toàn bộ câu trả lời tối đa 9 câu" in pipeline_plus.SYSTEM_V3


def test_mau_khong_quy_dinh():
    t = "Phải báo trong 72 giờ [L91_2025.D23.K1]. Các văn bản không quy định về bồi thường cho khách hàng."
    assert pipeline_plus.cau_khong_quy_dinh(t) == ["Các văn bản không quy định về bồi thường cho khách hàng."]
    assert pipeline_plus.MAU_KHONG_QUY_DINH in pipeline_plus.SYSTEM_V3


@pytest.mark.skipif(not (ROOT / "finetune/models/F1-D2-s42/model.safetensors").exists()
                    or not (ROOT / "data/qa_bo_sung/qa_moi.jsonl").exists(),
                    reason="may khong co mo hinh / tep rieng trong danh sach chot")
def test_khong_sua_file_da_chot():
    import subprocess
    r = subprocess.run([sys.executable, "-s", str(ROOT / "scripts/ma_bam_chot.py"), "--kiem"], capture_output=True, text=True,
                       encoding="utf-8", cwd=ROOT)
    assert r.returncode == 0, r.stdout[-500:]
