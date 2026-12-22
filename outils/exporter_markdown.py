"""python outils/exporter_markdown.py  -> sources/contenu-fiches.md : tout le texte du site, à joindre à une conversation."""
import re, html
from lib import ROOT, charger
_, _, S, F = charger(); o = ['# Anatomie S3 — Tête et Cou : texte des %d fiches\n' % len(S)]
for n, t, r in S:
    b = F[str(n)][1]
    b = re.sub(r'<figure.*?<figcaption>(.*?)</figcaption></figure>', r'\n[Figure : \1]\n', b, flags=re.S)
    b = re.sub(r'<ul class="cl">(.*?)</ul>', lambda m: ' ; '.join(re.findall(r'<li[^>]*>(.*?)</li>', m.group(1), re.S)), b, flags=re.S)
    b = re.sub(r'<section class="sec oral">', '\n(COURS ORAL)', b); b = re.sub(r'<h3[^>]*>(.*?)</h3>', r'\n### \1\n', b, flags=re.S)
    b = re.sub(r'<div class="tip[^"]*">', '\n> ', b); b = re.sub(r'<li[^>]*>', '\n- ', b)
    b = re.sub(r'</t[dh]>\s*<t[dh][^>]*>', ' | ', b); b = re.sub(r'<tr[^>]*>', '\n- ', b); b = re.sub(r'</?b>', '**', b)
    b = re.sub(r'</(p|div|section|ul|span)>', '\n', b); b = html.unescape(re.sub(r'<[^>]+>', '', b)); b = b.replace('****', '')
    b = re.sub(r'[ \t]+', ' ', b); b = re.sub(r'\n\s*\n+', '\n\n', b)
    o.append('\n## %s. %s (%s)\n%s\n' % (n, t, r, b.strip()))
p = ROOT / 'sources' / 'contenu-fiches.md'; p.parent.mkdir(exist_ok=True); p.write_text('\n'.join(o), encoding='utf-8'); print(p, p.stat().st_size // 1024, 'Ko')
