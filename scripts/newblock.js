function renderOwnSum(){
 const full=G.filter(g=>ownCount(g.heroes)===3).length;
 $('ownSum').innerHTML=`<span><b>${owned.size}</b> tướng · <b>${mysk.size}</b> chiến pháp trong kho · <b>${full}</b> bộ đủ 3 tướng</span><a class="btn" href="#kho">Sửa kho</a><a class="btn pri" href="#ke-hoach" id="goAuto">Tự xếp 5 đội</a>`;
}
function skCov(x){let a=0,b=0;for(const h of x.heroes)for(const s of h.sk||[]){b++;if(splitSk(s).some(o=>mysk.has(o)))a++}return[a,b]}
function filtered(){
 const q=fold($('q').value),hv=$('fHave').value,tm=+$('fTier').value,pu=$('fPur').value;
 const terms=q.split(/\s*,\s*|\s{2,}/).filter(Boolean);
 return G.map(g=>{
  let items=g.items.filter(x=>src.has(x.src)&&(tm>=9||(x.tv!=null&&x.tv<=tm))&&(!pu||x.purpose===pu||(pu!=='PvP'&&x.purpose==='Dùng chung')));
  if(hv==='full')items=items.filter(x=>{const[a,b]=skCov(x);return b>0&&a===b});
  return items.length?{...g,vis:items}:null}).filter(g=>{
  if(!g)return false;
  const oc=ownCount(g.heroes);
  if((hv==='3'||hv==='full')&&oc<3)return false;
  if(hv==='2'&&oc<2)return false;
  if(terms.length&&!terms.every(t=>g.text.includes(t)))return false;
  return true}).sort((a,b)=>(ownCount(b.heroes)-ownCount(a.heroes))||(bestCov(b)-bestCov(a))||(a.best-b.best)||(b.items.length-a.items.length));
}
function bestCov(g){return Math.max(...g.vis.map(x=>{const[a,b]=skCov(x);return b?a/b:0}))}
const skTag=s=>splitSk(s).some(o=>mysk.has(o))?`<span class="ok">${esc(s)}</span>`:esc(s);
function heroBlock(g,n){
 const f=(g.freq[n]||[]).slice(0,4);
 return `<div class="h${has(n)?'':' miss'}" style="--c:${col(n)}"><small>${esc(facOf(n)||'—')}${HCI[n]?.troop?' · '+esc(HCI[n].troop):''}</small><div class="n">${esc(n)}</div><ul class="sk">${f.map(([s,c])=>`<li>${skTag(s)} <i>×${c}</i></li>`).join('')}${f.length<2&&g.opt[n]?.length?`<li><i>Chọn từ: ${esc(g.opt[n].slice(0,5).join(', '))}</i></li>`:''}${!f.length&&!g.opt[n]?.length?'<li><i>chưa có chiến pháp</i></li>':''}</ul></div>`;
}
function heroDetail(h){
 const x=[];
 if(h.own)x.push(`<span class="x">Tự mang: ${esc(h.own)}</span>`);
 const sk=(h.sk||[]).map(skTag).join(' + ');
 x.push(`<b>${esc(h.n)}</b>${sk}${h.sk&&h.sk.length&&h.opt?' <span class="x">(bắt buộc)</span>':''}`);
 if(h.opt&&h.opt.length)x.push(`<span class="x">Chọn thêm: </span>${h.opt.map(skTag).join(', ')}`);
 if(h.alt)x.push(`<span class="x">Thay thế: ${esc(h.alt)}</span>`);
 if(h.books)x.push(`<span class="x">Binh thư: ${esc(h.books)}</span>`);
 if(h.pts)x.push(`<span class="x">Cộng điểm: ${esc(h.pts)}</span>`);
 if(h.gear)x.push(`<span class="x">Trang bị/ưu tiên: ${esc(h.gear)}</span>`);
 if(h.troop)x.push(`<span class="x">Binh chủng: ${esc(h.troop)}</span>`);
 return `<div>${x.join('<br>')}</div>`;
}
function variant(x,btn=true){
 const tags=[SRC[x.src],x.tier&&('Tier '+x.tier),x.fc&&('Trận '+x.fc),x.purpose,x.region,x.by,x.group,x.seasons&&('Mùa '+x.seasons.map(s=>'S'+s).join(', '))].filter(Boolean);
 const inPlan=plan.includes(x.id);const[a,b]=skCov(x);
 return `<div class="var"><h4>${x.name?esc(x.name)+' ':''}<span class="note">${esc(x.id)}</span>${b?`<span class="tag">CP có ${a}/${b}</span>`:''}</h4><div class="meta" style="margin-bottom:6px">${tags.map(t=>`<span class="tag">${esc(t)}</span>`).join('')}</div><div class="vh">${x.heroes.map(heroDetail).join('')}</div>${x.note?`<p class="vnote">${esc(x.note)}</p>`:''}${btn?`<button class="btn add" data-add="${esc(x.id)}" ${inPlan?'disabled':''}>${inPlan?'Đã trong kế hoạch':'+ Thêm vào kế hoạch'}</button>`:''}</div>`;
}
function card(g){
 const oc=ownCount(g.heroes);
 const bt=g.best<9?'T'+g.best:'–';
 const vis=g.vis.slice().sort((a,b)=>{const ca=skCov(a),cb=skCov(b);return ((cb[1]?cb[0]/cb[1]:0)-(ca[1]?ca[0]/ca[1]:0))||((a.tv??9)-(b.tv??9))});
 const bc=Math.round(bestCov(g)*100);
 return `<article class="card${oc===3?' full':''}"><div class="top"><div><h3 style="font-size:18px">${esc(g.names[0]||g.heroes.join(' · '))}</h3><div class="meta"><span>${g.items.length} biến thể</span><span>${esc(g.srcs.map(s=>SRC[s]).join(', '))}</span><span>${oc===3?'Đủ 3 tướng':'Có '+oc+'/3 tướng'}</span>${oc===3?`<span>CP khớp tốt nhất ${bc}%</span>`:''}</div></div><span class="tier ${tcls(g.best<9?g.best:null)}" title="Tier tốt nhất trong các nguồn">${esc(bt)}</span></div><div class="trio">${g.heroes.map(n=>heroBlock(g,n)).join('')}</div><details><summary>Xem ${vis.length} cách xếp chi tiết</summary>${vis.map(x=>variant(x)).join('')}</details></article>`;
}
function renderList(){
 const f=filtered();
 $('cnt').innerHTML=`${f.length} bộ đội hình · ${f.reduce((a,g)=>a+g.vis.length,0)} cách xếp. ×N là số biến thể dùng chiến pháp đó; <span class="ok">chữ xanh</span> là chiến pháp bạn đã có.`;
 $('list').innerHTML=f.slice(0,shown).map(card).join('')||'<p>Không có đội hình nào khớp bộ lọc.</p>';
 $('more').hidden=f.length<=shown;
 window._rows=f.flatMap(g=>g.vis.map(x=>({'Mã':x.id,'Nguồn':SRC[x.src],'Tên':x.name,'Tier':x.tier,'Trận':x.fc,'Mục đích':x.purpose||'', 'Tướng 1':x.heroes[0].n+': '+(x.heroes[0].sk||[]).join(', '),'Tướng 2':x.heroes[1].n+': '+(x.heroes[1].sk||[]).join(', '),'Tướng 3':x.heroes[2].n+': '+(x.heroes[2].sk||[]).join(', '),'Ghi chú':x.note||''})));
}
function renderSrc(){
 $('fSrc').innerHTML=Object.entries(SRC).map(([k,v])=>`<button class="chip" data-src="${k}" aria-pressed="${src.has(k)}">${esc(v)} (${L.filter(x=>x.src===k).length})</button>`).join('');
}
/* ---------- Kho ---------- */
const kf={hf:'',ht:'',hq:'',ho:'',st:'',sq:'',ss:'',sk:'',so:'',vn:false};
function segBtns(id,key,vals){$(id).innerHTML=vals.map(([v,l])=>`<button class="chip" data-kf="${key}" data-v="${esc(v)}" aria-pressed="${kf[key]===v}">${esc(l)}</button>`).join('')}
function renderKho(){
 segBtns('hfFac','hf',[['','Tất cả'],['Ngụy','Ngụy'],['Thục','Thục'],['Ngô','Ngô'],['Quần','Quần']]);
 segBtns('hfTr','ht',[['','Mọi binh chủng'],['Kỵ','Kỵ'],['Cung','Cung'],['Khiên','Khiên'],['Thương','Thương']]);
 segBtns('hfOwn','ho',[['','Tất cả'],['y','Đã có'],['n','Chưa có']]);
 segBtns('sfTy','st',[['','Mọi loại'],['Chủ động','Chủ động'],['Bị động','Bị động'],['Chỉ huy','Chỉ huy'],['Truy kích','Truy kích']]);
 segBtns('sfQ','sq',[['','Mọi phẩm'],['Cam','Cam'],['Tím','Tím'],['Lam','Lam']]);
 segBtns('sfSp','ss',[['','Mọi chuyên môn'],...['Binh đao','Mưu lược','Hỗ trợ','Phòng ngự','Trị liệu','Văn võ'].map(x=>[x,x])]);
 segBtns('sfOwn','so',[['','Tất cả'],['y','Đã có'],['n','Chưa có']]);
 const hq=fold(kf.hq);
 const hs=HCAT.filter(h=>(!kf.hf||h.fac===kf.hf)&&(!kf.ht||h.troop===kf.ht)&&(!hq||fold(h.n+' '+h.zh+' '+h.own).includes(hq))&&(!kf.ho||(kf.ho==='y')===owned.has(h.n)));
 $('hCount').textContent=`${owned.size}/${HCAT.length} tướng đã có · đang hiện ${hs.length}`;
 $('heroGrid').innerHTML=hs.map(h=>`<button class="tile" data-own="${esc(h.n)}" aria-pressed="${owned.has(h.n)}" style="--c:${FACC[h.fac]||'var(--mute)'}"><span class="av">${esc(h.n.split(' ').pop()[0]||'')}</span><b>${esc(h.n)}</b><small>${esc(h.fac)}${h.troop?' · '+esc(h.troop):''} · ${h.cnt} đội</small>${h.own?`<small class="d"><i>${esc(h.own)}</i> (${esc(h.ownType)}): ${esc(h.ownDesc)}</small>`:''}${h.carry?.length?`<small>Hay mang: ${esc(h.carry.join(' · '))}</small>`:''}</button>`).join('');
 const sq=fold(kf.sk);
 const ss=SCAT.filter(s=>(!kf.st||s.t===kf.st)&&(!kf.sq||s.q===kf.sq)&&(!kf.ss||s.sp.includes(kf.ss))&&(!kf.vn||s.vn||mysk.has(s.n))&&(!sq||fold(s.n+' '+s.zh+' '+s.d).includes(sq))&&(!kf.so||(kf.so==='y')===mysk.has(s.n)));
 $('sCount').textContent=`${mysk.size}/${SCAT.length} chiến pháp đã có · đang hiện ${ss.length}`;
 $('skGrid').innerHTML=ss.map(s=>`<button class="tile sk-${s.q==='Cam'?'o':s.q==='Tím'?'p':'b'}" data-sk="${esc(s.n)}" aria-pressed="${mysk.has(s.n)}"><b>${esc(s.n)}${s.tr?' <i class="note">(tên dịch)</i>':''}</b><small>${esc(s.q)} · ${esc(s.t)}${s.sp.length?' · '+esc(s.sp.join(', ')):''}${s.vn?' · Bản Việt S1':''} · ${s.cnt} đội</small><small class="d">${esc(s.d)}</small></button>`).join('');
}
function tierCell(arr){return arr.map(n=>`<button class="chip${owned.has(n)?' own':''}" data-prof="${esc(n)}">${esc(n)}</button>`).join('')}
function renderTier(){
 $('tierTbl').innerHTML=`<thead><tr><th>Tier</th><th>Sát thương</th><th>Hàng trước / Chống chịu</th><th>Hỗ trợ / Hồi máu</th></tr></thead><tbody>${TIERS.map(r=>`<tr><td><b>${r[0]}</b></td><td>${tierCell(r[1])}</td><td>${tierCell(r[2])}</td><td>${tierCell(r[3])}</td></tr>`).join('')}</tbody>`;
 $('coreTbl').innerHTML=`<thead><tr><th>Tướng</th><th>Phe · binh chủng</th><th>Vai trò</th></tr></thead><tbody>${CORE.map(r=>`<tr><td><button class="chip${owned.has(r[0])?' own':''}" data-prof="${esc(r[0])}">${esc(r[0])}</button></td><td>${esc(r[1])}</td><td>${esc(r[2])}</td></tr>`).join('')}</tbody>`;
}
function heroFreq(n){const sk={};for(const x of L)for(const h of x.heroes)if(h.n===n)for(const s of h.sk||[])for(const p of splitSk(s))sk[p]=(sk[p]||0)+1;return Object.entries(sk).sort((a,b)=>b[1]-a[1])}
function renderProf(n){
 n=n||(owned.size?[...owned][0]:'Tôn Kiên');
 const its=L.filter(x=>x.heroes.some(h=>h.n===n));
 const pa={},bk={};
 for(const x of its){for(const h of x.heroes){if(h.n===n){if(h.books)bk[h.books]=(bk[h.books]||0)+1}else pa[h.n]=(pa[h.n]||0)+1}}
 const top=(o,k)=>Object.entries(o).sort((a,b)=>b[1]-a[1]).slice(0,k);
 const bars=(arr)=>{const mx=arr[0]?.[1]||1;return `<div class="bars">${arr.map(([s,c])=>`<div><span>${mysk.has(s)?`<span class="ok">${esc(s)}</span>`:esc(s)}</span><i style="width:${c/mx*100}%"></i><span>${c}</span></div>`).join('')}</div>`};
 const tr=TIERS.find(r=>r.slice(1).some(a=>a.includes(n)));const hc=HCI[n];
 $('prof').innerHTML=`<h3 style="color:${col(n)}">${esc(n)}</h3><p class="meta"><span>${esc(facOf(n)||'Chưa rõ phe')}${hc?.troop?' · '+esc(hc.troop):''}</span><span>${tr?'Tier '+tr[0]:'Chưa có trong tier list'}</span><span>Có mặt trong ${its.length} đội hình</span><span>${owned.has(n)?'Bạn đang có':'Bạn chưa có'}</span></p>
 ${hc?.own?`<p><b>Tự mang: ${esc(hc.own)}</b> <span class="note">(${esc(hc.ownType)})</span><br><span class="note">${esc(hc.ownDesc)}</span></p>`:''}
 <p><b>Chiến pháp hay gắn nhất</b> <span class="note">(xanh = bạn có)</span></p>${bars(heroFreq(n).slice(0,8))}
 <p><b>Hay đi cùng</b></p>${bars(top(pa,8))}
 ${Object.keys(bk).length?`<p><b>Binh thư gợi ý</b></p><ul>${top(bk,3).map(([b])=>`<li>${esc(b)}</li>`).join('')}</ul>`:''}
 <p><a class="btn pri" href="#doi-hinh" data-q="${esc(n)}">Xem các đội có ${esc(n)}</a></p>`;
}
function renderKnow(){
 $('formTbl').innerHTML=`<thead><tr><th>Tên chuẩn</th><th>Các nguồn gọi</th><th>Hiệu ứng</th></tr></thead><tbody>${FORMS.map(r=>`<tr><td><b>${esc(r[0])}</b></td><td>${esc(r[1])}</td><td>${esc(r[2])}</td></tr>`).join('')}</tbody>`;
 $('rules').innerHTML=RULES.map(r=>`<li>${esc(r)}</li>`).join('');
 $('sys').innerHTML=SYS.map(r=>`<div class="var"><h4><span class="tier ${r[0]==='T0'?'':'t1'}">${r[0]}</span> ${esc(r[1])}</h4><div>${esc(r[2])}</div>${r[3]?`<div class="note">${esc(r[3])}</div>`:''}</div>`).join('');
 $('srcs').innerHTML=SRCL.map(r=>`<li><a href="${r[1]}" target="_blank" rel="noopener">${esc(r[0])}</a> <span class="note">— ${esc(r[2])}</span></li>`).join('');
}
/* ---------- Kế hoạch: gán chiến pháp, mỗi chiến pháp 1 bản ---------- */
function assign(P){
 const used=new Set(),out=[];
 const take=s=>{used.add(s);return s};
 const free=s=>s&&mysk.has(s)&&!used.has(s);
 for(const x of P){
  const team=x.heroes.map(h=>{
   const slots=(h.sk||[]).slice(0,2).map(s=>({orig:s}));
   while(slots.length<2)slots.push({orig:null,pool:h.opt||[]});
   return{h,slots}});
  // lượt 1: chiến pháp gốc đang có
  for(const t of team)for(const sl of t.slots){if(sl.orig){const o=splitSk(sl.orig).find(free);if(o)sl.got=take(o)}else{const o=(sl.pool||[]).find(free);if(o)sl.got=take(o)}}
  // lượt 2: thay thế
  for(const t of team)for(const sl of t.slots){if(sl.got)continue;
   const mine=t.slots.map(z=>z.got);
   const ref=sl.orig?SCI[splitSk(sl.orig)[0]]:null;
   const alts=[...(t.h.alt||'').split(/\s*[,/]\s*/),...(HCI[t.h.n]?.carry||[]),...heroFreq(t.h.n).map(a=>a[0]),
    ...SCAT.filter(s=>ref&&s.t===ref.t&&s.sp.some(p=>ref.sp.includes(p))).map(s=>s.n),
    ...SCAT.filter(s=>ref&&s.t===ref.t).map(s=>s.n),...SCAT.map(s=>s.n)];
   const o=alts.map(s=>s.trim()).find(s=>free(s)&&!mine.includes(s));
   if(o){sl.got=take(o);sl.sub=true}
  }
  out.push({x,team});
 }
 return out;
}
function renderPlan(){
 const P=plan.map(id=>L.find(x=>x.id===id)).filter(Boolean);
 const A=assign(P);
 const hc={};P.forEach((x,i)=>x.heroes.forEach(h=>(hc[h.n]??=[]).push(i+1)));
 const need={};
 $('plan').innerHTML=A.length?A.map(({x,team},i)=>`<div class="slot"><div class="top"><h3 style="font-size:18px">Đội ${i+1}${x.name?': '+esc(x.name):''}</h3><button class="btn" data-del="${esc(x.id)}">Bỏ</button></div><div class="meta" style="margin:4px 0 8px"><span>${esc(SRC[x.src])}</span><span>${esc(x.id)}</span>${x.tier?`<span>Tier ${esc(x.tier)}</span>`:''}${x.fc?`<span>Trận ${esc(x.fc)}</span>`:''}</div><div class="vh">${team.map(({h,slots})=>`<div class="${hc[h.n]?.length>1?'dupH':''}"><b style="color:${col(h.n)}">${esc(h.n)}${has(h.n)?'':' (chưa có)'}</b>${slots.map(sl=>{if(sl.orig&&!sl.got||sl.sub)(need[splitSk(sl.orig||'')[0]]??=[]).push(i+1);return sl.got?(sl.sub?`<mark>${esc(sl.got)}</mark> <span class="x">thay ${esc(sl.orig||'ô trống')}</span>`:`<span class="ok">${esc(sl.got)}</span>`):`<mark class="bad">thiếu ${esc(sl.orig||'chiến pháp')}</mark>`}).join('<br>')}</div>`).join('')}</div></div>`).join(''):'<div class="slot"><p>Chưa có đội nào. Bấm "Tự xếp 5 đội" hoặc thêm từ tab Đội hình.</p></div>';
 delete need[''];
 const dupH=Object.entries(hc).filter(([,v])=>v.length>1);
 const nl=Object.entries(need).sort((a,b)=>b[1].length-a[1].length);
 const usedN=A.flatMap(a=>a.team.flatMap(t=>t.slots.map(s=>s.got))).filter(Boolean).length;
 $('planSum').innerHTML=`<h3>Kiểm tra</h3>${!P.length?'<p class="note">Thêm đội để kiểm tra.</p>':`<p>${dupH.length?`<mark class="bad">Trùng tướng:</mark> ${dupH.map(([n,v])=>esc(n)+' (đội '+v.join(', ')+')').join('; ')}`:'Không trùng tướng.'}</p><p>Đã gán ${usedN} chiến pháp, mỗi chiến pháp chỉ dùng một lần. <span class="ok">Xanh</span> là đúng bài gốc, <mark>vàng</mark> là chiến pháp thay thế từ kho của bạn.</p><p><b>Nên kiếm thêm (${nl.length})</b> <span class="note">chiến pháp gốc đang phải thay</span></p><ul>${nl.map(([n,v])=>`<li>${esc(n)} <span class="note">đội ${v.join(', ')}</span></li>`).join('')}</ul>`}`;
}
function autoPlan(){
 if(!owned.size){location.hash='kho';return}
 const rank=x=>{const[a,b]=skCov(x);return (x.tv??1.5)+({xlsx:0,doc1:0.05,sg:0.1,lubo:0.15}[x.src])+0.12*(b-a)+(b<6?0.2:0)};
 const cand=L.filter(x=>x.heroes.every(h=>has(h.n))).sort((a,b)=>rank(a)-rank(b));
 const used=new Set(),pick=[];
 for(const x of cand){if(pick.length>=5)break;if(x.heroes.some(h=>h.n!==WILD&&used.has(h.n)))continue;pick.push(x.id);x.heroes.forEach(h=>used.add(h.n))}
 plan=pick;save();renderPlan();
 if(!pick.length)$('planSum').innerHTML='<h3>Kiểm tra</h3><p>Kho tướng hiện chưa đủ 3 tướng cho đội nào. Thử lọc "Thiếu tối đa 1 tướng" ở tab Đội hình.</p>';
}
function route(){
 let id=(location.hash||'#doi-hinh').slice(1);if(id==='kho-tuong')id='kho';
 const ok=['doi-hinh','kho','ke-hoach','tuong','kien-thuc'].includes(id)?id:'doi-hinh';
 document.querySelectorAll('main section').forEach(s=>s.hidden=s.id!==ok);
 document.querySelectorAll('#nav a').forEach(a=>{if(a.getAttribute('href')==='#'+ok)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
 if(ok==='ke-hoach'){if(!plan.length&&owned.size)autoPlan();else renderPlan()}
 if(ok==='tuong'){renderTier();if(!$('prof').innerHTML)renderProf()}
 if(ok==='kho')renderKho();
}
function refreshOwned(){save();renderStats();renderOwnSum();renderList();if(!$('kho').hidden)renderKho()}

document.addEventListener('click',e=>{
 const t=e.target.closest('button,a');if(!t)return;
 if(t.dataset.src){src.has(t.dataset.src)?src.delete(t.dataset.src):src.add(t.dataset.src);if(!src.size)src.add(t.dataset.src);shown=60;renderSrc();renderList()}
 else if(t.dataset.own){const n=t.dataset.own;owned.has(n)?owned.delete(n):owned.add(n);refreshOwned()}
 else if(t.dataset.sk){const n=t.dataset.sk;mysk.has(n)?mysk.delete(n):mysk.add(n);refreshOwned()}
 else if(t.dataset.kf){kf[t.dataset.kf]=t.dataset.v;renderKho()}
 else if(t.dataset.add){if(plan.length>=5){alertBox('Kế hoạch đã đủ 5 đội. Bỏ bớt một đội ở tab Kế hoạch đội.');return}plan.push(t.dataset.add);save();t.disabled=true;t.textContent='Đã trong kế hoạch'}
 else if(t.dataset.del){plan=plan.filter(x=>x!==t.dataset.del);save();renderPlan()}
 else if(t.dataset.prof){renderProf(t.dataset.prof);$('prof').scrollIntoView({block:'nearest'})}
 else if(t.dataset.q!==undefined&&t.tagName==='A'){$('q').value=t.dataset.q;shown=60;renderList()}
 else if(t.id==='goAuto'){plan=[];save()}
});
function alertBox(m){const p=document.createElement('p');p.className='note';p.style.cssText='position:fixed;left:16px;right:16px;bottom:16px;max-width:520px;margin:auto;background:var(--ink);color:var(--bg);padding:12px 14px;border-radius:12px;z-index:9';p.textContent=m;document.body.append(p);setTimeout(()=>p.remove(),3500)}
['q','fHave','fTier','fPur'].forEach(id=>$(id).addEventListener('input',()=>{shown=60;renderList()}));
$('hq').addEventListener('input',e=>{kf.hq=e.target.value;renderKho()});
$('sq').addEventListener('input',e=>{kf.sk=e.target.value;renderKho()});
$('vnOnly').addEventListener('change',e=>{kf.vn=e.target.checked;renderKho()});
$('more').addEventListener('click',()=>{shown+=60;renderList()});
$('pasteGo').addEventListener('click',()=>{
 const hi=new Map(ALLH.map(n=>[fold(n),n])),si=new Map(SCAT.map(s=>[fold(s.n),s.n]));let nh=0,ns=0;const bad=[];
 for(const raw of $('paste').value.split(/[,;\n•*]+/)){let k=fold(raw.replace(/^.*?:/,''));if(!k)continue;
  if(hi.has(k)){owned.add(hi.get(k));nh++}else if(si.has(k)){mysk.add(si.get(k));ns++}else bad.push(raw.trim())}
 $('pasteMsg').textContent=`Đã thêm ${nh} tướng, ${ns} chiến pháp.`+(bad.length?` Không nhận ra: ${bad.slice(0,12).join(', ')}`:'');
 $('paste').value='';refreshOwned();
});
$('clearAll').addEventListener('click',()=>{owned.clear();mysk.clear();refreshOwned()});
$('auto').addEventListener('click',autoPlan);
$('planClear').addEventListener('click',()=>{plan=[];save();renderPlan()});
addEventListener('hashchange',route);
addEventListener('claude:export',e=>e.detail.setRows('#list',window._rows||[]));

fetch('data.json').then(r=>r.json()).then(d=>{
 L=d.L;FAC=d.FAC;HCAT=d.HC;SCAT=d.SC;
 HCAT.forEach(h=>HCI[h.n]=h);SCAT.forEach(s=>SCI[s.n]=s);
 const set=new Set([...HCAT.map(h=>h.n),...L.flatMap(x=>x.heroes.map(h=>h.n))]);TIERS.forEach(r=>r.slice(1).flat().forEach(n=>set.add(n)));set.delete(WILD);
 ALLH=[...set];
 for(const n of ALLH)if(!HCI[n]){const h={n,zh:'',fac:FAC[n]||'',troop:'',own:'',ownType:'',ownDesc:'',carry:[],cnt:L.filter(x=>x.heroes.some(y=>y.n===n)).length};HCAT.push(h);HCI[n]=h}
 group();$('loading').remove();
 renderStats();renderOwnSum();renderSrc();renderList();renderKnow();route();
}).catch(err=>{$('loading').textContent='Không tải được dữ liệu: '+err.message});
}
