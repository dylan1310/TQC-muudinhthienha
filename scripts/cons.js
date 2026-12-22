const tkey=x=>(x.heroes?x.heroes.map(h=>h.n):x).slice().sort().join('|');
const SW={doc1:1,xlsx:1,web:0.9,sg:0.8,lubo:0.6,doc2:0.5};
const SNAME={doc1:'Doc tổng hợp S1',xlsx:'Excel 25 đội',web:'bài viết ngoài',sg:'sgmdtx',lubo:'lubo.vn',doc2:'tier tướng (Doc 2)'};
const WEB=[[['Chu Du','Tiểu Kiều','Đại Kiều'],'T0','52pk: S1 Top 2 "Đồng Tước Cung"','https://www.52pk.net/news/mljp3151.html'],
[['Chu Du','Tiểu Kiều','Lỗ Túc'],'T0','52pk: biến thể Đồng Tước Cung','https://www.52pk.net/news/mljp3151.html'],
[['Chu Du','Tiểu Kiều','Tôn Quyền'],'T0','52pk: biến thể Đồng Tước Cung','https://www.52pk.net/news/mljp3151.html'],
[['Lưu Bị','Trương Phi','Hoàng Trung'],'T0','52pk: S1 Top 3 "Đào Viên Cung"','https://www.52pk.net/news/mljp3151.html'],
[['Từ Thứ','Chân Lạc','Viên Thiệu'],'T0.5','52pk: S1 Top 4','https://www.52pk.net/news/mljp3151.html'],
[['Lưu Bị','Trương Phi','Từ Thứ'],'T0.5','52pk: S1 Top 4 (Thục kiếm kỵ)','https://www.52pk.net/news/mljp3151.html'],
[['Gia Cát Lượng','Triệu Vân','Hoàng Nguyệt Anh'],'T0.5','52pk: S1 Top 5','https://www.52pk.net/news/mljp3151.html'],
[['Tào Tháo','Lữ Bố','Điêu Thuyền'],'T0.5','Tencent News: đội phản kích Lữ Bố','https://news.qq.com/rain/a/20240628A0AN3600'],
[['Triệu Vân','Gia Cát Lượng','Đổng Trác'],'T1','Tencent News: đội chỉ huy, dự phòng','https://news.qq.com/rain/a/20240628A0AN3600']];
let CT=null,HT=null;
const tLabel=v=>v==null?'–':v<=0.15?'T0':v<=0.4?'T0.3':v<=0.65?'T0.5':v<=0.9?'T0.8':v<=1.25?'T1':'T2';
function trioTier(x){
 if(!CT){CT={};HT={};
  TIERS.forEach(r=>{const v=r[0].startsWith('T0.8')?0.9:(parseFloat(r[0].replace('T',''))||0);r.slice(1).flat().forEach(n=>{if(HT[n]==null)HT[n]=v})});
  const add=(k,src,v,lab)=>{const c=(CT[k]??={by:{}});const b=c.by[src];if(!b)c.by[src]={v,lab,n:1};else{b.n++;if(v<b.v){b.v=v;b.lab=lab}}};
  for(const y of L){const v=tierVal(y);if(v!=null)add(tkey(y),y.src,v,y.tier)}
  for(const[h,t]of WEB)add(tkey(h),'web',tierVal({tv:0,tier:t}),t);
 }
 const k=tkey(x);const c=CT[k];if(!c)return null;
 if(c.v==null){const names=k.split('|');const hv=names.map(n=>HT[n]??1.2);const by={...c.by,doc2:{v:hv.reduce((a,b)=>a+b,0)/3,lab:names.map(n=>n+' '+(HT[n]!=null?tLabel(HT[n]):'?')).join(', ')}};
  let sw=0,sv=0;for(const[s0,b]of Object.entries(by)){sw+=SW[s0];sv+=SW[s0]*b.v}
  c.v=sv/sw+(sw-SW.doc2<1?0.15:0);c.by2=by;c.t=tLabel(c.v);c.n=Object.keys(c.by).length}
 return{tv:c.v,t:c.t,by:c.by2,n:c.n}
}
const tierWhy=tt=>tt?Object.entries(tt.by).map(([s0,b])=>`${SNAME[s0]}: ${s0==='doc2'?b.lab:b.lab+(b.n>1?' ×'+b.n:'')}`).join(' · '):'';
