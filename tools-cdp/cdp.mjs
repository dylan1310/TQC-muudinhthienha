// usage: node cdp.mjs url width height out.png [jsAfterLoad] [mobile]
import {spawn} from 'node:child_process';
const [url,W,H,out,js='',mobile='0']=process.argv.slice(2);
const port=9300+Math.floor(Math.random()*500);
const ch=spawn('google-chrome',['--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars',`--remote-debugging-port=${port}`,'--user-data-dir=/tmp/review/prof'+port,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let tgt;for(let i=0;i<50;i++){try{const l=await (await fetch(`http://127.0.0.1:${port}/json`)).json();tgt=l.find(t=>t.type==='page');if(tgt)break}catch(e){}await sleep(200)}
const ws=new WebSocket(tgt.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
let id=0;const pend={};ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id&&pend[m.id]){pend[m.id](m);delete pend[m.id]}};
const send=(method,params={})=>new Promise(r=>{const i=++id;pend[i]=r;ws.send(JSON.stringify({id:i,method,params}))});
await send('Emulation.setDeviceMetricsOverride',{width:+W,height:+H,deviceScaleFactor:1,mobile:mobile==='1'});
if(process.env.DARK)await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-color-scheme',value:'dark'}]});await send('Page.enable');await send('Page.navigate',{url});await sleep(4000);
if(js){const r=await send('Runtime.evaluate',{expression:js,awaitPromise:true,returnByValue:true});if(r.result?.result?.value!==undefined)console.log(JSON.stringify(r.result.result.value));if(r.result?.exceptionDetails)console.log('EXC',JSON.stringify(r.result.exceptionDetails).slice(0,300))}
await sleep(1500);
if(out!=='-'){const s=await send('Page.captureScreenshot',{format:'png'});(await import('node:fs')).writeFileSync(out,Buffer.from(s.result.data,'base64'))}
ch.kill();process.exit(0);
