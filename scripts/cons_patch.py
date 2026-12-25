import os as _os;HERE=_os.path.dirname(_os.path.abspath(__file__));SITE=_os.path.join(HERE,'..','site');WORK=_os.environ.get('TQC_WORK','/tmp')  # repo-relative site, scratch dir from $TQC_WORK
p=f'{SITE}/index.html';s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a));s=s.replace(a,b)
tv=open(f'{HERE}/tierval.js',encoding='utf-8').read().strip()
i=s.index("let BT=null;const tkey=");j=s.index("function autoPlan(){",i)
cons=tv+"\n"+open(f'{HERE}/cons.js',encoding='utf-8').read()
s=s[:i]+cons+s[j:]
rep("const t=tt?.t||x.tier;return t?`<span title=\"Tier tốt nhất của bộ 3 này giữa các nguồn\" class=\"tier ${tcls(tt?.tv??x.tv)}\"","const t=tt?.t||x.tier;return t?`<span title=\"Tier đồng thuận giữa các nguồn: ${esc(tierWhy(tt))}\" class=\"tier ${tcls(tt?.tv??x.tv)}\"")
a=s[s.index("${x.tier?`<span>Tier ${esc(x.tier)}${(x.ott||trioTier(x))"):]
a=a[:a.index("'<span>Chưa có tier</span>')}")+len("'<span>Chưa có tier</span>')}")]
s=s.replace(a,"${(x.ott||trioTier(x))?`<span>Tier đồng thuận ${esc((x.ott||trioTier(x)).t)} (${(x.ott||trioTier(x)).tv.toFixed(2)}) từ ${(x.ott||trioTier(x)).n} nguồn: ${esc(tierWhy(x.ott||trioTier(x)))}</span>`:(x.tier?`<span>Tier ${esc(x.tier)}</span>`:'<span>Chưa có tier</span>')}")
rep("(Math.min(a.best,1.5)-Math.min(b.best,1.5))","((trioTier(a.heroes)?.tv??1.5)-(trioTier(b.heroes)?.tv??1.5))")
rep("const bt=g.best<9?'T'+g.best:'–';","const gt=trioTier(g.heroes);const bt=gt?gt.t:'–';")
rep("<span class=\"tier ${tcls(g.best<9?g.best:null)}\" title=\"Tier tốt nhất trong các nguồn\">","<span class=\"tier ${tcls(gt?.tv)}\" title=\"Tier đồng thuận: ${esc(tierWhy(gt))}\">")
rep("bộ 3 tướng lấy tier tốt nhất mà bất kỳ nguồn nào xếp (T0 → T0.5 → T0.8 → T1 → T2, chưa xếp tier đứng sau T1).","mỗi bộ 3 tướng có <b>tier đồng thuận</b>: mỗi nguồn góp tier tốt nhất của nó cho bộ đó (một nguồn chỉ tính một lần dù có nhiều biến thể), rồi lấy trung bình có trọng số: Doc tổng hợp S1 và Excel ×1, bài viết ngoài ×0,9, sgmdtx ×0,8, lubo ×0,6, tier tướng của Doc 2 ×0,5. Bộ chỉ có một nguồn yếu bị trừ thêm.")
rep("const SRCL=[","const SRCL=[['52pk: S1 最强五队总结 (Top 5 đội S1)','https://www.52pk.net/news/mljp3151.html','Xếp hạng 5 hệ đội S1, dùng làm nguồn tier ngoài'],['Tencent News: 5 đội S1 khuyên dùng','https://news.qq.com/rain/a/20240628A0AN3600','Đánh giá T0 cho Đồng Tước Cung, tỉ lệ thắng giữa các đội'],")
open(p,'w',encoding='utf-8').write(s)
print('patched')
