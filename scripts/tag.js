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
const d=require(require('path').join(__dirname,'..','site','data.json'));
const mysk=new Set(process.argv[2]?[]:[]);
const items=[];
for(const s of d.SC)items.push({n:s.n,d:s.d,t:s.t,tg:tagSk(s.d)});
for(const h of d.HC)if(h.own)items.push({n:h.own,d:h.ownDesc,t:h.ownType,hero:h.n,tg:tagSk(h.ownDesc)});
let st=0,gen=0;const ex=[];
for(const a of items)for(const b of items){if(a===b)continue;const k=a.tg.app.filter(x=>b.tg.pay.includes(x));if(k.length){st++;ex.push(a.n+' -> '+b.n+' ['+k+']')}}
for(const a of items)if(a.tg.app.length)gen++;
console.log(items.length,'status pairs',st,'appliers',gen,'gen payoffs',items.filter(i=>i.tg.gen).length);
console.log(ex.slice(0,40).join('\n'));
const cnt={};for(const i of items){for(const x of i.tg.app)cnt['app '+x]=(cnt['app '+x]||0)+1;for(const x of i.tg.pay)cnt['pay '+x]=(cnt['pay '+x]||0)+1}console.log(cnt);
console.log(items.filter(i=>i.tg.gen).map(i=>i.n).join(', '));
