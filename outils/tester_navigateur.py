"""python outils/tester_navigateur.py  -> ouvre toutes les fiches (ordinateur, tablette, téléphone, clair et sombre).
Demande : pip install playwright && playwright install chromium"""
import functools, http.server, sys, threading
from playwright.sync_api import sync_playwright
from lib import ROOT
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(ROOT)))
threading.Thread(target=srv.serve_forever, daemon=True).start(); U = 'http://127.0.0.1:%d/' % srv.server_port; pb = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1400, 820, 390):
        for th in ('light', 'dark'):
            pg = b.new_page(viewport={'width': w, 'height': 850}); n = '%d %s' % (w, th)
            pg.on('pageerror', lambda e: pb.append(n + ' JS : ' + str(e)[:150]))
            pg.on('response', lambda r: pb.append(n + ' introuvable : ' + r.url) if r.status >= 400 and 'favicon.ico' not in r.url else None)
            pg.goto(U); pg.evaluate("t=>document.documentElement.dataset.theme=t", th)
            pg.evaluate("document.querySelectorAll('details.card').forEach(d=>d.open=true)"); pg.wait_for_timeout(1500)
            r = pg.evaluate("[document.documentElement.scrollWidth,document.documentElement.clientWidth,document.querySelectorAll('details.card').length]")
            if r[0] > r[1] + 2: pb.append(n + ' : la page déborde (%d > %d)' % (r[0], r[1]))
            print(n, ':', r[2], 'fiches'); pg.close()
    b.close()
print('\n'.join(dict.fromkeys(pb)) or 'OK, aucun problème'); sys.exit(bool(pb))
