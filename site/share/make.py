"""Makes the picture that appears when someone shares a link, one for each language: python3 site/share/make.py. It needs Playwright and Chrome.
It is the drawing of the first page, with its spheres open in six pieces, and the words come from that page. site/share.py puts it in every page.
WhatsApp shows it very small, and wants a file of 300 KB at most, so the words are large and it is a JPEG: a PNG of the spheres weighs six times more."""
import functools
import pathlib
import subprocess
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import serve
import share

PAGE = """<!DOCTYPE html><html data-theme="dark"><meta charset="utf-8"><link rel="stylesheet" href="home/tokens.css">
<script type="importmap">{"imports":{"three":"./base/vendor/three.module.min.js"}}</script>
<style>body{margin:0;background:#050507;color:var(--t);font-family:var(--font);overflow:hidden}canvas{position:absolute;inset:0;width:100%;height:100%}
div{position:absolute;left:64px;top:0;height:630px;width:600px;display:flex;flex-direction:column;justify-content:center;gap:34px}
h1{margin:0;font-size:134px;line-height:.92;font-weight:600;letter-spacing:-.03em}p{margin:0;font-size:41px;line-height:1.2;font-weight:500;color:var(--t)}</style>
<canvas></canvas><div><h1>NAME</h1><p>ABOUT</p></div>
<script type="module">
import { Vector4 } from 'three';
import swarm from './home/swarm.js';
await Promise.all(['500 41px Gabarito', '600 134px Gabarito'].map(f => document.fonts.load(f)));
const s = swarm(document.querySelector('canvas')), hand = new Vector4(0, 0, 0, 0);
s.look(true, '#7b8490'); s.size(1200, 630, [640, 30, 1150, 600]); s.turn(1);
for (let i = 0; i < 420; i++) s.step(1 / 60, 4 + i / 60, Math.min(1, i / 126), hand);
s.draw(11, 1, { x: 0, y: 0 }); document.body.dataset.ready = 1;
</script></html>"""


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as p:
        out = pathlib.Path(folder)
        subprocess.run([sys.executable, HERE.parent / "build.py", out], check=True)
        server = serve.Server(("127.0.0.1", 0), functools.partial(serve.Handler, directory=out))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = p.chromium.launch(channel="chrome")
        for lang, place in share.LANGUAGES.items():
            (out / "share.html").write_text(PAGE.replace("NAME", share.NAME).replace("ABOUT", share.about(out, place)))
            page = browser.new_page(viewport={"width": share.WIDTH, "height": share.HEIGHT})
            page.on("pageerror", lambda e: print("Error:", e))
            page.goto(f"http://127.0.0.1:{server.server_port}/share.html")
            page.wait_for_selector("body[data-ready]", state="attached", timeout=20000)
            file = HERE / share.picture(lang)
            page.screenshot(path=file, type="jpeg", quality=90)
            print(f"{file.name}: {file.stat().st_size // 1000} KB")
        browser.close()
        server.shutdown()
