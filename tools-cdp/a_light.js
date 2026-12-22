document.documentElement.dataset.theme='light';(async()=>{const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const res={};const tabs=['doi-hinh','kho','ke-hoach','tuong','kien-thuc'];
function parse(c){const m=c.match(/[\d.]+/g);if(!m)return null;let [r,g,b,a]=m.map(Number);if(c.startsWith('color(srgb')){r*=255;g*=255;b*=255}return {r,g,b,a:a===undefined?1:a}}
function lum({r,g,b}){const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(r)+.7152*f(g)+.0722*f(b)}
function bgOf(el){let layers=[];for(let e=el;e;e=e.parentElement){const c=parse(getComputedStyle(e).backgroundColor);if(c&&c.a>0){layers.push(c);if(c.a>=1)break}}let base={r:255,g:255,b:255};if(!layers.length||layers[layers.length-1].a<1){base=parse(getComputedStyle(document.body).backgroundColor)}for(let i=layers.length-1;i>=0;i--){const l=layers[i];base={r:l.r*l.a+base.r*(1-l.a),g:l.g*l.a+base.g*(1-l.a),b:l.b*l.a+base.b*(1-l.a)}}return base}
function opac(el){let o=1;for(let e=el;e;e=e.parentElement)o*=+getComputedStyle(e).opacity;return o}
for(const t of tabs){location.hash=t;await sleep(1500);
 document.querySelectorAll('details').forEach(d=>{if(d.closest('section:not([hidden])'))d.open=true});await sleep(800);
 const bad={};
 for(const el of document.querySelectorAll('body *')){if(el.closest('section[hidden]'))continue;
  const txt=[...el.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).map(n=>n.textContent.trim()).join(' ');if(!txt)continue;
  const r=el.getBoundingClientRect();if(!r.width)continue;const cs=getComputedStyle(el);
  let fg=parse(cs.color);const bg=bgOf(el);const o=opac(el)*fg.a;fg={r:fg.r*o+bg.r*(1-o),g:fg.g*o+bg.g*(1-o),b:fg.b*o+bg.b*(1-o)};
  const L1=lum(fg),L2=lum(bg);const cr=(Math.max(L1,L2)+.05)/(Math.min(L1,L2)+.05);
  const big=parseFloat(cs.fontSize)>=24||(parseFloat(cs.fontSize)>=18.66&&+cs.fontWeight>=700);
  if(cr<(big?3:4.5)){const key=(el.tagName.toLowerCase()+'.'+[...el.classList].join('.')+' <'+(el.parentElement.className||el.parentElement.tagName)+'>')+' '+cs.color+' on '+`rgb(${bg.r|0},${bg.g|0},${bg.b|0})`+' fs'+cs.fontSize;if(!bad[key])bad[key]={cr:+cr.toFixed(2),n:0,ex:txt.slice(0,40)};bad[key].n++}}
 res[t]=bad}
return res})()
