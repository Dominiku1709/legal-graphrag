"""Kappa giữa điểm Claude và điểm chấm mù trên 30 phiếu (NHÁP – Claude soạn).
Chạy: python scripts/tinh_kappa_mu30.py docs/ch21/phieu_cham_duyet_Bac.xlsx docs/ch21/phieu_cham_mu30_Minh.xlsx [docs/ch21/phieu_cham_mu30_Phuc.xlsx]
File thứ nhất chỉ dùng để lấy cột claude_* (điểm Claude). Ghi ra docs/ch21/phieu_cham_ket_qua_mu30.json (bị .gitignore chặn)."""
import sys, json, openpyxl
TC=['dung_noi_dung','giu_dieu_kien','trich_dan_ho_tro','tra_loi_dung_trong_tam']
def kw(a,b,k=3):
    n=len(a); O=[[0]*k for _ in range(k)]
    for x,y in zip(a,b): O[x][y]+=1
    ra=[sum(r) for r in O]; cb=[sum(O[i][j] for i in range(k)) for j in range(k)]
    w=lambda i,j:((i-j)**2)/((k-1)**2)
    num=sum(w(i,j)*O[i][j] for i in range(k) for j in range(k)); den=sum(w(i,j)*ra[i]*cb[j]/n for i in range(k) for j in range(k))
    return round(1-num/den,4) if den else None
def doc(p, pre=''):
    ws=openpyxl.load_workbook(p,data_only=True)['Cham']; h=[c.value for c in ws[1]]; ix={v:i for i,v in enumerate(h)}
    out={}
    for r in ws.iter_rows(min_row=2,values_only=True):
        if not r[ix['ma_phieu']]: continue
        v=[r[ix[pre+t]] for t in TC]
        if any(x not in (0,1,2) for x in v): sys.exit(f'{p}: phiếu {r[ix["ma_phieu"]]} chưa đủ điểm')
        out[r[ix['ma_phieu']]]=v
    return out
C=doc(sys.argv[1],'claude_'); H=[doc(p) for p in sys.argv[2:]]
P=sorted(H[0]); assert all(sorted(h)==P for h in H) and len(P)==30
kq={'n_phieu':30}
for i,t in enumerate(TC):
    c=[C[p][i] for p in P]; d={}
    for j,h in enumerate(H):
        x=[h[p][i] for p in P]
        d[f'kappa_claude_nguoi{j+1}']=kw(c,x); d[f'ty_le_trung_khop_claude_nguoi{j+1}']=round(sum(a==b for a,b in zip(c,x))/30,4)
    if len(H)==2:
        a=[H[0][p][i] for p in P]; b=[H[1][p][i] for p in P]; d['kappa_nguoi1_nguoi2']=kw(a,b)
    kq[t]=d
print(json.dumps(kq,ensure_ascii=False,indent=1))
json.dump(kq,open('docs/ch21/phieu_cham_ket_qua_mu30.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
