"""Test de bout en bout : premier lancement, accueil, une série jouée, bouton Reprendre (tablette et téléphone)."""
import http.server, threading, functools, os, shutil
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
DOCS=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'docs')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8778),functools.partial(Q,directory=DOCS))
threading.Thread(target=srv.serve_forever,daemon=True).start()
U='http://127.0.0.1:8778/index.html'
with sync_playwright() as p:
  b=p.chromium.launch(**({'executable_path':shutil.which('google-chrome')} if shutil.which('google-chrome') else {}))
  for tag,vp in [('tab',{'width':1280,'height':800}),('tel',{'width':390,'height':844})]:
    c=b.new_context(viewport=vp,reduced_motion='reduce');pg=c.new_page(); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto(U);pg.wait_for_selector('#go');pg.click('#go');pg.wait_for_selector('#nmi')
    pg.fill('#nmi','Kamil');pg.click('.avs button >> nth=2');pg.click('#ok');pg.wait_for_selector('.tile2');pg.wait_for_timeout(600)
    pg.screenshot(path=f'/tmp/h-{tag}-1.png')
    assert not pg.query_selector('#resume')
    pg.click('.tile2[data-i="2"]');pg.wait_for_selector('.lvbtn');pg.click('.lvbtn[data-i="0"]');pg.wait_for_selector('.node');pg.click('.node[data-i="0"]',force=True)
    pg.wait_for_selector('.opt');pg.wait_for_timeout(500);pg.screenshot(path=f'/tmp/h-{tag}-2q.png')
    # répondre à toute la série
    for _ in range(40):
        if pg.query_selector('.endbtns, .end'): break
        opts=pg.query_selector_all('.opt:not([disabled])')
        if not opts: pg.wait_for_timeout(300); continue
        for o in opts:
            if pg.query_selector('.endbtns, .end'): break
            try: o.click(timeout=1500)
            except Exception: pass
            pg.wait_for_timeout(250)
            if pg.query_selector('.opt.good'): pg.wait_for_timeout(1600); break
    pg.wait_for_timeout(800); pg.screenshot(path=f'/tmp/h-{tag}-3fin.png')
    pg.goto(U);pg.wait_for_selector('#go');pg.click('#go');pg.wait_for_selector('.tile2');pg.wait_for_timeout(500)
    pg.screenshot(path=f'/tmp/h-{tag}-4accueil.png')
    r=pg.query_selector('#resume'); print(tag,'Reprendre:', r.inner_text().replace('\n',' | ') if r else None)
    over=pg.evaluate('document.documentElement.scrollWidth>innerWidth'); print(tag,'débordement',over,'erreurs',errs)
    if r: r.click(); pg.wait_for_selector('.opt'); print(tag,'reprise OK')
    c.close()
  b.close()
