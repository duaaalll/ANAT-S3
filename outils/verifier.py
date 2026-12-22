"""python outils/verifier.py  -> à lancer après chaque modification. Code de sortie 1 si problème."""
import re, shutil, subprocess, sys, tempfile
from html.parser import HTMLParser
from pathlib import Path
from lib import ROOT, charger
VIDES = {'img','br','hr','input','meta','link','source','path','ellipse','rect','circle','line','polyline','polygon','stop'}
class Balises(HTMLParser):
    def __init__(s): super().__init__(); s.pile = []; s.err = []
    def handle_starttag(s, t, a):
        if t not in VIDES: s.pile.append(t)
    def handle_endtag(s, t):
        if t in VIDES: return
        if s.pile and s.pile[-1] == t: s.pile.pop()
        else: s.err.append(t)
h, m, S, F = charger(); pb = []
ids = {str(x[0]) for x in S}
if ids != set(F): pb.append('S et F ne correspondent pas : %s' % sorted(ids ^ set(F)))
for k, (_, b) in F.items():
    c = Balises(); c.feed(b)
    if c.err or c.pile: pb.append('fiche %s : balises mal fermées %s' % (k, (c.err + c.pile)[:4]))
    if '<p class="src">' not in b: pb.append('fiche %s : pas de ligne de sources' % k)
    if 'Cadre du sujet' not in b: pb.append('fiche %s : pas de cadre du sujet' % k)
    for x in re.findall(r'src="([^"]+)"', b):
        if not (ROOT / x).exists(): pb.append('fiche %s : fichier manquant %s' % (k, x))
    for x in re.findall(r'href="#s(\d+)"', b):
        if x not in ids: pb.append('fiche %s : lien cassé vers %s' % (k, x))
if shutil.which('node'):
    with tempfile.TemporaryDirectory() as d:
        for i, js in enumerate(re.findall(r'<script>(.*?)</script>', h, re.S)):
            f = Path(d) / ('s%d.js' % i); f.write_text(js, encoding='utf-8')
            r = subprocess.run(['node', '--check', str(f)], capture_output=True, text=True)
            if r.returncode: pb.append('JavaScript, script %d : %s' % (i, r.stderr[:300]))
else: print('(Node absent : JavaScript non vérifié)')
print('%d fiches vérifiées' % len(F)); print('\n'.join(pb) if pb else 'OK, aucun problème')
sys.exit(1 if pb else 0)
