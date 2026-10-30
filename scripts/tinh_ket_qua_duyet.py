"""Tính kết quả chấm người theo cách "AI chấm, người duyệt" (NHÁP – Claude soạn 30/10/2026).
Chạy SAU khi Bắc và Phúc nộp phiếu duyệt và đã băm phiếu:
  python scripts/tinh_ket_qua_duyet.py docs/ch21/phieu_cham_duyet_Bac.xlsx docs/ch21/phieu_cham_duyet_Phuc.xlsx docs/ch21/phieu_cham_khoa.json
(kết quả ghi ra docs/ch21/phieu_cham_ket_qua_duyet.json – tên bắt đầu bằng phieu_cham nên đã bị .gitignore chặn)
Điểm cuối của mỗi người: dong_y_ca_4 = C -> lấy điểm Claude; K -> lấy 4 cột diem_sua_*.
Điểm dùng cho kết luận = trung bình hai người duyệt. Điểm Claude gốc chỉ dùng để tính tỷ lệ sửa và kappa Claude–người."""
import sys, json, random
import openpyxl
TC=['dung_noi_dung','giu_dieu_kien','trich_dan_ho_tro','tra_loi_dung_trong_tam']

def kappa_w(a,b,k=3):  # kappa có trọng số bậc hai, giống src/human_eval.py
    n=len(a); O=[[0]*k for _ in range(k)]
    for x,y in zip(a,b): O[x][y]+=1
    ra=[sum(r) for r in O]; cb=[sum(O[i][j] for i in range(k)) for j in range(k)]
    w=lambda i,j:((i-j)**2)/((k-1)**2)
    num=sum(w(i,j)*O[i][j] for i in range(k) for j in range(k))
    den=sum(w(i,j)*ra[i]*cb[j]/n for i in range(k) for j in range(k))
    return 1-num/den if den else float('nan')

def doc(path):
    ws=openpyxl.load_workbook(path,data_only=True)['Cham']
    h=[c.value for c in ws[1]]; ix={v:i for i,v in enumerate(h)}
    out={}; loi=[]
    for r in ws.iter_rows(min_row=2,values_only=True):
        p=r[ix['ma_phieu']]
        if not p: continue
        cl=[int(r[ix['claude_'+t]]) for t in TC]
        dy=(r[ix['dong_y_ca_4 (C/K)']] or '').strip().upper()
        if dy=='C': cuoi=cl
        elif dy=='K':
            cuoi=[r[ix['diem_sua_'+t]] for t in TC]
            if any(v not in (0,1,2) for v in cuoi): loi.append(f'{p}: K nhưng thiếu/sai diem_sua'); continue
        else: loi.append(f'{p}: chưa ghi C/K'); continue
        out[p]={'claude':cl,'cuoi':[int(v) for v in cuoi],'sua':dy=='K'}
    return out, loi

def boot(diff, B=2000, seed=42):
    rnd=random.Random(seed); n=len(diff); m=[]
    for _ in range(B): m.append(sum(diff[rnd.randrange(n)] for _ in range(n))/n)
    m.sort(); return sum(diff)/n, m[int(.025*B)], m[int(.975*B)-1]

def main(f1,f2,fk,out='docs/ch21/phieu_cham_ket_qua_duyet.json'):
    A,la=doc(f1); B,lb=doc(f2)
    if la or lb:
        print('PHIẾU CHƯA ĐỦ:'); [print(' ',x) for x in la+lb]; sys.exit(1)
    key=json.load(open(fk)); P=sorted(set(A)&set(B)); assert len(P)==200, len(P)
    kq={'n_phieu':len(P)}
    for ten,X in [('nguoi_1',A),('nguoi_2',B)]:
        kq[f'ty_le_phieu_sua_{ten}']=round(sum(X[p]['sua'] for p in P)/len(P),4)
    for i,t in enumerate(TC):
        a=[A[p]['cuoi'][i] for p in P]; b=[B[p]['cuoi'][i] for p in P]; c=[A[p]['claude'][i] for p in P]
        kq[t]={'kappa_nguoi1_nguoi2':round(kappa_w(a,b),4),
               'kappa_claude_nguoi1':round(kappa_w(c,a),4),
               'kappa_claude_nguoi2':round(kappa_w(c,b),4),
               'ty_le_diem_bi_sua_nguoi1':round(sum(x!=y for x,y in zip(c,a))/len(P),4),
               'ty_le_diem_bi_sua_nguoi2':round(sum(x!=y for x,y in zip(c,b))/len(P),4)}
        # điểm cuối = TB hai người; so P và B1 theo cặp câu hỏi
        he={}
        for p in P:
            k=key[p]; he.setdefault(k['qid'],{})[k['file']]=(A[p]['cuoi'][i]+B[p]['cuoi'][i])/2
        cap=[(v['e2e_P_test.jsonl'],v['e2e_B1_test.jsonl']) for v in he.values() if 'e2e_P_test.jsonl' in v and 'e2e_B1_test.jsonl' in v]
        d=[x-y for x,y in cap]; m,lo,hi=boot(d)
        kq[t].update({'n_cau':len(cap),'tb_P':round(sum(x for x,_ in cap)/len(cap),4),'tb_B1':round(sum(y for _,y in cap)/len(cap),4),
                      'chenh_P_tru_B1':round(m,4),'ci95':[round(lo,4),round(hi,4)]})
    print(json.dumps(kq,ensure_ascii=False,indent=1))
    json.dump(kq,open(out,'w',encoding='utf-8'),ensure_ascii=False,indent=1); print('Đã ghi',out)

if __name__=='__main__': main(*sys.argv[1:5])
