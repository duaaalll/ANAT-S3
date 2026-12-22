# Transférer le site « Anatomie S3 » vers Gemini

## Option conseillée : Google Antigravity (sur ordinateur)
Il travaille dans un dossier de ton ordinateur, lance les scripts et peut publier sur GitHub.

1. Installe Antigravity, Git et Python. Connecte-toi à GitHub sur l'ordinateur.
2. Récupère le dépôt : `git clone https://github.com/duaaalll/ANAT-S3`
3. Copie dans ce dossier `ANAT-S3` **tout le contenu** de ce zip (accepte de remplacer les fichiers).
4. Ajoute tes PDF dans `sources/` : livres de Dr. Anca, Doc CM/TP, Mémento, Kamina.
5. Ouvre le dossier `ANAT-S3` dans Antigravity et choisis Gemini 4 Neon.
6. Premier message :

> Lis AGENTS.md. Lance `python outils/verifier.py`, puis résume-moi en 5 lignes comment tu vas travailler sur ce site. Ne modifie rien pour l'instant.

Ensuite, parle-lui normalement : « refais la fiche 9 sur le plan du TP », « voici le cours oral de jeudi, intègre-le ».

## Option sans installation : l'application Gemini
Elle peut lire le site, mais pas publier dessus. Joins `AGENTS.md` et `sources/contenu-fiches.md` à la conversation.

## Contenu du dossier
- `index.html`, `images/`, `models/`, `js/`, `qcm-test2.html` : le site complet
- `AGENTS.md`, `GEMINI.md` : les règles que Gemini doit suivre
- `outils/` : lire et modifier une fiche, vérifier, tester, publier, transcrire un cours, ajouter une page du Mémento
- `outils/modele3d/` : scripts du crâne 3D, pour référence (chemins à adapter)
- `sources/` : transcriptions des cours, texte du Doc CM/TP et des fiches, notes de comparaison (ne va pas sur GitHub)
