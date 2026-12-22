(async()=>{const sleep=ms=>new Promise(r=>setTimeout(r,ms));location.hash='kho';await sleep(1200);document.querySelector('.ktab[data-ktab=S]').click();await sleep(800);
document.querySelectorAll('#sfTy .chip, #hfFac .chip').forEach((c,i)=>{});
const out=[];for(const sel of ['#skGrid .tile .av','#skGrid .tile','.pick .chip','#hfFac .chip','#sfQ .chip','.chip[aria-pressed=true]']){const e=document.querySelector(sel);if(e){const cs=getComputedStyle(e);out.push([sel,cs.color,cs.backgroundColor,e.outerHTML.slice(0,200)])}}
return out})()
