'use strict';
const test = require('node:test');
const assert = require('node:assert');
const { spawn } = require('node:child_process');
const fs = require('node:fs'), os = require('node:os'), path = require('node:path');

const SERVER = path.join(__dirname, '..', 'server.js');
const PORT = 5600 + Math.floor(Math.random() * 50);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function start(home, args) {
  const p = spawn(process.execPath, [SERVER, ...args], { env: Object.assign({}, process.env, { HOME: home, USERPROFILE: home, PM_PORT: String(PORT), PM_NO_OPEN: '1' }) });
  const waiting = new Map(); let buf = '';
  p.stdout.on('data', (d) => { buf += d; let i; while ((i = buf.indexOf('\n')) >= 0) { const line = buf.slice(0, i); buf = buf.slice(i + 1); try { const m = JSON.parse(line); waiting.get(m.id)?.(m); } catch {} } });
  p.stderr.resume();
  let n = 0;
  p.rpc = (method, params) => new Promise((res) => { const id = ++n; waiting.set(id, res); p.stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n'); });
  return p;
}
const up = async () => { for (let i = 0; i < 50; i++) { try { await fetch(`http://127.0.0.1:${PORT}/api/pending`); return; } catch { await sleep(100); } } throw new Error('no server'); };
const pending = async () => (await (await fetch(`http://127.0.0.1:${PORT}/api/pending`)).json()).pending;

test('a prompt from a second process shows in the already open app, and the answer gets back', async (t) => {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), 'am-'));
  const app = start(home, ['--ui']); await up();
  const mcp = start(home, ['--mcp']); t.after(() => { app.kill(); mcp.kill(); });
  await mcp.rpc('initialize', {}); await sleep(300);
  const call = mcp.rpc('tools/call', { name: 'at', arguments: { text: '@messy hello' } });
  let list = [];
  for (let i = 0; i < 50 && !list.length; i++) { await sleep(100); list = await pending(); }
  assert.strictEqual(list.length, 1);
  await fetch(`http://127.0.0.1:${PORT}/api/send`, { method: 'POST', body: JSON.stringify({ id: list[0].id, text: 'FINISHED PROMPT', line: { mode: 'none' } }) });
  assert.match((await call).result.content[0].text, /FINISHED PROMPT/);
});

test('direct mode answers at once, with no window', async (t) => {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), 'am-'));
  const mcp = start(home, ['--mcp']); t.after(() => mcp.kill());
  await mcp.rpc('initialize', {});
  const r = await mcp.rpc('tools/call', { name: 'at', arguments: { text: '@messy fix the login bug', direct: true } });
  assert.match(r.result.content[0].text, /<user_prompt>[\s\S]*login bug/i);
});
