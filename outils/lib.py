"""Lecture / écriture des fiches et briques HTML. Aucun chemin en dur : tout part de la racine du dépôt."""
import json, re, shutil, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "index.html"
PAT = r"const S=(\[.*?\]),F=(\{.*?\});const nav="

def charger():
    """-> (html complet, match, S = [[n, titre, rubrique]...], F = {"n": [sous-titre, html]})"""
    h = PAGE.read_text(encoding="utf-8")
    m = re.search(PAT, h, re.S)
    if not m: raise SystemExit("Données S/F introuvables dans index.html")
    return h, m, json.loads(m.group(1)), json.loads(m.group(2))

def enregistrer(h, m, F):
    """Réécrit seulement F. Fait d'abord une sauvegarde dans sauvegardes/."""
    d = ROOT / "sauvegardes"; d.mkdir(exist_ok=True)
    shutil.copy(PAGE, d / time.strftime("index-%Y%m%d-%H%M%S.html"))
    PAGE.write_text(h[:m.start(2)] + json.dumps(F, ensure_ascii=False) + h[m.end(2):], encoding="utf-8", newline="\n")

# ---------- briques d'une fiche ----------
def cadre(t):
    return ('<div style="border-left:3px solid var(--steel);padding:8px 0 8px 14px;margin:2px 0 20px;font-size:14px;line-height:1.55;color:var(--muted)">'
            '<span style="display:block;font-weight:700;color:var(--steel-dk);letter-spacing:.04em;text-transform:uppercase;font-size:11.5px;margin-bottom:3px">Cadre du sujet</span>' + t + '</div>')
def essentiel(puces, chiffres=()):
    c = ''.join('<span style="display:inline-block;border:1px solid var(--line);border-radius:2px;padding:3px 9px;margin:0 6px 6px 0;font-size:13px;color:var(--steel-dk);font-variant-numeric:tabular-nums">%s</span>' % x for x in chiffres)
    c = '<div style="margin-top:12px">' + c + '</div>' if c else ''
    return ('<section class="sec"><h3>L’essentiel — à réciter</h3><div style="background:var(--nav);padding:14px 16px;border-top:2px solid var(--steel)"><ul>'
            + ''.join('<li>%s</li>' % x for x in puces) + '</ul>' + c + '</div></section>')
def tableau(lignes):
    """lignes = [(étiquette, texte ou liste de puces), ...]"""
    o = '<table class="bt" style="width:100%;border-collapse:collapse;margin:4px 0 2px"><tbody>'
    for a, b in lignes:
        if isinstance(b, (list, tuple)): b = '<ul class="cl">' + ''.join('<li>%s</li>' % x for x in b) + '</ul>'
        o += ('<tr><td style="width:24%;min-width:96px;padding:7px 12px 7px 10px;border-bottom:1px solid var(--line);vertical-align:top;font-weight:700;font-size:14px">' + a +
              '</td><td style="padding:7px 0 7px 12px;border-bottom:1px solid var(--line);vertical-align:top;font-size:15px;line-height:1.5">' + b + '</td></tr>')
    return o + '</tbody></table>'
def section(titre, lignes, figures=''):
    return '<section class="sec"><h3>%s</h3><div>%s%s</div></section>' % (titre, tableau(lignes), figures)
def cours_oral(date, puces, suite=''):
    return '<section class="sec oral"><h3>Cours oral — %s</h3><div><ul>%s</ul>%s</div></section>' % (date, ''.join('<li>%s</li>' % x for x in puces), suite)
def encadre(t, oral=False):
    return '<div class="tip%s">%s</div>' % (' oral' if oral else '', t)
def figure(src, legende):
    return '<figure class="inl"><img loading="lazy" src="%s" alt="%s"><figcaption>%s</figcaption></figure>' % (src, legende, legende)
def page_memento(p):
    l = 'Mémento p. %d — page entière' % p
    return '<figure class="mpage"><img loading="lazy" src="images/memento/p%03d.jpg" alt="%s"><figcaption>%s</figcaption></figure>' % (p, l, l)
def sources(t): return '<p class="src">Source du texte : %s</p>' % t
def garder(html):
    """Morceaux à conserver quand on réécrit une fiche."""
    f = lambda p: re.findall(p, html, re.S)
    return dict(oral=''.join(f(r'<section class="sec oral">.*?</section>')), encadres_oraux=''.join(f(r'<div class="tip oral">.*?</div>')),
                billets=''.join(f(r'<div class="tombe">.*?</ul></div>')), modele3d=''.join(f(r'<div class="m3d".*?</div>')), figures=f(r'<figure.*?</figure>'))
