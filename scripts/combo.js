/* ---------- Kiến thức: chiến pháp & combo ---------- */
const PRIN=[
['Chọn một hệ sát thương chính','Binh đao tính theo Võ Lực và bị Thống Lĩnh của địch giảm trừ; mưu lược tính theo Trí Lực và bị Trí Lực của địch giảm trừ. Hội Tâm, Phá Giáp chỉ tăng binh đao; Kỳ Mưu, Xem Thấu chỉ tăng mưu lược. Buff khác hệ với đòn chính là phí một ô chiến pháp.'],
['Hạ chỉ số địch trước khi dồn sát thương','Lũ Lụt (−20 Thống) mở đường cho binh đao, Hỏa Công (−15 Trí) mở đường cho mưu lược, Bão Tố (−30 Tốc) giúp phe mình ra đòn trước. Người đặt trạng thái nên có Tốc cao hơn người gây sát thương chính.'],
['Khuếch đại rồi mới đánh','Sợ Hãi (địch nhận thêm 10% sát thương) và các chiến pháp "tăng sát thương địch phải nhận" chỉ có giá trị khi đòn lớn đến sau. Đặt chúng ở chỉ huy, bị động hoặc trên tướng nhanh.'],
['Đặt trạng thái, rồi ăn theo trạng thái','Nhiều chiến pháp mạnh hơn khi mục tiêu "đang có" một trạng thái. Đội cần ít nhất một nguồn đặt ổn định (chỉ huy, bị động, hoặc chủ động tỉ lệ cao) thì phần ăn theo mới phát huy đều. Bảng bên dưới ghép sẵn các cặp này.'],
['Khống chế đúng đối thủ','Hết Kế khắc đội dựa chiến pháp chủ động; Tước Vũ Khí khắc đội đánh thường và truy kích; Cạn Lương khắc đội hồi binh; Suy Yếu cắt 70% sát thương cuối của tướng gánh đội địch.'],
['Truy kích cần đánh thường','Truy kích chỉ chạy sau đánh thường, nên đi cùng Liên Kích hoặc chiến pháp tăng số lần đánh thường, và rất sợ Tước Vũ Khí, Kinh Sợ.'],
['Bền để kéo dài 8 hiệp','Đảo Qua, Công Tâm hồi binh theo sát thương gây ra; hàng trước cần giảm sát thương nhận hoặc Chống Đỡ; Tỉnh Táo giúp miễn khống chế. Đội càng nhiều hiệp sống sót thì các combo trên càng chạy nhiều lần.']];
const STW={'Tước Vũ':'Tước Vũ Khí'};
let comboOnlyMine=true;
function comboPool(){
 const it=[];
 for(const s of SCAT)it.push({n:s.n,d:s.d,t:typOf(s.t),cnt:s.cnt||0,tg:tagSk(s.d),mine:mysk.has(s.n)});
 for(const h of HCAT)if(h.own)it.push({n:h.own,d:h.ownDesc,t:typOf(h.ownType),cnt:h.cnt||0,hero:h.n,tg:tagSk(h.ownDesc),mine:owned.has(h.n)});
 for(const i of it){const d=String(i.d);i.amp=/Sợ Hãi/.test(i.tg.app.join())||/(địch|mục tiêu)[^.;]{0,40}(tăng|thêm)[^.;]{0,20}sát thương (phải |mà )?(nhận|chịu)|nhận thêm[^.;]{0,12}sát thương/i.test(d);
  i.bB=/Hội Tâm|Phá Giáp/.test(d)&&/tăng|nhận|có/i.test(d);i.bM=/Kỳ Mưu|Xem Thấu/.test(d)&&/tăng|nhận|có/i.test(d);}
 return it;
}
function skChip(i){const lab=i.hero?`${esc(i.n)} <small>(tự mang ${esc(i.hero)})</small>`:esc(i.n);return `<span class="ck${i.mine?' mine':''}" title="${esc(i.d)}">${lab}</span>`}
function renderCombo(){
 const w=$('combo');if(!w)return;
 const P=comboPool(),use=P.filter(i=>!comboOnlyMine||i.mine);
 const top=(a,k)=>a.sort((x,y)=>(y.mine-x.mine)||(y.cnt-x.cnt)).slice(0,k);
 const ROLES=[
  ['Đặt trạng thái lên địch',i=>i.tg.app.length,'Mở combo. Nên đặt ở chỉ huy, bị động, hoặc trên tướng Tốc cao.'],
  ['Ăn theo trạng thái',i=>i.tg.pay.length||i.tg.gen,'Chỉ mạnh khi đội có người đặt trạng thái trước.'],
  ['Khuếch đại sát thương',i=>i.amp,'Tăng sát thương địch phải nhận. Đi trước đòn chính.'],
  ['Buff binh đao (Hội Tâm, Phá Giáp)',i=>i.bB,'Chỉ hợp đội đánh binh đao.'],
  ['Buff mưu lược (Kỳ Mưu, Xem Thấu)',i=>i.bM,'Chỉ hợp đội đánh mưu lược.'],
  ['Hồi binh',i=>i.tg.heal,'Giúp đội trụ đủ 8 hiệp.'],
  ['Giảm sát thương, Chống Đỡ',i=>i.tg.red,'Cho hàng trước hoặc tướng gánh.']];
 const roles=ROLES.map(([t,f,why])=>{const a=top(use.filter(f),comboOnlyMine?40:14);return `<tr><td><b>${t}</b><div class="note">${why}</div></td><td>${a.length?a.map(skChip).join(''):'<span class="note">Chưa có trong kho.</span>'}</td></tr>`}).join('');
 // status map
 const gl=Object.fromEntries(GLOSS);
 const sts=STS.map(st=>{const ap=P.filter(i=>i.tg.app.includes(st)),pa=P.filter(i=>i.tg.pay.includes(st));return{st,ap,pa,m:ap.some(i=>i.mine)&&pa.some(i=>i.mine)}}).filter(o=>o.ap.length&&o.pa.length).sort((a,b)=>b.m-a.m);
 const stHtml=sts.map(o=>`<div class="stc${o.m?' ok':''}"><h4>${esc(o.st)}${o.m?' <span class="lb lb-ok">Bạn ráp được</span>':''}</h4><p class="note">${esc(gl[STW[o.st]||o.st]||'')}</p><div class="ckl"><b>Đặt</b>${top(o.ap,8).map(skChip).join('')}</div><div class="ckl"><b>Ăn theo</b>${top(o.pa,8).map(skChip).join('')}</div></div>`).join('');
 const gen=P.filter(i=>i.tg.gen);
 const genHtml=`<div class="stc${gen.some(i=>i.mine)?' ok':''}"><h4>Mọi trạng thái bất lợi</h4><p class="note">Ăn theo bất kỳ trạng thái nào, nên ghép với nhiều nguồn đặt trạng thái càng tốt.</p><div class="ckl"><b>Ăn theo</b>${top(gen,10).map(skChip).join('')}</div></div>`;
 // pairs available to the user
 const mine=P.filter(i=>i.mine),pairs=[];
 for(const a of mine)for(const b of mine){if(a.n===b.n)continue;
  const k=a.tg.app.filter(x=>b.tg.pay.includes(x));
  if(k.length)pairs.push({a,b,why:k[0]});else if(a.tg.app.length&&b.tg.gen)pairs.push({a,b,why:a.tg.app[0],g:1});
  else if(a.amp&&!b.amp&&(b.tg.B||b.tg.M)&&b.t==='Chủ động'&&b.cnt>=80&&a.t!=='Chủ động')pairs.push({a,b,why:'khuếch đại',amp:1});}
 const seen=new Set(),PR=pairs.filter(p=>{const k=p.a.n+'>'+p.b.n;if(seen.has(k))return false;seen.add(k);return true}).sort((x,y)=>(x.amp||0)-(y.amp||0)||(y.a.cnt+y.b.cnt)-(x.a.cnt+x.b.cnt)).slice(0,24);
 const prHtml=PR.length?`<ul class="cpl">${PR.map(p=>`<li>${skChip(p.a)} <span class="arr">→</span> ${skChip(p.b)} <span class="note">${p.amp?'tăng sát thương địch phải nhận trước đòn chủ động':p.g?`đặt ${esc(p.why)}, rồi ăn theo trạng thái bất lợi`:`đặt ${esc(p.why)}, rồi ăn theo ${esc(p.why)}`}</span> <a href="#doi-hinh" data-q="${esc(p.a.hero||p.a.n)}, ${esc(p.b.hero||p.b.n)}" class="note">xem đội dùng cặp này</a></li>`).join('')}</ul>`:'<p class="note">Kho hiện chưa có cặp đặt → ăn theo nào.</p>';
 // lineups derived from combos
 const skOf=x=>{const s=[];for(const h of x.heroes){const hc=HCI[h.n];if(hc?.own)s.push({n:hc.own,hero:h.n});for(const k of h.sk||[])for(const o of splitSk(k))s.push({n:o,hero:h.n})}return s};
 const TI=Object.fromEntries(P.map(i=>[i.n,i]));
 const best=new Map();
 for(const x of L){const s=skOf(x).map(o=>TI[o.n]).filter(Boolean);let why=null;
  for(const a of s){for(const b of s){if(a===b)continue;const k=a.tg.app.filter(z=>b.tg.pay.includes(z));if(k.length){why=`${a.n} đặt ${k[0]} → ${b.n}`;break}if(a.tg.app.length&&b.tg.gen){why=`${a.n} đặt ${a.tg.app[0]} → ${b.n}`;break}}if(why)break}
  if(!why)continue;const k=x.heroes.map(h=>h.n).sort().join('|'),tt=trioTier(x),tv=tt?tt.tv:9,oc=x.heroes.filter(h=>has(h.n)).length;
  const cur=best.get(k);if(!cur||tv<cur.tv)best.set(k,{x,why,tv,t:tt?tt.t:'–',oc})}
 const TL=[...best.values()].filter(o=>!comboOnlyMine||o.oc>=2).sort((a,b)=>(b.oc===3)-(a.oc===3)||a.tv-b.tv||b.oc-a.oc).slice(0,12);
 const tlHtml=TL.length?`<div class="ctl">${TL.map(o=>`<div class="ctr"><span class="tier${o.t==='T0'||o.t==='T0.3'?'':o.t==='–'?' tn':' t1'}">${o.t}</span><div><b>${o.x.heroes.map(h=>`<span class="${has(h.n)?'hv':'hx'}">${esc(h.n)}</span>`).join(' · ')}</b>${o.oc===3?' <span class="lb lb-ok">Đủ tướng</span>':` <span class="lb lb-mid">Có ${o.oc}/3</span>`}<div class="note">Combo: ${esc(o.why)}${o.x.name?' · '+esc(o.x.name):''}</div></div></div>`).join('')}</div>`:'<p class="note">Chưa có đội nào.</p>';
 w.innerHTML=`<div class="chips" role="group" aria-label="Phạm vi"><button class="chip" data-cmode="1" aria-pressed="${comboOnlyMine}">Trong kho của tôi</button><button class="chip" data-cmode="0" aria-pressed="${!comboOnlyMine}">Mọi chiến pháp</button></div>
 <h4 class="h4c">Nguyên tắc tối ưu sát thương</h4><ol class="pr">${PRIN.map(r=>`<li><b>${r[0]}.</b> ${r[1]}</li>`).join('')}</ol>
 <h4 class="h4c">Combo bạn ráp được ngay${comboOnlyMine?'':' (chỉ tính kho)'}</h4><p class="note">Chữ xanh là có trong kho. Rê chuột hoặc giữ vào tên để xem mô tả.</p>${prHtml}
 <h4 class="h4c">Đội hình suy ra từ combo</h4><p class="note">Đội trong 5 nguồn có cặp đặt trạng thái → ăn theo, xếp theo tier đồng thuận${comboOnlyMine?', chỉ hiện đội bạn có ít nhất 2 tướng':''}.</p>${tlHtml}
 <h4 class="h4c">Bản đồ trạng thái: ai đặt, ai ăn theo</h4><div class="stg">${stHtml}${genHtml}</div>
 <h4 class="h4c">Vai trò chiến pháp${comboOnlyMine?' trong kho':' (dùng nhiều nhất)'}</h4><div class="scroll"><table class="stack rtbl"><tbody>${roles}</tbody></table></div>`;
}
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('[data-cmode]');if(b){comboOnlyMine=b.dataset.cmode==='1';renderCombo()}});
