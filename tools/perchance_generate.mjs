#!/usr/bin/env node
// Adaptador local de Perchance AI Image Generator para candidatos sintéticos.
// Usa Chrome con perfil temporal y ventana normal; no intenta saltar Cloudflare/Turnstile.
// Uso: node tools/perchance_generate.mjs --query "model" --query-id q003 --out-dir <abs> ...
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';

function arg(name, def) {
  const i = process.argv.indexOf('--' + name);
  return i >= 0 ? process.argv[i + 1] : def;
}
const query = arg('query'); const queryId = arg('query-id', 'query');
const style = arg('style', 'Professional Photo'); const aspect = arg('aspect', 'Portrait');
const count = parseInt(arg('count', '2'), 10); const timeoutS = parseInt(arg('timeout', '240'), 10);
const outDir = arg('out-dir'); const generatorUrl = arg('url', 'https://perchance.org/ai-text-to-image-generator');
if (!query || !outDir) { console.error('Uso: --query TEXTO --out-dir RUTA [--query-id q001 --style "Professional Photo" --aspect Portrait --count 2 --timeout 240]'); process.exit(2); }
const sleep = ms => new Promise(r => setTimeout(r, ms));
function chromePath() {
  const cands = [process.env.CHROME_PATH, 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe', 'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe', 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe', 'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe'].filter(Boolean);
  for (const c of cands) if (fs.existsSync(c)) return c;
  throw new Error('No se encontró Chrome/Edge local');
}
function connect(wsUrl) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(wsUrl); let id = 0; const pending = new Map();
    ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); p(m); } };
    ws.onerror = () => reject(new Error('CDP WebSocket error'));
    ws.onopen = () => { const api = { ws,
      send: (method, params = {}) => new Promise((res, rej) => { const i = ++id; pending.set(i, m => m.error ? rej(new Error(method + ': ' + JSON.stringify(m.error))) : res(m)); ws.send(JSON.stringify({ id: i, method, params })); }),
      evaluate: async expr => { const m = await api.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true }); if (m.result?.exceptionDetails) throw new Error(m.result.exceptionDetails.text || 'Runtime evaluate error'); return m.result?.result?.value; }
    }; resolve(api); };
  });
}
const rm = (c) => { try { c.ws.close(); } catch {} };
let chrome = null, profileDir = null, port = 9450 + (process.pid % 300);
try {
  fs.mkdirSync(outDir, { recursive: true });
  // La app puede lanzar Node con un entorno donde %TEMP% no es escribible.
  // Preferir una base explícita del proyecto (trazo_perchance.py la define).
  const tmpBase = process.env.TRAZO_PERCHANCE_TMP || os.tmpdir();
  fs.mkdirSync(tmpBase, { recursive: true });
  profileDir = fs.mkdtempSync(path.join(tmpBase, 'trazo-perchance-'));
  // Guardar diagnóstico de Chrome dentro de la ejecución (sin consola visible).
  const chromeLog = fs.openSync(path.join(outDir, 'chrome_stderr.log'), 'a');
  fs.writeSync(chromeLog, `node=${process.execPath} tmpBase=${tmpBase} profile=${profileDir} port=${port} chrome=${chromePath()} TMP=${process.env.TEMP || ''} LOCALAPPDATA=${process.env.LOCALAPPDATA || ''}\n`);
  chrome = spawn(chromePath(), ['--remote-debugging-port=' + port, '--user-data-dir=' + profileDir, '--no-first-run', '--no-default-browser-check', '--disable-gpu', '--window-size=1280,1600', '--window-position=-2200,-2200', 'about:blank'], { stdio: ['ignore', chromeLog, chromeLog], windowsHide: false, detached: true });
  fs.writeSync(chromeLog, `chrome_pid=${chrome.pid || 'none'}\n`);
  chrome.on('error', e => { try { fs.appendFileSync(path.join(outDir, 'chrome_stderr.log'), `chrome_error_event=${e && e.message}\n`); } catch {} });
  chrome.on('exit', (code, signal) => { try { fs.appendFileSync(path.join(outDir, 'chrome_stderr.log'), `chrome_exit code=${code} signal=${signal}\n`); } catch {} });
  let targets = null;
  for (let i = 0; i < 40; i++) { await sleep(1000); try { targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json(); if (targets.some(t => t.type === 'page')) break; } catch {} }
  if (!targets) throw new Error('CDP no respondió');
  const page = targets.find(t => t.type === 'page'); if (!page) throw new Error('No hay página en Chrome');
  const pc = await connect(page.webSocketDebuggerUrl); await pc.send('Page.enable'); await pc.send('Runtime.enable'); await pc.send('Page.navigate', { url: generatorUrl }); rm(pc);
  // esperar el iframe del generador, dejando que la verificación normal de Cloudflare ocurra sola
  let iframeTarget = null; let challenged = false; let sawGenerator = false;
  for (let i = 0; i < 70; i++) {
    await sleep(1000); targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
    iframeTarget = targets.find(t => t.type === 'iframe' && /perchance\.org\/ai-text-to-image-generator/.test(t.url)); 
    const pg = targets.find(t => t.type === 'page'); if (pg && /Just a moment|Verifying|Performing security verification/i.test(pg.title || '')) challenged = true;
    if (iframeTarget) { sawGenerator = true; break; }
  }
  if (!sawGenerator) throw new Error((challenged ? 'CLOUDFLARE_VERIFICATION_REQUIRED: ' : 'NO_GENERATOR_IFRAME: ') + 'la ventana normal no superó la verificación a tiempo; no se intenta bypass');
  let c = null, state = null;
  for (let i = 0; i < 40; i++) {
    try { c = await connect(iframeTarget.webSocketDebuggerUrl); await c.send('Runtime.enable'); state = await c.evaluate(`JSON.stringify({textarea:!![...document.querySelectorAll('textarea')].find(e=>e.dataset.name==='description'),button:!!document.getElementById('generateButtonEl'),sel:[...document.querySelectorAll('select')].length})`); if (state && JSON.parse(state).button) break; rm(c); c = null; } catch {}
    await sleep(1000);
  }
  if (!c) throw new Error('NO_GENERATOR_UI');
  // 1) prompt; la página se re-renderiza después del input
  await c.evaluate(`(()=>{const ta=[...document.querySelectorAll('textarea')].find(e=>e.dataset.name==='description');const d=Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value');d.set.call(ta,${JSON.stringify(query)});ta.dispatchEvent(new Event('input',{bubbles:true}));return ta.value})()`);
  await sleep(1200);
  async function setByOption(optionText, value) {
    const expr = `(()=>{const s=[...document.querySelectorAll('select')].find(x=>[...x.options].some(o=>o.text===${JSON.stringify(optionText)}));if(!s)return {ok:false,why:'missing select ${optionText.replaceAll("'", "")}'};s.value=${JSON.stringify(value)};s.dispatchEvent(new Event('input',{bubbles:true}));s.dispatchEvent(new Event('change',{bubbles:true}));return {ok:true,v:s.value,t:s.options[s.selectedIndex]?.text}})()`;
    let r = null; for (let k = 0; k < 5; k++) { r = await c.evaluate(expr); if (r && r.ok) break; await sleep(500); }
    if (!r?.ok) throw new Error('No se pudo configurar ' + optionText + ': ' + JSON.stringify(r)); await sleep(700); return r;
  }
  await setByOption('Professional Photo', 'ref:optionKeyName:Professional Photo').catch(async () => { await setByOption(style, 'ref:optionKeyName:' + style); });
  await setByOption('Portrait', '512x768'); await setByOption('2', String(count));
  const before = JSON.parse(await c.evaluate(`JSON.stringify({prompt:[...document.querySelectorAll('textarea')].find(e=>e.dataset.name==='description')?.value,selects:[...document.querySelectorAll('select')].map(s=>({v:s.value,t:s.options[s.selectedIndex]?.text}))})`));
  if (before.prompt !== query) throw new Error('Prompt no quedó escrito: ' + before.prompt);
  if (!before.selects.some(s => s.t === 'Professional Photo' || s.t === style)) throw new Error('Estilo no quedó configurado');
  if (!before.selects.some(s => s.v === '512x768')) throw new Error('Aspecto no quedó configurado');
  await c.evaluate(`document.getElementById('generateButtonEl').click(); 'clicked'`);
  // 2) esperar imágenes en iframes image-generation.perchance.org (targets separados)
  let got = []; let lastError = '';
  for (let i = 0; i < Math.ceil(timeoutS / 2); i++) {
    await sleep(2000); targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
    const embeds = targets.filter(t => t.type === 'iframe' && t.url.startsWith('https://image-generation.perchance.org/'));
    got = [];
    for (const t of embeds) {
      let cc = null;
      try {
        cc = await connect(t.webSocketDebuggerUrl); await cc.send('Runtime.enable');
        const val = await cc.evaluate(`JSON.stringify([...document.querySelectorAll('img')].map(i=>({src:i.src,w:i.naturalWidth,h:i.naturalHeight})).filter(i=>i.src.startsWith('data:image/')))`);
        for (const im of JSON.parse(val || '[]')) got.push({ ...im, target: t.id });
        const txt = await cc.evaluate(`document.body ? document.body.innerText.slice(0,600) : ''`); if (txt) lastError = txt;
      } catch {} finally { if (cc) rm(cc); }
    }
    // dedupe by src prefix/length hash
    const seen = new Set(); got = got.filter(x => { const k = x.src.slice(0, 120) + ':' + x.src.length; if (seen.has(k)) return false; seen.add(k); return true; });
    if (got.length >= count) break;
  }
  if (got.length < count) throw new Error('NO_IMAGES: se esperaban ' + count + ' y llegaron ' + got.length + (lastError ? '; ' + lastError.slice(0, 300) : ''));
  // 3) guardar bytes originales
  const stamp = new Date().toISOString().replace(/[-:.TZ]/g, '').slice(0, 15); const images = [];
  for (let i = 0; i < got.length && images.length < count; i++) {
    const g = got[i]; const m = /^data:image\/([a-zA-Z0-9+.-]+);base64,(.*)$/s.exec(g.src || ''); if (!m) continue;
    const ext = m[1].toLowerCase() === 'jpeg' ? 'jpg' : m[1].toLowerCase(); const b64 = m[2]; const buf = Buffer.from(b64, 'base64');
    if (buf.length < 1024) continue;
    const fn = `${queryId}_${stamp}_${String(images.length + 1).padStart(2, '0')}.${ext}`; const fp = path.join(outDir, fn); fs.writeFileSync(fp, buf);
    images.push({ path: fp, filename: fn, width: g.w, height: g.h, bytes: buf.length, mime: 'image/' + m[1].toLowerCase() });
  }
  if (images.length < count) throw new Error('No se pudieron decodificar suficientes imágenes: ' + images.length);
  const result = { ok: true, query_id: queryId, query, style, aspect, count, generator_url: generatorUrl, provider: 'perchance.org', synthetic: true, canonical: false, output_dir: outDir, tool: 'Chrome CDP normal window, isolated temporary profile, no CAPTCHA bypass', images };
  console.log('PERCHANCE_RESULT ' + JSON.stringify(result));
} catch (e) {
  console.error('PERCHANCE_ERROR ' + (e && e.message ? e.message : String(e)));
  console.log('PERCHANCE_RESULT ' + JSON.stringify({ ok: false, error: String(e && e.message ? e.message : e), query_id: queryId, query, style, aspect, count, synthetic: true, canonical: false }));
  process.exitCode = 1;
} finally {
  if (chrome && chrome.pid) { try { spawnSync('taskkill', ['/PID', String(chrome.pid), '/T', '/F'], { stdio: 'ignore' }); } catch {} }
  if (profileDir) { for (let k = 0; k < 4; k++) { try { fs.rmSync(profileDir, { recursive: true, force: true }); break; } catch { await new Promise(r => setTimeout(r, 500)); } } }
}
