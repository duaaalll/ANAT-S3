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

## Préférences utilisateur & manière de travailler
- **Non-développeur (MG2 Iași) :** réponses courtes, claires, en français ; toujours proposer ou vérifier visuellement avant d'étendre un nouveau format à plusieurs fiches (POC d'abord).
- **Pas de mode lecture / plein écran automatique au scroll** (uniquement plein écran manuel `F` / `#fs` + astuce `#fstip` une seule fois).
- **Ostéologie (3D) :** os seuls colorés par zones + repères précis colorés par catégorie + tiroir `Liste des repères (N)` uniquement (pas de tubes 3D de vaisseaux/nerfs sur les os, pas de chrono/score Quiz). Toujours incrémenter le nom d'un `.glb` modifié (`_v2`, `_v3`…).
- **Artères (schémas SVG `.artbox`) :** code couleur anatomique strict (**artères** rouge/bordeaux, **veines** bleu, **nerfs/glomus** jaune, **muscles** vert, **gaine/repère** violet), orientations explicites (`DROITE`/`GAUCHE`, type de coupe), légende des couleurs en bas, mode Quiz intégré et boussole `.zmap` coordonnée.
- **Jamais de puces cerclées** `①②③`. Toujours vérifier avec `outils/verifier.py` + test navigateur (PC et mobile 390 px, mode clair + sombre OLED, 0 débordement, 0 chevauchement).

## État actuel & travail en Remote (Google Drive)
- **138 fiches** (fusions : voûte 16+17 → **16**, orbite 29+30+31 → **29**, fosses nasales 32+33 → **32**, fosse infratemporale 34+35 → **34** ; tous les autres numéros inchangés et redirections `#s17/#s30/#s31/#s33/#s35` actives).
- **Ostéologie (1–38) :** 100 % terminée et vérifiée (15 modèles 3D `.glb` + 237 repères vérifiés, synchro Texte ↔ 3D, Mémento).
- **Artères (51–69) :** texte aligné sur Livre Dr. Anca + Kamina (0 Doc CM/TP). POC `.artbox` validé et publié sur la **fiche 51** (prêt à décliner sur 52–69).
- **Google Drive privé (pour les sessions Remote sans PC) :**
  - Dossier `ANAT-S3` : `1qmGu3q9WD4r30v7RFu-L0OU9QoAFxub7`
  - Dossier `ANAT-S3/sources` (livres PDF, transcriptions, notes, prompt) : `1-3CnDmTE5wNYLGw9vrh4e1a7GS_6KWVb`
  - Copie Drive de `index.html` : `1CkBlAYT5IzLkSYg0EHa5gfwK50UWUvfT` (mettre à jour avec `gdrive mutate update` après les grosses modifs).
