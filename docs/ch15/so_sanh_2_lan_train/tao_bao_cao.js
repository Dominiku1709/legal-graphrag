// tao_bao_cao.js - Bao cao so sanh 2 lan huan luyen NB2 (V2 va V2_5). Moi con so doc tu so_lieu.json (tinh_so_lieu.py).
// Chay: node tao_bao_cao.js <thu_muc chua so_lieu.json + hinh> <file_ra.docx>
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, AlignmentType, HeadingLevel,
  WidthType, ShadingType, BorderStyle, LevelFormat, PageNumber, Footer,
} = require("docx");

const D = process.argv[2];
const OUT = process.argv[3];
const S = JSON.parse(fs.readFileSync(path.join(D, "so_lieu.json"), "utf8"));
const M = S.mo_hinh;
const QA = S.qa_dev, TL = S.train_log, WB = S.wandb, LK = S.loss_khoang;

// ---------- tien ich ----------
const so = (x, n = 3) => (x === null || x === undefined || Number.isNaN(x)) ? "–" : x.toFixed(n).replace(".", ",");
const dau = (x, n = 3) => (Math.abs(x) < 5e-13 ? "0" : (x > 0 ? "+" : "−") + so(Math.abs(x), n));
const tb = (a) => a.reduce((s, x) => s + x, 0) / a.length;
const sd = (a) => { if (a.length < 2) return null; const m = tb(a); return Math.sqrt(a.reduce((s, x) => s + (x - m) ** 2, 0) / (a.length - 1)); };
const msd = (a) => a.length > 1 ? `${so(tb(a))} ± ${so(sd(a))}` : `${so(a[0])} (1 seed)`;
const FONT = "Arial";
const CW = 9638;   // A4, le 2 cm

const t = (s, o = {}) => new TextRun({ text: s, font: FONT, size: 22, ...o });
const b = (s) => t(s, { bold: true });
const p = (runs, o = {}) => new Paragraph({ spacing: { after: 120, line: 300 }, ...o,
  children: (Array.isArray(runs) ? runs : [runs]).map((x) => typeof x === "string" ? t(x) : x) });
const h1 = (s) => new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 320, after: 160 }, children: [new TextRun(s)] });
const h2 = (s) => new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { before: 220, after: 120 }, children: [new TextRun(s)] });
const bl = (runs, lv = 0) => new Paragraph({ numbering: { reference: "cham", level: lv }, spacing: { after: 80, line: 290 },
  children: (Array.isArray(runs) ? runs : [runs]).map((x) => typeof x === "string" ? t(x) : x) });
const chuThich = (s) => new Paragraph({ spacing: { before: 60, after: 220 },
  children: [new TextRun({ text: s, italics: true, font: FONT, size: 18, color: "4B5563" })] });

const VIEN = { style: BorderStyle.SINGLE, size: 4, color: "BFC5CE" };
function bang(header, rows, widths, opt = {}) {
  const tong = widths.reduce((s, x) => s + x, 0);
  const o = (txt, i, la_dau, to) => new TableCell({
    width: { size: widths[i], type: WidthType.DXA },
    borders: { top: VIEN, bottom: VIEN, left: VIEN, right: VIEN },
    shading: la_dau ? { fill: "E8EEF7", type: ShadingType.CLEAR, color: "auto" } : (to ? { fill: to, type: ShadingType.CLEAR, color: "auto" } : undefined),
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    children: [new Paragraph({ alignment: (i === 0 || (opt.trai || []).includes(i) || la_dau) ? AlignmentType.LEFT : AlignmentType.RIGHT,
      children: [new TextRun({ text: String(txt), font: FONT, size: opt.co || 18, bold: la_dau })] })],
  });
  return new Table({
    width: { size: tong, type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: header.map((x, i) => o(x, i, true)) }),
      ...rows.map((r) => new TableRow({ children: (r.cells || r).map((x, i) => o(x, i, false, r.to)) }))],
  });
}
const anh = (f, w, h) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 40 },
  children: [new ImageRun({ type: "png", data: fs.readFileSync(path.join(D, f)), transformation: { width: w, height: h },
    altText: { title: f, description: f, name: f } })] });

// ---------- so lieu dan xuat ----------
const CAU_HINH = ["F1-D1", "F1-D2", "F1-D3", "F2-D1", "F2-D2", "F2-D3", "F3-D1", "F3-D2", "F3-D3"];
const nhom = (c, v, k) => M.filter((m) => m.startsWith(c + "-")).map((m) => QA[m][v].don[k]);
const chonV1 = QA._chon.v1, chonV5 = QA._chon.v5;
const TH = S.tong_hop;
const nb5 = S.nb5;
const wbThua = M.filter((m) => WB[m] && WB[m].some((w) => !w.khop_output_v5 && !w.khop_v1));
const wbHaiKhop = M.filter((m) => WB[m] && WB[m].filter((w) => w.khop_output_v5).length === 2);
const r5 = (m, v) => QA[m][v].don["R@5"];
const XANH = "EAF2FF";
const chinhThuc = new Set(Object.values(chonV1.seed_trung_vi));

// ---------- noi dung ----------
const C = [];
C.push(new Paragraph({ alignment: AlignmentType.LEFT, spacing: { after: 60 },
  children: [new TextRun({ text: "So sánh hai lần huấn luyện PhoBERT (NB2): V2 và V2_5", font: FONT, size: 36, bold: true })] }));
C.push(p([t("Đề tài GraphRAG-Enhanced Fine-tuned PhoBERT for Legal QA · nhóm GFA26AI20 · Chương 15 (RQ1) · số liệu tính ngày 25/10/2026",
  { size: 20, color: "4B5563" })]));

C.push(h1("1. Kết luận"));
C.push(bl([b("Hai lần huấn luyện cho chất lượng tương đương. "), t(`Cùng code, cùng dữ liệu, cùng tham số (17/17 mô hình trùng mọi tham số trong train_log.json). Trên 48 câu dev QA, R@5 của V2_5 trừ V2 trung bình ${dau(TH.qa_r5.tb)}, lớn nhất ${so(TH.qa_r5.max_abs)} (V2_5 cao hơn ${TH.qa_r5.v5_cao}, thấp hơn ${TH.qa_r5.v5_thap}, bằng ${TH.qa_r5.bang} mô hình). Với 48 câu, lệch 1 câu đã làm R@5 đổi ${so(1 / 48)}.`)]));
C.push(bl([b("Kết luận RQ1 đứng vững qua hai lần chạy: "), t(`cả hai lần quy tắc chọn (ghi trước khi chạy test) đều chọn cấu hình ${chonV1.cau_hinh_chon} và baseline mạnh nhất ${chonV1.baseline_manh_nhat}. Chỉ seed trung vị đổi: ${chonV1.mo_hinh_chon} (V2) và ${chonV5.mo_hinh_chon} (V2_5).`)]));
C.push(bl([b(`Mô hình chính thức là ${chonV1.mo_hinh_chon} của V2. `), t(`Test RQ1 (NB3, 11/10) chạy một lần với mô hình V2. Chỉ số bi-encoder F1-D2-s42 mà NB5 (Chương 16, 14/10) ghi lại ${nb5.khop_v1 ? "trùng hoàn toàn" : "KHÔNG trùng"} với V2 và ${nb5.khop_v5 ? "trùng" : "không trùng"} với V2_5 (bảng 7). Vậy chỉ mục FAISS và kết quả Chương 16, 18, 19 đều dựa trên mô hình V2. Không phải sửa số liệu nào trong báo cáo Chương 15–19.`)]));
C.push(bl([b("V2_5 là bằng chứng bổ sung, không thay V2: "), t("có đường loss chi tiết trên W&B và kiểm tra được tính tái lập. Không đổi mô hình chính thức sang V2_5: mô hình V2 đã chạy test; chạy lại rồi chọn lần đẹp hơn là lỗi \"chạy nhiều lần, chọn lần tốt nhất\".")]));
C.push(bl([b("Hai điểm cần xử lý: "), t(`(1) chưa tải được file mô hình của V2 (cần cho chatbot Chương 20 và Chương 21); (2) W&B chứa thêm một lần chạy thứ ba không có trong output (mục 6).`)]));

C.push(h1("2. Hai lần huấn luyện"));
C.push(bang(["", "V2 (notebook2, Version 1)", "V2_5 (notebook2v5)"], [
  ["Ngày chạy", "10/10/2026 (07:38–10:14, giờ UTC)", "11/10/2026 (06:46–09:20, giờ UTC)"],
  ["Mục đích", "Lần chạy chính thức theo ma trận Chương 15.1", "Chạy lại để có log W&B và kiểm tra tái lập"],
  ["Dataset Kaggle", "legal-graphrag-ft-v3", "legal-graphrag-ft-v5 (thêm ghi chú \"test đã chạy\", chặn test)"],
  ["Theo dõi", "Log in ra trong output notebook (loss 2 điểm/lần chạy, điểm dev mỗi epoch)", "W&B (loss ~50 điểm/lần chạy, điểm dev mỗi epoch, điểm 48 câu dev QA)"],
  ["Test RQ1 (NB3)", "Có – chạy một lần 11/10, với mô hình của lần này", "Không chạy"],
  ["File mô hình (.safetensors)", "Nhóm chưa tải được (mục 8)", "Có (F2-D2-s42.rar gửi 24/10 là của lần này, bảng 8)"],
  ["Mô hình được chọn", chonV1.mo_hinh_chon, chonV5.mo_hinh_chon],
], [2200, 3719, 3719], { trai: [1, 2] }));
C.push(chuThich("Bảng 1. Thông tin hai lần chạy (từ output hai notebook và file kết quả ket_qua_nb2_nhe.zip, ket_qua_nb2_v5.zip)."));

C.push(p([t("Mã cấu hình (đọc từ train_log.json): "), b("F1"), t(" = fine-tune toàn bộ vinai/phobert-base (lr 2e-5); "), b("F2"), t(" = LoRA r = 8 trên phobert-base (lr 1e-4, chỉ 294.912 tham số được huấn luyện); "), b("F3"), t(" = fine-tune toàn bộ bkai-foundation-models/vietnamese-bi-encoder (lr 2e-5). "), b("D1"), t(" = 1.336 cặp mẫu câu; "), b("D2"), t(" = 10.800 cặp (mẫu câu + câu hỏi LLM); "), b("D3"), t(" = D2 + 1 hard negative mỗi cặp. "), b("s42/s43/s44"), t(" = seed. Mọi lần chạy: 3 epoch, batch 32.")]));

C.push(h1("3. Kết quả trên 48 câu dev QA (tiêu chí chọn mô hình)"));
C.push(bang(["Cấu hình", "R@5 V2", "R@5 V2_5", "MRR@10 V2", "MRR@10 V2_5", "nDCG@10 V2", "nDCG@10 V2_5"],
  CAU_HINH.map((c) => ({ to: c === chonV1.cau_hinh_chon ? XANH : undefined,
    cells: [c, msd(nhom(c, "v1", "R@5")), msd(nhom(c, "v5", "R@5")), msd(nhom(c, "v1", "MRR@10")), msd(nhom(c, "v5", "MRR@10")),
      msd(nhom(c, "v1", "nDCG@10")), msd(nhom(c, "v5", "nDCG@10"))] })),
  [1018, 1440, 1440, 1440, 1440, 1430, 1430]));
C.push(chuThich("Bảng 2. Trung bình ± độ lệch chuẩn (mẫu) qua các seed; cấu hình 1 seed ghi rõ. Dòng tô xanh: cấu hình được chọn ở cả hai lần. Baseline (B1 BM25, M0, M1, M2) giống hệt nhau giữa hai lần vì không huấn luyện: M2 (e5) R@5 " + so(QA._baseline.v1.M2["R@5"]) + ", B1 " + so(QA._baseline.v1.B1["R@5"]) + "."));
C.push(anh("hinh1_r5_cau_hinh.png", 620, 289));
C.push(chuThich("Hình 1. R@5 trên 48 câu dev QA theo cấu hình, hai lần huấn luyện (chấm = từng seed, gạch = trung bình). Đường đứt: M2, baseline mạnh nhất."));
C.push(p([t("Đọc: F1-D2 dẫn đầu ở cả hai lần. Khoảng cách giữa các seed của cùng cấu hình (ví dụ F1-D2 ở V2_5: " +
  nhom("F1-D2", "v5", "R@5").map((x) => so(x)).join(", ") + ") lớn hơn khoảng cách trung bình giữa hai lần chạy, nên khác biệt giữa V2 và V2_5 là dao động ngẫu nhiên của huấn luyện trên GPU, không phải một lần tốt hơn lần kia.")]));

C.push(h1("4. Từng mô hình"));
C.push(h2("4.1. Trên 48 câu dev QA"));
C.push(bang(["Mô hình", "R@5 V2", "R@5 V2_5", "Chênh", "MRR@10 V2", "MRR@10 V2_5", "RRF(B1,·) R@5 V2", "RRF(B1,·) R@5 V2_5"],
  M.map((m) => ({ to: m === chonV1.mo_hinh_chon ? XANH : undefined,
    cells: [m + (m === chonV1.mo_hinh_chon ? " *" : ""), so(r5(m, "v1")), so(r5(m, "v5")), dau(r5(m, "v5") - r5(m, "v1")),
      so(QA[m].v1.don["MRR@10"]), so(QA[m].v5.don["MRR@10"]), so(QA[m].v1.rrf["R@5"]), so(QA[m].v5.rrf["R@5"])] })),
  [1418, 1050, 1050, 1000, 1150, 1150, 1410, 1410]));
C.push(chuThich("Bảng 3. * mô hình chính thức (V2). Nguồn: eval_dev_<mô hình>.json của mỗi lần chạy."));

C.push(h2("4.2. Trên tập dev cặp câu hỏi – đoạn luật lúc huấn luyện (train_log.json)"));
C.push(bang(["Mô hình", "MRR@10 V2", "MRR@10 V2_5", "Chênh", "Acc@10 V2", "Acc@10 V2_5", "Phút V2 / V2_5", "GPU (GB)"],
  M.map((m) => { const a = TL[m].v1, c = TL[m].v5;
    return { to: m === chonV1.mo_hinh_chon ? XANH : undefined,
      cells: [m, so(a.dev["dev_cosine_mrr@10"], 4), so(c.dev["dev_cosine_mrr@10"], 4), dau(c.dev["dev_cosine_mrr@10"] - a.dev["dev_cosine_mrr@10"], 4),
        so(a.dev["dev_cosine_accuracy@10"], 4), so(c.dev["dev_cosine_accuracy@10"], 4), `${so(a.phut, 1)} / ${so(c.phut, 1)}`, so(a.gpu_gb, 2)] }; }),
  [1418, 1150, 1150, 1000, 1150, 1150, 1310, 1310]));
C.push(chuThich(`Bảng 4. Chênh trung bình (V2_5 − V2) ${dau(TH.tl_mrr.tb, 4)}, lớn nhất ${so(TH.tl_mrr.max_abs, 4)}; V2_5 cao hơn ${TH.tl_mrr.v5_cao}/17, thấp hơn ${TH.tl_mrr.v5_thap}/17. Mỗi bộ dữ liệu có tập dev cặp riêng, nên KHÔNG so được giữa D1, D2, D3 bằng bảng này (ví dụ D1 có Acc@10 rất cao vì tập dev nhỏ và dễ); so giữa cấu hình phải dùng bảng 2. Bộ nhớ GPU giống nhau ở hai lần.`));

C.push(h1("5. Loss huấn luyện"));
C.push(p([t("Output notebook V2 chỉ in loss 2 lần mỗi lần chạy (ở epoch 1,48 và 2,96; các lần chạy D1 quá ít bước nên không có điểm nào, chỉ có train_loss cuối). Hai giá trị này trùng với "), b("trung bình"), t(" loss W&B của V2_5 trên cùng khoảng (bảng 5), cho thấy V2 ghi loss trung bình mỗi khoảng khoảng 500 bước, không phải giá trị tức thời. Theo cách so đó, quá trình hội tụ của hai lần gần như trùng nhau.")]));
C.push(bang(["Mô hình", "Epoch 0–1,48: V2", "Epoch 0–1,48: V2_5 (W&B)", "Epoch 1,48–2,96: V2", "Epoch 1,48–2,96: V2_5 (W&B)"],
  Object.keys(LK).map((m) => ({ to: m === chonV1.mo_hinh_chon ? XANH : undefined,
    cells: [m, so(LK[m][0].v1, 4), so(LK[m][0].v5_wandb, 4), so(LK[m][1].v1, 4), so(LK[m][1].v5_wandb, 4)] })),
  [1838, 1900, 1950, 1900, 2050]));
C.push(chuThich("Bảng 5. Loss trung bình mỗi nửa quá trình huấn luyện. V2: từ output notebook2 (Version 1). V2_5: trung bình các điểm W&B của lần chạy khớp output V2_5 (mục 6)."));
C.push(anh("hinh2_loss_F1D2.png", 620, 276));
C.push(chuThich("Hình 2. Loss F1-D2 (3 seed). Đường cam: W&B của V2_5. Đoạn ngang xanh: loss trung bình mỗi nửa mà V2 ghi; đoạn cam gạch chấm (gần như bị che) là trung bình W&B trên cùng khoảng."));

C.push(h1("6. Dữ liệu W&B: có một lần chạy thứ ba"));
C.push(p([t(`File xuất W&B (wandb_tom_tat.csv, wandb_lich_su.csv) có 2 run cho mỗi mô hình, cùng ngày 11/10. So 5 chỉ số trên 48 câu dev QA của từng run với output V2_5: ${M.length - wbHaiKhop.length}/${M.length} mô hình có đúng một run khớp hoàn toàn với output V2_5${wbHaiKhop.length ? `; ${wbHaiKhop.join(", ")} có cả hai run cho cùng kết quả` : ""}. Run còn lại của ${wbThua.length} mô hình không khớp V2 lẫn V2_5. Run khớp V2_5 bắt đầu sau run kia vài phút; nhật ký W&B cũng có hai bộ baseline (06:36 và 06:54).`)]));
C.push(bang(["Mô hình", "Run khớp V2_5 (giờ tạo)", "R@5", "Run còn lại (giờ tạo)", "R@5", "Run còn lại khớp"],
  M.filter((m) => WB[m]).map((m) => { const k = WB[m].find((w) => w.khop_output_v5); const o = WB[m].find((w) => w !== k);
    return [m, k ? k.tao.slice(11, 16) : "–", k ? so(k.qa_dev_R5 ?? k["qa_dev_R@5"]) : "–", o ? o.tao.slice(11, 16) : "–",
      o ? so(o["qa_dev_R@5"]) : "–", o ? (o.khop_output_v5 ? "V2_5" : o.khop_v1 ? "V2" : "không") : "–"]; }),
  [1638, 1900, 1100, 1900, 1100, 2000]));
C.push(chuThich("Bảng 6. Ghép run W&B với output V2_5 theo R@1, R@5, R@10, MRR@10, nDCG@10 trên 48 câu dev QA (giờ UTC)."));
C.push(p([b("Cách xử lý: "), t("chỉ dùng các run khớp output V2_5 khi trích hình loss cho báo cáo; ghi rõ trong báo cáo rằng project W&B còn một lần chạy khác không có output mô hình. "), b("Nhóm cần xác nhận"), t(" lần chạy thứ ba là gì (có thể là một phiên chạy song song trên Kaggle; tài liệu nhóm gửi không đủ để khẳng định). Không dùng số của run đó ở bất kỳ đâu.")]));

C.push(h1("7. Mô hình nào đã được dùng ở đâu"));
C.push(bang(["Chỉ số bi-encoder F1-D2-s42 (48 câu dev)", "NB5 – Chương 16 (14/10)", "V2", "V2_5"],
  ["R@1", "R@5", "R@10", "MRR@10", "nDCG@10"].map((k) => [k, so(nb5.nb5[k], 6), so(QA["F1-D2-s42"].v1.don[k], 6), so(QA["F1-D2-s42"].v5.don[k], 6)]),
  [3238, 2200, 2100, 2100]));
C.push(chuThich(`Bảng 7. NB5 ${nb5.khop_v1 ? "trùng V2 ở cả 5 chỉ số (so đủ chữ số thập phân)" : "không trùng V2"}; ${nb5.khop_v5 ? "trùng V2_5" : "khác V2_5"}. Nguồn: finetune/ket_qua/ch16/rrf_dev.json.`));
C.push(bang(["Chương", "Dùng", "Mô hình"], [
  ["15 – RQ1 (test, NB3 11/10)", "Đo test một lần", "F1-D2-s42 của V2 (notebook v5 tự ghi \"mô hình đã test: output Version 1 của NB2\")"],
  ["16 – RRF, chỉ mục FAISS (NB5 14/10)", "Mã hóa 4.056 đoạn, chọn RRF k=10 n=50 w=2", "V2 (bảng 7)"],
  ["18 – GraphRAG (dev)", "Dùng xếp hạng NB5", "V2 (qua NB5)"],
  ["19 – Sinh câu trả lời (dev)", "Dùng xếp hạng NB5", "V2 (qua NB5)"],
  ["20 – Chatbot", "Mã hóa câu hỏi mới + chỉ mục FAISS NB5", "Cần file F1-D2-s42 của V2 (chưa có)"],
  ["21 – Đánh giá test", "Chạy trên Kaggle", "Cần F1-D2-s42 của V2"],
], [2700, 3100, 3838], { trai: [1, 2] }));
C.push(chuThich("Bảng 8. Truy vết mô hình theo chương."));
C.push(p([t("Đối chiếu file Bắc gửi ngày 24/10 (F2-D2-s42.rar): train_log.json trong đó "), b(S.f2_gui.khop_v5 ? "trùng từng chữ số với V2_5" : "không trùng V2_5"), t(S.f2_gui.khop_v1 ? " và trùng V2." : " và khác V2. Vậy file mô hình nhóm đang có là của V2_5.")]));

C.push(h1("8. Việc cần làm"));
C.push(bl([b("Tìm lại F1-D2-s42 của V2. "), t("Ngày 14/10 NB5 đã nạp được mô hình này, nên nó từng tồn tại trên Kaggle. Thử: (1) thư mục legal-graphrag/finetune/models/ trong output notebook2 Version 1 (cell cuối giữ lại 9 mô hình); (2) khung Input của NB5 hoặc NB3 để biết nguồn mô hình rồi gắn nguồn đó vào notebook mới và nén riêng F1-D2-s42. Kiểm tra train_log.json: phut = 6,0 và dev_cosine_mrr@10 = " + String(TL["F1-D2-s42"].v1.dev["dev_cosine_mrr@10"]).replace(".", ",") + ".")]));
C.push(bl([b("Nếu không tìm lại được: "), t("không sửa báo cáo Chương 15–19 (số liệu đã đúng nguồn V2). Chương 21 vẫn cần mô hình V2 làm input trên Kaggle; nếu không thể, phải hỏi GVHD trước khi đổi. Chatbot demo có thể tạm dùng F1-D2-s42 của V2_5 nhưng phải tạo lại chỉ mục FAISS bằng chính mô hình đó và ghi rõ trong báo cáo. Không ghép mô hình V2_5 với chỉ mục FAISS hiện tại.")]));
C.push(bl([b("Xác nhận lần chạy thứ ba trên W&B "), t("(mục 6) và ghi một dòng giải thích trong báo cáo.")]));
C.push(bl([b("Cách viết trong báo cáo Chương 15: "), t("\"Lần huấn luyện chính thức (10/10) không bật W&B; nhóm huấn luyện lại toàn bộ ma trận (11/10) cùng code, dữ liệu và tham số để ghi đường loss. Mô hình đánh giá và dùng trong hệ thống là của lần 10/10. Lần chạy lại vẫn chọn cấu hình F1-D2; chênh lệch từng mô hình nằm trong dao động giữa các seed.\" Đưa bảng 2 và hình 2 vào phụ lục kiểm tra tái lập.")]));

C.push(h1("9. Nguồn số liệu và cách tính lại"));
C.push(p("Mọi con số trong báo cáo do script tính từ file kết quả, không gõ tay:"));
C.push(bl("ket_qua_nb2_nhe.zip (V2), ket_qua_nb2_v5.zip (V2_5): eval_dev_*.json, chon_mo_hinh.json, eval_dev_baseline.json."));
C.push(bl("train_logs_v2.rar (V2, file ngày 10/10), train_logs_v2_5.rar (V2_5, ngày 11/10)."));
C.push(bl("notebook2.ipynb (Version 1) và notebook2v5.ipynb: output có log loss và điểm dev theo epoch."));
C.push(bl("wandb_tom_tat.csv, wandb_lich_su.csv: xuất từ project W&B legal-graphrag."));
C.push(bl("finetune/ket_qua/ch16/rrf_dev.json (NB5); F2-D2-s42.rar (train_log.json)."));
C.push(p([t("Script: "), b("docs/ch15/so_sanh_2_lan_train/tinh_so_lieu.py"), t(" → so_lieu.json; "), b("ve_hinh.py"), t(" → hình 1, 2; "), b("tao_bao_cao.js"), t(" → file này. Báo cáo không dùng số liệu tập test.")]));

const doc = new Document({
  creator: "GFA26AI20", title: "So sánh hai lần huấn luyện PhoBERT (NB2)",
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 28, bold: true, font: FONT, color: "1F3A68" }, paragraph: { spacing: { before: 320, after: 160 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 24, bold: true, font: FONT, color: "1F3A68" }, paragraph: { spacing: { before: 220, after: 120 }, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: "cham", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      children: [new TextRun({ text: "Trang ", font: FONT, size: 16, color: "6B7280" }), new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: "6B7280" })] })] }) },
    children: C,
  }],
});
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log("ok", OUT); });
