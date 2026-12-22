"""python outils/ajouter_page_memento.py FICHE PAGE [PAGE...] --pdf chemin/du/memento.pdf
Ajoute la page entière du Mémento en fin de fiche (numéro imprimé ; page du PDF = numéro + 1). Demande : pip install pymupdf"""
import argparse
from lib import ROOT, charger, enregistrer, page_memento
a = argparse.ArgumentParser(); a.add_argument('fiche'); a.add_argument('pages', nargs='+', type=int); a.add_argument('--pdf')
a = a.parse_args(); h, m, S, F = charger(); s = F[a.fiche][1]; figs = ''
for p in a.pages:
    out = ROOT / 'images' / 'memento' / ('p%03d.jpg' % p)
    if not out.exists():
        if not a.pdf: raise SystemExit('Image %s absente : ajouter --pdf' % out.name)
        import fitz
        pg = fitz.open(a.pdf)[p]; z = 1300 / max(pg.rect.width, pg.rect.height)
        pg.get_pixmap(matrix=fitz.Matrix(z, z)).save(str(out), jpg_quality=80)
    if out.name not in s: figs += page_memento(p)
i = s.rfind('<p class="src">'); F[a.fiche][1] = s[:i] + figs + s[i:]; enregistrer(h, m, F); print('ok')
