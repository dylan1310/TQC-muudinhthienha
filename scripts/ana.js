// ===== Phân tích đội =====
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
const mainStat=n=>{const st=HCI[n]?.st;if(!st)return null;const[w,z]=st;return w-z>=20?'Võ':z-w>=20?'Trí':w-z>=10?'Võ+':z-w>=10?'Trí+':'Cân'};
function fit(n,sk){
 const s=SCI[sk];if(!s)return['Tạm được','Chưa có dữ liệu chiến pháp này.'];
 const t=tagSk(s.d),st=HCI[n]?.st;
 if(!st)return['Tạm được','Chưa có chỉ số tướng để đối chiếu.'];
 const[w,z,ts]=st;
 if(t.B&&!t.M&&z-w>=20)return['Không hợp',`Sát thương binh đao ăn theo Võ Lực, mà ${n} thiên Trí (${z} Trí / ${w} Võ).`];
 if(t.M&&!t.B&&w-z>=20)return['Không hợp',`Sát thương mưu lược ăn theo Trí Lực, mà ${n} thiên Võ (${w} Võ / ${z} Trí).`];
 if(t.B&&!t.M&&z-w>=10)return['Tạm được',`Binh đao trên tướng hơi thiên Trí (${z} Trí / ${w} Võ).`];
 if(t.M&&!t.B&&w-z>=10)return['Tạm được',`Mưu lược trên tướng hơi thiên Võ (${w} Võ / ${z} Trí).`];
 if(/Thống Lĩnh/.test(s.d)&&(t.heal||t.red))return['Hợp',ts>=100?`Hiệu quả theo Thống Lĩnh, ${n} có ${ts} Thống.`:`Hiệu quả theo Thống Lĩnh; ${n} chỉ có ${ts} Thống nên hơi phí.`];
 if(t.B)return['Hợp',`Binh đao hợp tướng ${w} Võ.`];
 if(t.M)return['Hợp',`Mưu lược hợp tướng ${z} Trí.`];
 return['Hợp','Chiến pháp hỗ trợ, không phụ thuộc hệ sát thương.'];
}
const lbl=v=>`<span class="lb lb-${v==='Hợp'?'ok':v==='Không hợp'?'bad':'mid'}">${v}</span>`;
function analyze(x,team){
 // team: [{n, sk:[...], h}]
 const names=team.map(t=>t.n);
 const items=[];
 for(const t of team){const hc=HCI[t.n];
  if(hc?.own)items.push({n:t.n,sk:hc.own,typ:typOf(hc.ownType),d:hc.ownDesc,own:true,tg:tagSk(hc.ownDesc)});
  for(const s of t.sk){const c=SCI[s];items.push({n:t.n,sk:s,typ:c?.t||'',d:c?.d||'',q:c?.q,tg:tagSk(c?.d),fit:fit(t.n,s)})}}
 const ph=[['Chỉ huy','Đầu trận (chỉ huy)'],['Bị động','Đầu trận, luôn có hiệu lực (bị động)'],['Chủ động','Mỗi hiệp, theo tỉ lệ phát động (chủ động)'],['Truy kích','Sau đánh thường (truy kích)']];
 const by=k=>items.filter(i=>i.typ===k);
 const nm=i=>`<b>${esc(i.sk)}</b> <span class="x">(${esc(i.n)}${i.own?', tự mang':''})</span>`;
 const lst=f=>items.filter(f).map(i=>`${esc(i.sk)} (${esc(i.n)})`);
 const B=lst(i=>i.tg.B),M=lst(i=>i.tg.M),H=lst(i=>i.tg.heal),R=lst(i=>i.tg.red),C=items.filter(i=>i.tg.app.some(s=>CTRL.has(s)));
 const sh=items.filter(i=>i.tg.shield&&/(nhận|đặt)[^.;]{0,10}(\d lớp )?Chống Đỡ|lớp Chống Đỡ/.test(i.d));
 const combos=[];
 for(const p of items){if(!p.tg.pay.length&&!p.tg.gen)continue;
  for(const a of items){if(a===p)continue;const hit=a.tg.app.filter(s=>p.tg.pay.includes(s)||(p.tg.gen));if(hit.length)combos.push(`${nm(a)} đặt <i>${esc(hit.join(', '))}</i> → kích hoạt ${nm(p)}`)}}
 const comboU=[...new Set(combos)];
 const warn=[];
 const dmgB=B.length,dmgM=M.length;
 const prof=dmgB&&dmgM?(Math.abs(dmgB-dmgM)<=1?'Lai hai hệ (binh đao và mưu lược)':dmgB>dmgM?'Thiên binh đao, có thêm mưu lược':'Thiên mưu lược, có thêm binh đao'):dmgB?'Thuần binh đao':dmgM?'Thuần mưu lược':'Ít nguồn sát thương';
 if(!H.length)warn.push('Không có nguồn hồi binh nào: đánh dài sẽ hụt quân.');
 if(!R.length)warn.push('Không có giảm sát thương, Chống Đỡ hay Né Tránh: dễ bị dồn chết tướng hàng trước.');
 if(!C.length)warn.push('Không có khống chế: khó cắt nhịp đội địch.');
 if(dmgB&&dmgM&&Math.abs(dmgB-dmgM)<=1)warn.push('Sát thương chia đều hai hệ: khó dồn chỉ số và thao lược cho một hệ.');
 if(sh.length>=3)warn.push(`Có ${sh.length} nguồn Chống Đỡ, mà Chống Đỡ tối đa 2 lớp: nguồn thứ ba dễ bị thừa.`);
 for(const i of items)if(i.tg.own)warn.push(`${esc(i.sk)} (${esc(i.n)}) tác động cả phe mình, cần chịu được.`);
 for(const p of items)if((p.tg.pay.length||p.tg.gen)&&!items.some(a=>a!==p&&a.tg.app.some(s=>p.tg.pay.includes(s)||p.tg.gen)))warn.push(`${esc(p.sk)} (${esc(p.n)}) cần địch đang có trạng thái${p.tg.pay.length?' '+esc(p.tg.pay.join(', ')):' bất lợi'}, nhưng đội chưa có nguồn đặt trạng thái đó.`);
 for(const i of items)if(i.fit&&i.fit[0]==='Không hợp')warn.push(`${esc(i.sk)} trên ${esc(i.n)}: ${esc(i.fit[1])}`);
 const refs=[];for(const i of items){const m=String(i.d).match(/đồng minh (Võ Lực|Trí Lực|Thống Lĩnh) cao nhất/g);if(m)for(const k of new Set(m)){const idx={'Võ Lực':0,'Trí Lực':1,'Thống Lĩnh':2}[k.replace('đồng minh ','').replace(' cao nhất','')];const best=names.filter(n=>HCI[n]?.st).sort((a,b)=>HCI[b].st[idx]-HCI[a].st[idx])[0];if(best)refs.push(`${esc(i.sk)} (${esc(i.n)}) nhắm "${esc(k)}" → trong đội này là <b>${esc(best)}</b> (${HCI[best].st[idx]}).`)}}
 const bonds=(BD||[]).map(b=>({...b,hit:b.m.filter(m=>names.includes(m))})).filter(b=>b.hit.length>=2);
 const facs=[...new Set(names.map(facOf))];
 const order=names.filter(n=>HCI[n]?.st).sort((a,b)=>HCI[b].st[3]-HCI[a].st[3]);
 const key=names.slice().sort().join('|');const cur=CUR[key];
 const role=n=>{const h=HCI[n];return h?.role?.length?h.role.join(', '):''};
 const heroLine=t=>{const h=HCI[t.n]||{};const st=h.st;const ms=mainStat(t.n);
  const bk=(t.h&&t.h.books&&!t.sub)?t.h.books:(h.bk?.[0]?.[0]||'');
  const pts=(t.h&&t.h.pts&&!t.sub)?t.h.pts:(h.pt?.[0]||'');const gear=(t.h&&t.h.gear&&!t.sub)?t.h.gear:(h.gr?.[0]||'');
  return `<div class="ah"><b style="color:${col(t.n)}">${esc(t.n)}</b> <span class="x">${esc(facOf(t.n))}${h.troop?' · '+esc(h.troop):''}${h.tier?' · '+esc(h.tier):''}${role(t.n)?' · '+esc(role(t.n)):''}</span>
  ${st?`<div class="x">Chỉ số gốc: Võ ${st[0]} · Trí ${st[1]} · Thống ${st[2]} · Tốc ${st[3]}${ms?` → thiên <b>${ms.replace('+',' nhẹ')}</b>`:''}</div>`:''}
  <div class="x"><b>Thao lược:</b> ${bk?esc(bk):'nguồn chưa ghi'}${h.bk&&h.bk.length>1?` <span class="note">(khác: ${esc(h.bk.slice(1).map(a=>a[0]).filter(s=>s!==bk).join(' / '))})</span>`:''}</div>
  ${h.gold?`<div class="x"><b>Thao lược vàng riêng:</b> ${h.gold.map(([a,b])=>`${esc(a)} <span class="note">(${esc(b)})</span>`).join('; ')}</div>`:''}
  ${pts||gear?`<div class="x">${pts?'<b>Cộng điểm:</b> '+esc(pts):''}${pts&&gear?' · ':''}${gear?'<b>Trang bị:</b> '+esc(gear):''}</div>`:''}</div>`};
 return `<div class="ana">
 ${cur?`<div class="cur"><b>Nhận định</b><p>${cur}</p></div>`:''}
 <div class="agrid"><div><h4>Tóm tắt</h4><ul>
  <li><b>Hệ sát thương:</b> ${esc(prof)}</li>
  <li><b>Hồi binh:</b> ${H.length?esc(H.join('; ')):'<span class="badt">không có</span>'}</li>
  <li><b>Giảm sát thương / Chống Đỡ / Né Tránh:</b> ${R.length?esc(R.join('; ')):'<span class="badt">không có</span>'}</li>
  <li><b>Khống chế:</b> ${C.length?C.map(i=>`${esc(i.sk)} (${esc(i.tg.app.filter(s=>CTRL.has(s)).join(', '))})`).join('; '):'<span class="badt">không có</span>'}</li>
  <li><b>Phe:</b> ${facs.length===1?`cả 3 tướng cùng phe ${esc(facs[0])}`:esc(facs.join(', '))}</li>
  ${order.length?`<li><b>Thứ tự ra đòn (theo Tốc gốc):</b> ${order.map(n=>esc(n)+' '+HCI[n].st[3]).join(' → ')}</li>`:''}
 </ul></div>
 <div><h4>Bổ trợ trong đội</h4><ul>
  ${bonds.map(b=>`<li><b>Duyên ${esc(b.n)}</b> (${esc(b.hit.join(' + '))}): ${esc(b.d)}</li>`).join('')}
  ${comboU.slice(0,8).map(c=>`<li>${c}</li>`).join('')}
  ${refs.map(r=>`<li>${r}</li>`).join('')}
  ${!bonds.length&&!comboU.length&&!refs.length?'<li class="note">Không thấy combo trạng thái hay duyên nào kích hoạt.</li>':''}
 </ul>${warn.length?`<h4>Cần lưu ý</h4><ul>${[...new Set(warn)].map(w=>`<li>${w}</li>`).join('')}</ul>`:''}</div></div>
 <h4>Diễn biến theo thời điểm phát động</h4>
 ${ph.map(([k,l])=>{const a=by(k);return a.length?`<div class="phase"><div class="pl">${l}</div>${a.map(i=>`<div class="pi">${i.fit?lbl(i.fit[0]):'<span class="lb lb-own">Tự mang</span>'} ${nm(i)}<div class="x">${esc(i.d)}</div>${i.fit?`<div class="x why">${esc(i.fit[1])}</div>`:''}</div>`).join('')}</div>`:''}).join('')}
 <h4>Tướng, thao lược và cộng điểm</h4><div class="vh">${team.map(heroLine).join('')}</div>
 ${x.note?`<p class="vnote"><b>Ghi chú của nguồn:</b> ${esc(x.note)}</p>`:''}
 </div>`;
}
