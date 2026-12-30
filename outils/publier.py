"""python outils/publier.py "Titre de la version"  -> titre dans le bandeau, vérification, commit et push sur main."""
import html, re, subprocess, sys
from datetime import datetime
from lib import PAGE, ROOT
def git(*a, **k): return subprocess.run(['git', *a], cwd=ROOT, text=True, capture_output=True, **k)
if len(sys.argv) != 2: raise SystemExit(__doc__)
titre = sys.argv[1]
if git('rev-parse', '--git-dir').returncode: raise SystemExit("Ce dossier n'est pas un dépôt git : voir LISEZMOI.md")
r = git('fetch', 'origin')
if r.returncode: raise SystemExit('Connexion à GitHub impossible :\n' + r.stderr)
if git('rev-list', '--count', 'HEAD..origin/main').stdout.strip() != '0':
    raise SystemExit('GitHub contient une version plus récente. Faire « git pull --rebase » puis recommencer. Ne jamais forcer.')
if subprocess.run([sys.executable, str(ROOT / 'outils' / 'verifier.py')]).returncode: raise SystemExit('Publication annulée.')
h = PAGE.read_text(encoding='utf-8')
now = datetime.now()
vid = now.strftime('%Y%m%d-%H%M%S')
v = '<span id="ver" data-v="%s">version du %s — %s</span>' % (vid, now.strftime('%d/%m %H:%M'), html.escape(titre))
h, n = re.subn(r'<span id="ver"[^>]*>.*?</span>', lambda _: v, h, count=1)
if n != 1: raise SystemExit('Emplacement de la version introuvable')
PAGE.write_text(h, encoding='utf-8', newline='\n')
(ROOT / 'version.json').write_text('{"v":"%s","t":%s}\n' % (vid, __import__('json').dumps(titre, ensure_ascii=False)), encoding='utf-8', newline='\n')
git('add', '-A')
if git('ls-files', 'sources').stdout.strip(): raise SystemExit('STOP : le dossier sources/ ne doit pas partir sur GitHub')
for a in (['commit', '-m', titre], ['push', 'origin', 'HEAD:main']):
    r = git(*a)
    if r.returncode: raise SystemExit(r.stdout + r.stderr)
print('En ligne :', git('log', '-1', '--format=%h %s').stdout.strip())
