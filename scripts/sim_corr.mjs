// Check the battle sim against the community tier lists.
// Runs a round robin of the best-rated teams of a season in headless Chrome and
// prints the Spearman correlation between consensus tier and sim win rate
// (1 = sim agrees fully with the tier lists, 0 = no relation).
//
// Usage:
//   (cd site && python3 -m http.server 8000) &
//   node scripts/sim_corr.mjs [--url http://localhost:8000/] [--season 1] [--n 40] [--games 20] [--rows]
// Needs Node 18+ (global fetch and WebSocket; Node 21+ for WebSocket) and Chrome.
// Set CHROME=/path/to/chrome when Chrome is not in the default macOS place.
import {spawn} from 'node:child_process';
import {mkdtempSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';

const arg = (k, d) => {const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d};
const URL0 = arg('url', 'http://localhost:8000/');
const SEASON = arg('season', '1'), N = +arg('n', 40), GAMES = +arg('games', 20);
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const port = 9400 + Math.floor(Math.random() * 400);
const dir = mkdtempSync(join(tmpdir(), 'tqc-simcorr-'));
const ch = spawn(CHROME, ['--headless=new', '--disable-gpu', `--remote-debugging-port=${port}`, `--user-data-dir=${dir}`, 'about:blank'], {stdio: 'ignore'});
const sleep = ms => new Promise(r => setTimeout(r, ms));
const done = async code => {ch.kill(); await sleep(300); try {rmSync(dir, {recursive: true, force: true})} catch {} process.exit(code)};
ch.on('error', e => {console.error(`Cannot start Chrome (${e.message}). Set CHROME=/path/to/chrome.`); try {rmSync(dir, {recursive: true, force: true})} catch {} process.exit(2)});

let tgt;
for (let i = 0; i < 50 && !tgt; i++) {
  try {tgt = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page')} catch {}
  if (!tgt) await sleep(200);
}
if (!tgt) {console.error('Chrome did not start. Set CHROME=/path/to/chrome.'); await done(2)}
const ws = new WebSocket(tgt.webSocketDebuggerUrl);
await new Promise(r => ws.onopen = r);
let id = 0; const pend = {};
ws.onmessage = e => {const m = JSON.parse(e.data); if (m.id && pend[m.id]) {pend[m.id](m); delete pend[m.id]}};
const send = (method, params = {}) => new Promise(r => {const i = ++id; pend[i] = r; ws.send(JSON.stringify({id: i, method, params}))});

const u = new URL(URL0); u.searchParams.set('simcorr', '1'); u.hash = 'mo-phong';
await send('Page.enable');
await send('Page.navigate', {url: u.href});
let ready = false;
for (let i = 0; i < 60 && !ready; i++) {
  await sleep(500);
  const r = await send('Runtime.evaluate', {expression: "typeof tqcSimCorr==='function'&&/\\d/.test(document.getElementById('cnt')?.textContent||'')", returnByValue: true});
  ready = r.result?.result?.value === true;
}
if (!ready) {console.error('Page did not load or has no tqcSimCorr hook: ' + u.href); await done(2)}
const expr = `(async()=>{const s=document.getElementById('season');if(s.value!==${JSON.stringify(SEASON)}){s.value=${JSON.stringify(SEASON)};s.dispatchEvent(new Event('change'));await new Promise(r=>setTimeout(r,800))}return tqcSimCorr({n:${N},N:${GAMES}})})()`;
const t0 = Date.now();
const r = await send('Runtime.evaluate', {expression: expr, awaitPromise: true, returnByValue: true});
const v = r.result?.result?.value;
if (!v) {console.error('Run failed', JSON.stringify(r.result?.exceptionDetails || r).slice(0, 500)); await done(1)}
console.log(`season ${v.season}: ${v.teams} teams, ${v.gamesPerPair} games per pair, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
console.log(`Spearman (tier vs win rate): ${v.spearman}`);
console.log(`Spearman, teams with every skill read (${v.fullCoverageTeams}): ${v.spearmanFullCoverage ?? 'too few'}`);
if (process.argv.includes('--rows')) console.table(v.rows);
await done(0);
