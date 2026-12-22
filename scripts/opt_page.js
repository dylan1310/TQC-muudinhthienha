function cSyn(a,b){if(!a||!b||a.n===b.n)return null;const k=a.tg.app.filter(x=>b.tg.pay.includes(x));if(k.length)return{k:'st',s:k[0]};
 if(a.tg.app.length&&b.tg.gen&&!b.tg.app.length)return{k:'gen',s:a.tg.app[0]};
 if(a.amp&&!b.amp&&(b.tg.B||b.tg.M)&&/Chủ động|Truy kích/.test(b.t))return{k:'amp'};
 if(a.bB&&b.tg.B&&!b.bB)return{k:'bB'};if(a.bM&&b.tg.M&&!b.bM)return{k:'bM'};return null}
const synTxt=(a,b,y)=>y.k==='st'?`${a} đặt ${y.s}; ${b} mạnh hơn khi địch đang có ${y.s}.`:y.k==='gen'?`${a} đặt ${y.s}; ${b} ăn theo mọi trạng thái bất lợi.`:y.k==='amp'?`${a} tăng sát thương địch phải nhận, ngay trước đòn của ${b}.`:y.k==='bB'?`${a} tăng Hội Tâm/Phá Giáp cho đòn binh đao của ${b}.`:`${a} tăng Kỳ Mưu/Xem Thấu cho đòn mưu lược của ${b}.`;
let OPT=null;
function optCombos(P){
 if(OPT)return OPT;const TI={};for(const i of P)if(!TI[i.n])TI[i.n]=i;
 const agg=new Map();
 for(const x of L){const tt=trioTier(x);if(!tt||tt.tv>0.65)continue;
  const sk=[];for(const h of x.heroes){const hc=HCI[h.n];if(hc?.own&&TI[hc.own])sk.push(TI[hc.own]);for(const k of h.sk||[]){const o=TI[splitSk(k)[0]];if(o)sk.push(o)}}
  const seen=new Set();
  for(const a of sk)for(const b of sk){const y=cSyn(a,b);if(!y)continue;const key=a.n+'>'+b.n;if(seen.has(key))continue;seen.add(key);
   const e=agg.get(key)||{a:a.n,b:b.n,y,c:0,w:0,best:9,ex:null};e.c++;e.w+=1/(tt.tv+0.5);if(tt.tv<e.best){e.best=tt.tv;e.ex=x}agg.set(key,e)}}
 OPT=[...agg.values()].filter(e=>e.c>=2).sort((p,q)=>q.w-p.w).slice(0,30);return OPT;
}
function subFor(P,e){
 const TI={};for(const i of P)if(!TI[i.n])TI[i.n]=i;
 const A=TI[e.a],B=TI[e.b];const av=P.filter(i=>i.mine);
 if(A.mine&&B.mine)return{a:A,b:B,rep:[]};
 const sc=(c,orig,y)=>{if(!y)return -1;let s=0;if(y.k===e.y.k)s+=3;if(y.s&&y.s===e.y.s)s+=2;if(c.t===orig.t)s+=1;if(c.tg.B===orig.tg.B&&c.tg.M===orig.tg.M)s+=1;return s+Math.min(1,(c.cnt||0)/300)};
 let best=null;
 const tryC=(a,b,rep)=>{const y=cSyn(a,b);if(!y||y.k!==e.y.k&&!(e.y.k==='st'&&y.k==='gen')&&!(e.y.k==='gen'&&y.k==='st'))return;let s=0;for(const r of rep)s+=sc(r.to,r.from,y);s-=rep.length*2;if(!best||s>best.s)best={a,b,rep,s,y}};
 if(A.mine)for(const c of av)tryC(A,c,[{from:B,to:c}]);
 else if(B.mine)for(const c of av)tryC(c,B,[{from:A,to:c}]);
 if(!best)for(const c of av){if(!A.mine||!B.mine)for(const d of av){if(c.n===d.n)continue;tryC(A.mine?A:c,B.mine?B:d,[...(A.mine?[]:[{from:A,to:c}]),...(B.mine?[]:[{from:B,to:d}])])}}
 return best;
}
function repWhy(r,y){const f=r.from,t=r.to;const same=[];if(y.k==='st'||y.k==='gen'){if(t.tg.app.length&&f.tg.app.length)same.push('cũng đặt '+t.tg.app[0]);else if(t.tg.gen)same.push('ăn theo mọi trạng thái bất lợi');else if(t.tg.pay.length)same.push('ăn theo '+t.tg.pay[0])}
 if(y.k==='amp'&&t.amp)same.push('cũng tăng sát thương địch phải nhận');if(y.k==='bB'&&t.bB)same.push('cũng tăng Hội Tâm/Phá Giáp');if(y.k==='bM'&&t.bM)same.push('cũng tăng Kỳ Mưu/Xem Thấu');
 if(t.t&&t.t===f.t)same.push('cùng loại '+t.t.toLowerCase());if(t.tg.B&&f.tg.B)same.push('cùng binh đao');else if(t.tg.M&&f.tg.M)same.push('cùng mưu lược');
 return same.join(', ')||'giữ được cùng kiểu phối hợp'}
let optOnlyReady=false;
function optHtml(P){
 const O=optCombos(P),TI={};for(const i of P)if(!TI[i.n])TI[i.n]=i;
 const meta=e=>`<span class="note">${e.c} đội tier cao dùng · tốt nhất ${tLabel(e.best)}${e.ex?.name?' ('+esc(e.ex.name)+')':''}</span>`;
 if(!comboOnlyMine){
  const rows=O.filter(e=>!optOnlyReady||(TI[e.a].mine&&TI[e.b].mine));
  return `<label class="ckbox"><input type="checkbox" id="optReady" ${optOnlyReady?'checked':''}> Chỉ hiện combo tôi ghép được ngay (${O.filter(e=>TI[e.a].mine&&TI[e.b].mine).length}/${O.length})</label>
  <div class="cpg">${rows.map((e,i)=>{const ok=TI[e.a].mine&&TI[e.b].mine;return `<div class="opt${ok?' ok':''}"><div class="on">${i+1}</div><div><div>${skChip(TI[e.a])} <span class="arr">→</span> ${skChip(TI[e.b])} ${ok?'<span class="lb lb-ok">Ghép được ngay</span>':''}</div><div class="why2">${esc(synTxt(e.a,e.b,e.y))}</div>${meta(e)}</div></div>`}).join('')||'<p class="note">Chưa có combo nào ghép được ngay.</p>'}</div>`;
 }
 let none=0;const rows=O.map((e,i)=>{const r=subFor(P,e);if(!r){none++;return ''}
  const A=TI[e.a],B=TI[e.b];
  if(!r.rep.length)return `<div class="opt ok"><div class="on">${i+1}</div><div><div>${skChip(A)} <span class="arr">→</span> ${skChip(B)} <span class="lb lb-ok">Ráp nguyên bản</span></div><div class="why2">${esc(synTxt(e.a,e.b,e.y))}</div>${meta(e)}</div></div>`;
  return `<div class="opt"><div class="on">${i+1}</div><div><div class="orig"><span class="note">Gốc:</span> ${skChip(A)} <span class="arr">→</span> ${skChip(B)}</div><div class="mine2"><span class="note">Bản của bạn:</span> ${skChip(r.a)} <span class="arr">→</span> ${skChip(r.b)} <span class="lb lb-mid">Thay ${r.rep.length}</span></div>${r.rep.map(x=>`<div class="why2">Thay <b>${esc(x.from.n)}</b> bằng <b class="g">${esc(x.to.n)}</b>${x.to.hero?' (tự mang '+esc(x.to.hero)+', cần tướng này trong đội)':''}: ${esc(repWhy(x,r.y))}.</div>`).join('')}<div class="why2 note">${esc(synTxt(r.a.n,r.b.n,r.y))}</div>${meta(e)}</div></div>`}).join('');
 return `<div class="cpg">${rows}</div>${none?`<p class="note">${none} combo tối ưu khác chưa có chiến pháp thay thế tương tự trong kho.</p>`:''}`;
}
document.addEventListener('change',e=>{if(e.target.id==='optReady'){optOnlyReady=e.target.checked;renderCombo()}});
