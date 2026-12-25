const STS=['Sợ Hãi','Kinh Sợ','Tước Vũ','Hết Kế','Hỗn Loạn','Khiêu Khích','Suy Yếu','Cạn Lương','Lũ Lụt','Hỏa Công','Bão Tố','Yêu Thuật','Chảy Máu'];
const CTRL=new Set(['Kinh Sợ','Tước Vũ','Hết Kế','Hỗn Loạn','Khiêu Khích','Suy Yếu','Cạn Lương']);
const typOf=t=>{t=String(t||'');return /Chỉ huy/i.test(t)?'Chỉ huy':/Bị động/i.test(t)?'Bị động':/Truy kích/i.test(t)?'Truy kích':/Chủ động/i.test(t)?'Chủ động':''};
function tagSk(desc){
 const s=String(desc||''),r={B:false,M:false,heal:false,red:false,app:[],pay:[],gen:false,buff:false,clean:false,own:false,prep:false,shield:false};
 r.B=/(\d+%|hệ số)[^.;]{0,30}binh đao|gây[^.;]{0,20}binh đao/i.test(s);
 r.M=/(\d+%|hệ số)[^.;]{0,30}mưu lược|gây[^.;]{0,20}mưu lược/i.test(s);
 r.heal=/hồi quân|hồi binh/i.test(s);
 r.shield=/Chống Đỡ/.test(s);
 r.red=/giảm[^.;]{0,30}sát thương (phải )?nhận|Chống Đỡ|Né Tránh/i.test(s);
 r.buff=/tăng[^.;]{0,50}(tỉ lệ phát động|Hội Tâm|Kỳ Mưu|Phá Giáp|Xem Thấu|sát thương gây ra|sát thương chiến pháp|tỉ lệ Chủ Động|Chủ Động)/i.test(s);
 r.clean=/x[oó]a[^.;]{0,20}(bất lợi|hiệu ứng)/i.test(s);
 r.own=/hai phe/i.test(s);r.prep=/Chuẩn bị 1 hiệp/i.test(s);
 for(const st of STS){const re=new RegExp(st,'g');let m;while((m=re.exec(s))){const pre=s.slice(Math.max(0,m.index-14),m.index);if(/(đang|đã|chưa) (có|bị) $/i.test(pre)){if(!r.pay.includes(st))r.pay.push(st)}else if(!r.app.includes(st))r.app.push(st)}}
 r.gen=/(nhận|có|dính)[^.;]{0,12}(trạng thái|hiệu ứng) bất (lợi|thường)/i.test(s)&&!/x[oó]a[^.;]{0,6}\d? ?(trạng thái|hiệu ứng) bất lợi/i.test(s);
 if(/Mục tiêu có hiệu ứng bất lợi|đang có trạng thái bất lợi/i.test(s))r.gen=true;
 return r;
}
const D=require(require('path').join(__dirname,'..','site','data.json'));
const splitSk=s=>String(s).split(/\s*\/\s*/).map(x=>x.trim()).filter(Boolean);
const tv=x=>{const n=(String(x.tier||'').match(/\d+(?:\.\d+)?/g)||[]).map(Number);return n.length?n.reduce((p,c)=>p+c,0)/n.length:null};
const HC=Object.fromEntries(D.HC.map(h=>[h.n,h]));const SC=Object.fromEntries(D.SC.map(s=>[s.n,s]));
const info={};
const get=(n,hero)=>{if(info[n])return info[n];const sc=SC[n];let d,t;if(sc){d=sc.d;t=sc.t}else{const h=Object.values(HC).find(h=>h.own===n);if(!h)return null;d=h.ownDesc;t=h.ownType;hero=h.n}
 const tg=tagSk(d);const amp=tg.app.includes('Sợ Hãi')||/(địch|mục tiêu)[^.;]{0,40}(tăng|thêm)[^.;]{0,20}sát thương (phải |mà )?(nhận|chịu)|nhận thêm[^.;]{0,12}sát thương/i.test(d);
 return info[n]={n,d,t:String(t||''),tg,amp,bB:/Hội Tâm|Phá Giáp/.test(d),bM:/Kỳ Mưu|Xem Thấu/.test(d),hero:sc?null:hero}};
function syn(a,b){const k=a.tg.app.filter(x=>b.tg.pay.includes(x));if(k.length)return 'st:'+k[0];if(a.tg.app.length&&b.tg.gen&&!b.tg.app.length)return 'gen:'+a.tg.app[0];
 if(a.amp&&!b.amp&&(b.tg.B||b.tg.M)&&/Chủ động|Truy kích/.test(b.t))return 'amp';
 if(a.bB&&b.tg.B&&!b.bB)return 'bB';if(a.bM&&b.tg.M&&!b.bM)return 'bM';return null}
const agg=new Map();let nl=0;
for(const x of D.L){const v=tv(x);if(v==null||v>0.5)continue;nl++;
 const sk=[];for(const h of x.heroes){const hc=HC[h.n];if(hc&&hc.own)sk.push(get(hc.own));for(const k of h.sk||[]){const o=splitSk(k)[0];const g=get(o);if(g)sk.push(g)}}
 const seen=new Set();
 for(const a of sk)for(const b of sk){if(!a||!b||a===b)continue;const s=syn(a,b);if(!s)continue;const key=a.n+'>'+b.n;if(seen.has(key))continue;seen.add(key);
  const e=agg.get(key)||{a:a.n,b:b.n,s,c:0,w:0,best:9};e.c++;e.w+=1/(v+0.5);e.best=Math.min(e.best,v);agg.set(key,e)}}
const arr=[...agg.values()].sort((p,q)=>q.w-p.w);
console.log('lineups',nl,'pairs',arr.length);
for(const e of arr.slice(0,40))console.log(e.w.toFixed(1),e.c,'T'+e.best,e.a,'->',e.b,e.s);
