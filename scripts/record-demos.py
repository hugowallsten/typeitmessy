#!/usr/bin/env python3
"""Records the README demos: scripted real sessions of the Type It Messy UI.

Requires: python3, `pip install playwright && playwright install chromium`, ffmpeg, node.
Usage:    python3 scripts/record-demos.py [demo-number ...]
Output:   docs/demos/NN-name.gif (README) and NN-name.mp4
"""
import json, os, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'demos')
W, H = 1100, 700
os.makedirs(OUT, exist_ok=True)

INIT_JS = r"""
(() => {
  const css = document.createElement('style');
  css.textContent = `
  #pm-cur{position:fixed;z-index:100000;width:20px;height:20px;border-radius:50%;background:rgba(123,83,17,.85);border:2px solid #fff;pointer-events:none;transform:translate(-50%,-50%);transition:transform .08s;left:-50px;top:-50px;box-shadow:0 2px 8px rgba(0,0,0,.5)}
  #pm-cur.down{transform:translate(-50%,-50%) scale(.6)}
  #pm-cap{position:fixed;z-index:100001;bottom:14px;pointer-events:none;left:50%;transform:translateX(-50%);background:#7b5311;color:#fff;padding:7px 18px;border-radius:99px;font:600 15px system-ui,sans-serif;box-shadow:0 4px 18px rgba(0,0,0,.5);max-width:80vw;text-align:center;opacity:0;transition:opacity .25s}
  #pm-cap.on{opacity:1}
  #pm-ret{position:fixed;z-index:100002;left:50%;top:50%;transform:translate(-50%,-50%);width:min(760px,86vw);background:#0b0d12;border:2px solid #2fd18a;border-radius:14px;padding:16px 20px;color:#e8eaf0;font:13px/1.5 ui-monospace,Consolas,monospace;box-shadow:0 10px 50px rgba(0,0,0,.7);white-space:pre-wrap;display:none}
  #pm-ret b{display:block;color:#2fd18a;font:700 14px system-ui,sans-serif;margin-bottom:8px}`;
  document.addEventListener('DOMContentLoaded', () => {
    document.head.appendChild(css);
    const c = document.createElement('div'); c.id = 'pm-cur'; document.body.appendChild(c);
    const cap = document.createElement('div'); cap.id = 'pm-cap'; document.body.appendChild(cap);
    const ret = document.createElement('div'); ret.id = 'pm-ret'; document.body.appendChild(ret);
    addEventListener('mousemove', (e) => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
    addEventListener('mousedown', () => c.classList.add('down'), true);
    addEventListener('mouseup', () => c.classList.remove('down'), true);
  });
})();
"""

class Demo:
    def __init__(self, pw, n, name, locale='en-US', mcp=None, settings=None):
        self.n, self.name, self.locale, self.mcp = n, name, locale, mcp
        self.port = 4950 + n
        self.home = tempfile.mkdtemp(prefix='pm-demo-')
        if settings:
            os.makedirs(os.path.join(self.home, '.typeitmessy'), exist_ok=True)
            json.dump(settings, open(os.path.join(self.home, '.typeitmessy', 'settings.json'), 'w'))
        env = dict(os.environ, HOME=self.home, USERPROFILE=self.home, PM_NO_OPEN='1', PM_PORT=str(self.port), PM_CALL_WAIT_S='120')
        args = ['node', os.path.join(ROOT, 'server.js'), '--mcp' if mcp else '--app']
        self.srv = subprocess.Popen(args, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        time.sleep(0.8)
        if mcp:
            self.srv.stdin.write(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call', 'params': {'name': 'at', 'arguments': mcp}}) + '\n')
            self.srv.stdin.flush()
        self.browser = pw.chromium.launch()
        self.tmpvid = tempfile.mkdtemp(prefix='pm-vid-')
        self.ctx = self.browser.new_context(viewport={'width': W, 'height': H}, locale=locale,
                                            record_video_dir=self.tmpvid, record_video_size={'width': W, 'height': H},
                                            permissions=['clipboard-read', 'clipboard-write'])
        self.ctx.add_init_script("try{localStorage.setItem('pmFirstDismissed','1')}catch(e){}")
        self.ctx.add_init_script(INIT_JS)
        self.pg = self.ctx.new_page()
        self.pg.goto(f'http://127.0.0.1:{self.port}/')
        self.pg.wait_for_timeout(900)

    # --- helpers ---
    def cap(self, text, ms=1400):
        self.pg.evaluate("t => { const c = document.getElementById('pm-cap'); c.textContent = t; c.classList.add('on'); }", text)
        self.pg.wait_for_timeout(ms)
    def uncap(self):
        self.pg.evaluate("() => document.getElementById('pm-cap').classList.remove('on')")
    def click(self, sel, pause=350):
        el = self.pg.locator(sel).first
        el.scroll_into_view_if_needed()
        b = el.bounding_box()
        self.pg.mouse.move(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, steps=14)
        self.pg.wait_for_timeout(120)
        self.pg.mouse.down(); self.pg.mouse.up()
        self.pg.wait_for_timeout(pause)
    def type(self, sel, text, delay=38):
        self.click(sel, 100)
        self.pg.keyboard.type(text, delay=delay)
    def set_num(self, sel, value, pause=500):
        self.click(sel, 80)
        self.pg.keyboard.press('Control+A'); self.pg.keyboard.type(str(value), delay=80)
        self.pg.wait_for_timeout(pause)
    def scroll_out(self, to, ms=900):
        self.pg.evaluate("([to, ms]) => { const o = document.getElementById('out'); const from = o.scrollTop, t0 = performance.now(); (function s(){ const k = Math.min(1, (performance.now()-t0)/ms); o.scrollTop = from + (to-from)*k; if (k<1) requestAnimationFrame(s); })(); }", [to, ms])
        self.pg.wait_for_timeout(ms + 200)
    def show_returned(self, hold=3200):
        """Consume the MCP reply (the prompt going back to the AI). Nothing is drawn on screen."""
        line = self.srv.stdout.readline()
        text = json.loads(line)['result']['content'][0]['text']
        self.pg.wait_for_timeout(300)  # the AI's reply is read (proves the prompt came back) but not drawn over the app
    def finish(self):
        self.pg.wait_for_timeout(500)
        vpath = self.pg.video.path()
        self.ctx.close(); self.browser.close()
        self.srv.kill()
        base = os.path.join(OUT, f'{self.n:02d}-{self.name}')
        webm = base + '.webm'
        shutil.move(vpath, webm)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', webm, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', base + '.mp4'], check=True)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', webm, '-vf', 'fps=8,scale=760:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=48:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle', base + '.gif'], check=True)
        os.remove(webm)
        shutil.rmtree(self.home, ignore_errors=True); shutil.rmtree(self.tmpvid, ignore_errors=True)
        print(f'  -> {os.path.basename(base)}.gif {os.path.getsize(base + ".gif") // 1024} KB, .mp4 {os.path.getsize(base + ".mp4") // 1024} KB', flush=True)

# ------------------------------------------------------------------ demos
def d01(pw):
    d = Demo(pw, 1, 'send-straight-back', mcp={'text': '@messy build a page for my bakery where the button should bounce and the menu slides in, works on mobile'}, settings={'pack': 'webb', 'phases': 3})
    d.cap('In your AI chat you write:  @messy build ...', 1800)
    d.cap('A window opens with a clear version. Your AI waits', 2000)
    d.scroll_out(500, 1200)
    d.cap('Press Send and it goes straight back to your AI', 1000)
    d.click('#send', 2600); d.show_returned(); d.finish()

def d02(pw):
    d = Demo(pw, 2, 'functions')
    d.cap('Type @messy and a space: every function pops up', 900)
    d.type('#in', '@messy ', delay=90); d.pg.wait_for_timeout(2000)
    d.pg.keyboard.type('bu', delay=150); d.pg.keyboard.press('Enter'); d.pg.wait_for_timeout(500)
    d.pg.keyboard.type('a todo app, shared lists, login with google', delay=28)
    d.cap('@messy build gives a phased plan with stop points', 2200); d.finish()

def d03(pw):
    d = Demo(pw, 3, 'industry-words', settings={'pack': 'webb'})
    d.click('.tabbtn[data-tab="packs"]', 900)
    d.cap('Pick your industry', 1200)
    d.type('#in', 'the button should be bouncy and there should be grey boxes while loading', delay=30)
    d.cap('Everyday words become the professional term', 2600)
    d.scroll_out(600, 1100); d.finish()

def d04(pw):
    d = Demo(pw, 4, 'roleplay')
    d.type('#in', '@messy roleplay you are an angry customer who wants a refund, i work in the shop', delay=28)
    d.cap('Messy builds the roleplay instructions', 2200)
    d.scroll_out(500, 1200); d.finish()

def d05(pw):
    d = Demo(pw, 5, 'expert')
    d.type('#in', '@messy expert design a logo for my bakery, warm but not childish', delay=30)
    d.cap('The AI gets an expert role in the field you name', 2600); d.finish()

def d06(pw):
    d = Demo(pw, 6, 'connect-any-ai')
    d.cap('Connect your AI in 3 steps', 800)
    d.click('.tabbtn[data-tab="connect"]', 900)
    d.cap('1. Pick your app', 400); d.click('.appbtn:nth-child(3)', 1200)
    d.cap('2. Copy the ready-made message', 400); d.click('#connCopy', 1400)
    d.cap('3. Paste it into that AI, restart, type: @messy say hello', 2600); d.finish()

DEMOS = [d01, d02, d03, d04, d05, d06]

if __name__ == '__main__':
    from playwright.sync_api import sync_playwright
    want = {int(a) for a in sys.argv[1:]} or set(range(1, len(DEMOS) + 1))
    with sync_playwright() as pw:
        for i, fn in enumerate(DEMOS, 1):
            if i in want:
                print(f'demo {i}: {fn.__name__}', flush=True)
                fn(pw)
