#!/usr/bin/env python3
"""Renders the logo PNGs/ICO, the README banner and the GitHub social preview from assets/logo.svg.
Needs: pip install playwright pillow && playwright install chromium"""
import base64, io, os
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'assets')
svg = 'data:image/svg+xml;base64,' + base64.b64encode(open(os.path.join(A, 'logo.svg'), 'rb').read()).decode()

def card(w, h, scale):
    return f'''<body style="margin:0;width:{w}px;height:{h}px;overflow:hidden;background:radial-gradient(700px 420px at 8% 0%,#fff3c4,transparent 70%),radial-gradient(600px 400px at 100% 100%,#e6cf7a,transparent 70%),#f4edcf;font-family:system-ui,sans-serif;color:#2e2819">
<div style="position:absolute;left:{70*scale}px;top:50%;transform:translateY(-50%);width:{700*scale}px">
 <div style="font-size:{78*scale}px;font-weight:800;letter-spacing:-.03em;line-height:1">Type It<br><span style="color:#7b5311">Messy</span></div>
 <div style="font-size:{28*scale}px;margin-top:{22*scale}px;color:#4a3a08">Rough words in. A clear AI prompt out.</div>
 <div style="font-size:{19*scale}px;margin-top:{26*scale}px;color:#72674a">Free MCP server · Claude · ChatGPT · Cursor · Gemini</div>
</div>
<div style="position:absolute;right:{60*scale}px;top:50%;transform:translateY(-50%);text-align:center">
 <img src="{svg}" style="width:{330*scale}px">
 <div style="margin-top:{14*scale}px;display:inline-block;background:#7b5311;color:#fff;border-radius:99px;padding:{9*scale}px {22*scale}px;font:700 {24*scale}px ui-monospace,monospace">@messy build …</div>
</div></body>'''

with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page()
    pg.set_viewport_size({'width': 512, 'height': 512})
    pg.set_content(f'<body style="margin:0"><img src="{svg}" style="width:512px;height:512px">')
    big = Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert('RGBA')
    big.save(os.path.join(A, 'logo-512.png'))
    big.resize((192, 192), Image.LANCZOS).save(os.path.join(A, 'logo-192.png'))
    big.save(os.path.join(A, 'logo.ico'), sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])
    for path, w, h in ((os.path.join(A, 'social-preview.png'), 1280, 640), (os.path.join(ROOT, 'docs', 'images', 'banner.png'), 1280, 440)):
        pg.set_viewport_size({'width': w, 'height': h}); pg.set_content(card(w, h, 1 if h == 640 else .85)); pg.wait_for_timeout(300)
        pg.screenshot(path=path)
    b.close()
