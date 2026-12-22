# Site « Anatomie S3 — Tête et Cou » : règles du projet

Site de révision d'un étudiant en médecine (MG2, Iași). Réponds **en français**, simplement et brièvement.
Site statique GitHub Pages : dépôt `duaaalll/ANAT-S3`, branche `main`. L'utilisateur autorise la publication après chaque modification terminée.

## Travailler sur le site
1. `index.html` contient tout : CSS, JS et données `const S=[[n,titre,rubrique],…],F={"n":[sous-titre,html]};const nav=…`. `const P` = menu des sujets pratiques.
2. **Ne jamais ouvrir ni réécrire `index.html` en entier** (1,6 Mo, lignes énormes). Écrire un petit script Python qui utilise `outils/lib.py` :
   ```python
   import sys; sys.path.insert(0, 'outils')
   from lib import *
   h, m, S, F = charger()
   print(F['12'][1])            # lire une fiche
   F['12'][1] = nouveau_html    # la modifier
   enregistrer(h, m, F)         # sauvegarde automatique dans sauvegardes/
   ```
3. `python outils/verifier.py` après chaque modification.
4. Regarder la fiche dans un navigateur (serveur : `python -m http.server 8765`, adresse `http://localhost:8765/#s12`) ; pour l'interface, lancer aussi `outils/tester_navigateur.py`.
5. `python outils/publier.py "Titre court de la version"` : met le titre dans le bandeau, vérifie, commit et push. **Jamais de `push --force`.**

## Sources
- Les noms à employer : « **Livre Dr. Anca** — *titre* » (ostéologie et arthrologie ; myologie ; nerfs crâniens ; artères), « **Doc CM/TP** » (jamais « Recueil »), « Cours oral Dr. Anca, [date] », « Mémento », « Kamina t. N ».
- **Le cours oral de la prof passe avant tout.** Ensuite, selon le sujet :
  - os (1-38) : livre d'ostéologie ; fiche 12 : plan du TP « Os temporal » ;
  - muscles (39-49, 136-140) : livre de myologie ;
  - artères (51-69) : livre des artères, comparé **seulement avec Kamina**, pas avec le Doc CM/TP ;
  - pharynx et larynx (96-106) : Doc CM/TP ; il n'a pas de chapitre larynx, donc Mémento et cours oral ;
  - le reste : Livre Dr. Anca s'il couvre le sujet, sinon Doc CM/TP, puis Mémento et Kamina.
- Chercher un sujet dans **tous** les chapitres du Doc CM/TP, pas seulement celui du même nom.
- **Ne rien inventer.** Source illisible ou audio incompris : le dire dans un encadré.
- Divergence ou coquille d'une source : jamais corrigée en silence, toujours un encadré `div.tip`.
- Notes de la camarade : créditer « notes de cours d'une étudiante », sans son nom.

## Format d'une fiche (dans cet ordre)
1. `cadre()` : ce que couvre le sujet. La fiche reste strictement dans son titre.
2. Billets d'oral 2024 (`div.tombe`) s'il y en a.
3. `essentiel()` : 4 ou 5 puces à réciter + chiffres clés.
4. `cours_oral()` : section rouge « Cours oral — [date] » ; divergences dans `encadre(t, oral=True)`.
5. `div.m3d` (modèle 3D) pour les os.
6. `section()` : un tableau par section, une idée par ligne, plan logique (faces, puis bords ; origine, trajet, rapports, branches).
7. `encadre()` : divergences, coquilles.
8. **`page_memento()` : la page entière du Mémento termine chaque sujet.**
9. `sources()` : obligatoire, avec les pages.

En réécrivant une fiche, reprendre avec `garder()` le cours oral, les billets, le modèle 3D et les figures.
Mots-clés en `<b>` : artères, veines, nerfs, faces, bords… sont colorés automatiquement par le JS.

## Ne pas toucher sans demande
- Les intitulés de `S` (liste officielle, coquilles comprises). On peut ajouter une fiche : l'ajouter dans `S`, `F` **et** `P`.
- `qcm-test2.html`, page indépendante.
- L'interface existante : touche F et bouton plein écran, bandeau masquable, mode sombre noir OLED, visionneuse, minuteur « ossification » de 20 min, temps passé par sujet, repères 3D.

## Confidentialité
`sources/` est ignoré par git : livres, transcriptions et notes ne vont **jamais** sur GitHub.

## Backup & transfert (prompt récapitulatif)
- Maintenir à jour le prompt récapitulatif du projet ([sources/prompt-nouveau-semestre.md](sources/prompt-nouveau-semestre.md)) à chaque nouvelle fonctionnalité, règle ou évolution importante, pour pouvoir recréer un site similaire ou basculer facilement vers un autre modèle ou agent.
