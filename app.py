"""
Resume Screening System - v3 interface Streamlit
Lancer : streamlit run app.py
Colle une offre, depose des CV (.txt ou .csv), obtiens un classement explique.
Aucune donnee n'est conservee : tout est traite en memoire, en local.
"""
import csv, io
import streamlit as st
from screening import tokens, tfidf, cosine
from skills_audit import score_skills

st.set_page_config(page_title="Resume Screening System", layout="wide")
st.title("Resume Screening System")
st.caption("Classement de CV anonymisés, expliqué compétence par compétence. "
           "Le score aide au tri — la décision reste humaine. Aucune donnée conservée.")

default_job = ("Analyste de donnees et intelligence d'affaires. Python SQL Power BI. "
               "Nettoyage et validation de la qualite des donnees, modelisation, tableaux de bord DAX, "
               "gouvernance des donnees, documentation, Loi 25. Excel Power Query, pipelines ETL.")

job = st.text_area("1. Colle le texte de l'offre d'emploi", value=default_job, height=140)

st.subheader("2. Dépose les CV")
st.write("Fichiers .txt (un CV par fichier) ou un .csv avec les colonnes `id` et `texte`. "
         "Utilise des identifiants anonymisés (C001, C002…) — pas de noms ni de courriels.")
files = st.file_uploader("CV à classer", type=["txt", "csv"], accept_multiple_files=True)

use_examples = st.checkbox("Ou utiliser les 5 CV synthétiques d'exemple", value=not files)

resumes = []  # (id, texte)
if files:
    for f in files:
        raw = f.read().decode("utf-8", errors="ignore")
        if f.name.lower().endswith(".csv"):
            for row in csv.DictReader(io.StringIO(raw)):
                resumes.append((row.get("id", "CV"), row.get("texte", "")))
        else:
            resumes.append((f.name.rsplit(".", 1)[0], raw))
elif use_examples:
    import pathlib
    path = pathlib.Path(__file__).parent / "data" / "cv_exemples.csv"
    for row in csv.DictReader(open(path, encoding="utf-8")):
        resumes.append((row["id"], row["texte"]))

if st.button("Classer les CV", type="primary") and job.strip() and resumes:
    docs = [tokens(job)] + [tokens(t) for _, t in resumes]
    vecs = tfidf(docs)
    rows = []
    for (cid, text), vec in zip(resumes, vecs[1:]):
        tfidf_score = round(cosine(vecs[0], vec) * 100, 1)
        skill_score, found, missing = score_skills(job, text)
        rows.append({"Candidat": cid, "Score global": tfidf_score,
                     "Score compétences": skill_score,
                     "Compétences trouvées": ", ".join(found),
                     "Compétences manquantes": ", ".join(missing)})
    rows.sort(key=lambda r: -r["Score global"])
    st.subheader("3. Classement expliqué")
    st.dataframe(rows, use_container_width=True)
    st.download_button("Télécharger le classement (CSV)",
                       data="\n".join([",".join(rows[0].keys())] +
                                      [",".join(f'"{v}"' for v in r.values()) for r in rows]),
                       file_name="classement.csv", mime="text/csv")
    st.info("Audit d'équité : sur les paires synthétiques équivalentes de la v2, "
            "l'écart moyen entre groupes était de 0,6 point (voir README). "
            "Échantillon de démonstration seulement.")
elif not resumes:
    st.warning("Dépose au moins un CV, ou coche les exemples.")
