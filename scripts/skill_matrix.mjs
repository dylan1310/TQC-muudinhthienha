// Export the hero × skill fit matrix computed by the page's own skMatch() (no second copy of the rules).
// Writes docs/hero_skill_matrix.csv (score per pair, prefix x = Không hợp, ~ = Tạm được)
// and docs/hero_skill_top.csv (best 5 skills of each type per hero, ranked like the hero page: fit + quality + meta use),
// and prints how the verdicts line up with hero/skill pairs used in the meta lineups.
// Run: node scripts/skill_matrix.mjs
import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';
const ROOT=path.join(path.dirname(fileURLToPath(import.meta.url)),'..');
const html=fs.readFileSync(path.join(ROOT,'site/index.html'),'utf8');
const D=JSON.parse(fs.readFileSync(path.join(ROOT,'site/data.json'),'utf8'));
const a=html.indexOf('// ---- ma trận độ hợp tướng × chiến pháp ----'),b=html.indexOf('const lbl=v=>',a);
const SCI={},HCI={};D.SC.forEach(s=>SCI[s.n]=s);D.HC.forEach(h=>HCI[h.n]=h);
const {skMatch,skRank}=new Function('SCI','HCI','SKPF',html.slice(a,b)+';return{skMatch,skRank}')(SCI,HCI,D.SKP);
const H=D.HC.filter(h=>h.st),S=D.SC;
const q=v=>/[",]/.test(v)?`"${String(v).replace(/"/g,'""')}"`:v;
const rows=[['Tướng','Võ','Trí','Thống','Tốc',...S.map(s=>s.n)].map(q).join(',')];
const use={};for(const x of D.L)for(const h of x.heroes)for(const z of h.sk||[])for(const t of z.split(/\s*(?:\/|>|,)\s*/)){const k=h.n+'|'+t.trim();if(SCI[t.trim()]&&HCI[h.n]?.st)use[k]=(use[k]||0)+1}
const own=new Set(D.HC.map(h=>h.own).filter(Boolean));
const top=[['Tướng','Loại','Hạng','Chiến pháp','Độ hợp','Điểm xếp hạng','Số lần tướng này mang','Lý do'].join(',')];
for(const h of H){const r=S.map(s=>({s,m:skMatch(h.n,s.n)}));
 rows.push([h.n,...h.st,...r.map(({m})=>(m.v==='Không hợp'?'x':m.v==='Tạm được'?'~':'')+m.sc)].map(q).join(','));
 for(const t of['Chỉ huy','Chủ động','Truy kích','Bị động'])S.filter(s=>s.t===t&&!s.stub&&!own.has(s.n)).map(s=>({s,m:skRank(h.n,s.n,use[h.n+'|'+s.n]||0)})).filter(x=>x.m.v==='Hợp'||x.m.pc&&x.m.v!=='Không hợp').sort((x,y)=>y.m.rk-x.m.rk).slice(0,5).forEach((x,i)=>top.push([h.n,t,i+1,x.s.n,x.m.v,x.m.rk,x.m.pc,x.m.why].map(q).join(',')))}
fs.writeFileSync(path.join(ROOT,'docs/hero_skill_matrix.csv'),rows.join('\n')+'\n');
fs.writeFileSync(path.join(ROOT,'docs/hero_skill_top.csv'),top.join('\n')+'\n');
// meta check
const tally={'Hợp':0,'Tạm được':0,'Không hợp':0},bad=[];
for(const[k,c]of Object.entries(use)){const[n,s]=k.split('|');const m=skMatch(n,s);tally[m.v]+=c;if(m.v==='Không hợp')bad.push([c,n,s,m.why])}
console.log('pairs used in meta lineups, weighted by count:',tally);
bad.sort((x,y)=>y[0]-x[0]).slice(0,+process.argv[2]||40).forEach(x=>console.log(x.join(' | ')));
