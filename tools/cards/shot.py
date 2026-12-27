import sys
from playwright.sync_api import sync_playwright
def shoot(svgs, out, cols, w):
    h = round(w * 1.5); html = "<body style='margin:0;background:#d9d6cf;display:grid;gap:14px;padding:14px;grid-template-columns:repeat(%d,%dpx)'>" % (cols, w) + "".join(f"<img src='{s}' style='width:{w}px;height:{h}px'>" for s in svgs)
    import tempfile, os, pathlib
    f = pathlib.Path(tempfile.gettempdir(), "mafia_cards.html"); f.write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True); pg = b.new_page(viewport={"width": cols * (w + 14) + 14, "height": 400}); pg.goto(f.as_uri()); pg.wait_for_timeout(300)
        bad = pg.evaluate("[...document.images].filter(i=>!i.naturalWidth).length"); pg.screenshot(path=out, full_page=True); b.close(); print("not rendered:", bad)
