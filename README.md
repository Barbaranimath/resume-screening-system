# Resume Screening System — classement de CV expliqué et auditable

**Problème.** Un recruteur reçoit des dizaines de CV pour une offre. Trier à la main est lent et inégal. Ce projet classe des CV **anonymisés** par rapport au texte d'une offre, **explique chaque score** (mots trouvés / mots manquants) et garde l'humain décisionnaire.

## App en ligne
▶ **[Essayer l'app en direct](https://barbaranimath.github.io/resume-screening-system/)** — site web complet : colle une offre, dépose des CV, obtiens le classement expliqué. Tout se calcule dans le navigateur, aucune donnée n'est conservée. (Version Streamlit d'origine : https://bldn3asc3rcrhfzlqbwjnt.streamlit.app/)

## Démo vidéo (1 min 12)
▶ **[Regarder la démo](demo-video.mp4)** — l'interface marine et or, le classement expliqué et l'audit d'équité, avec narration en français. Le fichier `demo-video.mp4` à la racine de ce dépôt se lit directement dans GitHub en cliquant dessus.

## Ce que fait la v1 (testée le 29 décembre 2026)
- Lit une offre (`data/offre.txt`) et des CV synthétiques anonymisés (`data/cv_exemples.csv`, identifiants C001 à C005 seulement — aucune donnée personnelle réelle)
- Nettoyage du texte, TF-IDF et similarité cosinus, en Python avec la bibliothèque standard seulement
- Produit `output/classement.csv` : score /100, mots-clés trouvés, mots-clés manquants
- Résultat du test : C001 (profil data/BI complet) 67,3 — C005 (BI/ETL) 44,3 — C003 (ML) 18,1 — C004 (comptabilité) 3,7 — C002 (web) 0,0

## Gouvernance — la signature du projet
- CV anonymisés avant classement : aucun nom, courriel ou trait protégé n'entre dans le score
- Score = aide au tri, jamais une décision automatique d'embauche ou de rejet
- Chaque score est explicable : les mots qui l'ont produit sont affichés
- Note d'audit d'équité prévue en v2 : comparer les scores entre groupes synthétiques et signaler tout écart

## v2 — compétences + audit d'équité (testée le 29 décembre 2026)
- Taxonomie de 14 compétences extraites de l'offre ; score par compétences trouvées/manquantes (`output/competences.csv`) : C001 85,7/100 (12 compétences), C005 50,0, C003 21,4, C004 7,1, C002 0,0
- Audit d'équité sur 4 paires de CV synthétiques équivalents (groupes A/B, attribut jamais donné au scoreur) : scores moyens 25,1 contre 24,5, **écart de 0,6 point**, taux de sélection au seuil 40 identique (25 % / 25 %). Échantillon minuscule : ça démontre la méthode, pas l'équité d'un système réel.

## v3 — interface Streamlit (testée le 29 décembre 2026)
`app.py` : colle une offre, dépose des CV (.txt ou .csv `id,texte`) ou utilise les exemples, clique « Classer » → tableau avec score global, score compétences, compétences trouvées et manquantes, plus un bouton pour télécharger le classement. Test automatisé (Streamlit AppTest) : aucune erreur, classement affiché, C001 en tête. Rien n'est conservé : traitement en mémoire, en local.
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

## Étapes suivantes
1. v1 — moteur TF-IDF + classement expliqué ✅
2. v2 — extraction de compétences structurée + audit d'équité ✅
3. v3 — interface Streamlit ✅
4. v4 — dépôt GitHub public + étude de cas portfolio + script de démo de 2 minutes

## Lancer
```bash
python3 screening.py
```
