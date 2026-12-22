// ===== Trận hình và vị trí =====
const FX={'Cơ Hình':{F:1,zh:'箕形',fr:'giảm 6% sát thương phải nhận',bk:'tăng 12% sát thương gây ra',use:'1 tướng chịu đòn đứng trước, 2 tướng gây sát thương hoặc hỗ trợ đứng sau'},
'Nhạn Hình':{F:2,zh:'雁形',fr:'+20 Thống Lĩnh (mỗi tướng 40% bị nhắm)',bk:'tăng 15% sát thương gây ra (20% bị nhắm)',use:'2 tướng trụ đứng trước, 1 tướng dồn sát thương đứng sau'},
'Trùy Hình':{F:1,zh:'锥形',fr:'tăng 16% sát thương gây ra (60% bị nhắm)',bk:'giảm 5% sát thương phải nhận',use:'1 tướng vừa trụ vừa đánh (phản kích, hút đòn) đứng trước'},
'Ngư Lân':{F:1,zh:'鱼鳞',fr:'+12% Né Tránh (60% bị nhắm)',bk:'+8% Hội Tâm và Kỳ Mưu',use:'tướng hàng trước có Né Tránh'},
'Phương Viên':{F:2,zh:'方圆',fr:'giảm 5% sát thương phải nhận, 2 tướng chia đòn',bk:'+40% tỉ lệ Liên Kích',use:'tướng hàng sau cần Liên Kích (đánh thường nhiều lần)'},
'Phong Thi':{F:2,zh:'锋矢',fr:'giảm 5% sát thương phải nhận (40% bị nhắm)',bk:'+40% hiệu quả Liên Kích',use:'tướng Liên Kích đứng sau'},
'Yển Nguyệt':{F:2,zh:'偃月',fr:'tăng 14% sát thương gây ra',bk:'giảm 5% sát thương phải nhận',use:'2 tướng đánh mạnh đứng trước'},
'Nhất Tự':{F:3,zh:'一字',fr:'cả 3 giảm 8% sát thương phải nhận',bk:'',use:'mặc định, dùng khi chưa mở trận khác'}};
const FRONTFX={1:'Thế trận 1 hàng trước: hàng trước phe mình giảm 12% sát thương nhận (theo Trí Lực), bị nhắm cố định 85%.',2:'Thế trận 2 hàng trước: tướng Thống thấp nhất tăng 20% sát thương lên hàng trước địch; mỗi hiệp thêm một đòn 160% lên 1–2 địch.',3:'Thế trận 3 hàng trước: cuối mỗi hiệp tướng Trí cao nhất gây 60% mưu lược toàn địch (thêm theo tổng lượng hồi binh).'};
function formRec(x,names){
 const k=tkey(names);const cnt={};const by={};
 for(const y of L){if(!y.fc||tkey(y)!==k)continue;cnt[y.fc]=(cnt[y.fc]||0)+(SW[y.src]||0.5);(by[y.fc]??={})[y.src]=(by[y.fc][y.src]||0)+1}
 let arr=Object.entries(cnt).sort((a,b)=>b[1]-a[1]);
 if(x.fc&&!arr.length)arr=[[x.fc,1]];
 return{best:arr[0]?.[0]||null,alts:arr.slice(1).map(a=>a[0]),by,cnt}
}
function tankScore(n,sk){
 const h=HCI[n]||{};const st=h.st||[80,80,90,60];const why=[];let s=st[2];
 if((h.role||[]).some(r=>/Phòng ngự|Hàng trước/.test(r))){s+=25;why.push('vai trò phòng ngự')}
 const all=[h.ownDesc||'',...sk.map(z=>SCI[z]?.d||'')].join(' ');
 if(/Khiêu Khích/.test(all)&&!/Khiêu Khích (bị|đang)/.test(all)){s+=40;why.push('có Khiêu Khích kéo đòn')}
 if(/tự (giảm|tăng)[^.]{0,30}(sát thương (phải )?nhận|Thống Lĩnh)|bản thân[^.]{0,30}giảm[^.]{0,20}sát thương|Như Tắm Gió Xuân|tự hồi quân/i.test(all)){s+=10;why.push('tự giảm sát thương hoặc tự hồi')}
 if(/Đứng hàng sau: hệ số tăng/.test(h.ownDesc||'')){s-=40;why.push('tự mang mạnh hơn khi đứng sau')}
 if(/hàng trước/.test(h.ownDesc||'')&&/Nếu đứng hàng trước/.test(h.ownDesc||'')){s+=15;why.push('tự mang có thưởng khi đứng trước')}
 const main=Math.max(st[0],st[1]);if(main>=110&&!(h.role||[]).some(r=>/Phòng ngự/.test(r))){s-=15;why.push('chủ lực sát thương, nên giữ an toàn')}
 return{n,s,ts:st[2],why}
}
function formBlock(x,team){
 const names=team.map(t=>t.n);const fr=formRec(x,x.ott?x.heroes.map(h=>h.sub||h.n):names);
 const f=fr.best||'Cơ Hình';const fx=FX[f]||FX['Cơ Hình'];
 const sc=team.map(t=>tankScore(t.n,t.sk)).sort((a,b)=>b.s-a.s);
 const front=sc.slice(0,fx.F),back=sc.slice(fx.F);
 const src=fr.by[f]?Object.entries(fr.by[f]).map(([s0,c])=>`${SNAME[s0]}${c>1?' ×'+c:''}`).join(', '):'';
 const pr=p=>`<b>${esc(p.n)}</b> <span class="x">(Thống ${p.ts}${p.why.length?'; '+esc(p.why.join(', ')):''})</span>`;
 return{f,front:front.map(p=>p.n),back:back.map(p=>p.n),html:`<div class="formb"><h4>Trận hình và vị trí</h4>
 <p><b>Trận ${esc(f)}</b> <span class="x">(${fx.zh})</span> ${fr.best?`<span class="note">· nguồn dùng: ${esc(src)}${fr.alts.length?' · trận khác từng dùng: '+esc(fr.alts.join(', ')):''}</span>`:'<span class="note">· nguồn chưa ghi trận cho bộ này, đề xuất mặc định</span>'}</p>
 <div class="fgrid"><div class="frow"><div class="pl">Hàng trước (${fx.F})</div>${front.map(pr).join('<br>')}<div class="x">${esc(fx.fr)}</div></div>${back.length?`<div class="frow"><div class="pl">Hàng sau (${back.length})</div>${back.map(pr).join('<br>')}<div class="x">${esc(fx.bk)}</div></div>`:''}</div>
 <p class="x">Trận này hợp khi: ${esc(fx.use)}. ${esc(FRONTFX[fx.F]||'')}</p>
 <p class="note">Vị trí do thư viện tự xếp theo Thống Lĩnh, vai trò và hiệu ứng tự mang hay chiến pháp (Khiêu Khích, tự hồi, thưởng theo hàng). Các nguồn không ghi vị trí cụ thể, nên bạn hãy thử đổi nếu tướng hàng trước bị dồn chết quá sớm.</p></div>`};
}
