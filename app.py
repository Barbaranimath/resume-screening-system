"""
Resume Screening System - interface Streamlit (design marine et or, assorti au portfolio)
Lancer : streamlit run app.py
Colle une offre, depose des CV (.txt ou .csv), obtiens un classement explique.
Aucune donnee n'est conservee : tout est traite en memoire, en local.
"""
import csv, io, pathlib
import streamlit as st
from screening import tokens, tfidf, cosine
from skills_audit import score_skills

st.set_page_config(page_title="Resume Screening System", page_icon="🎯", layout="wide")

st.markdown("""
<style>
  .stApp { background: #0d1b2a; }
  header[data-testid="stHeader"] { background: transparent; }
  .hero { background: linear-gradient(120deg, #10273d 0%, #0d1b2a 60%); border: 1px solid #c9a227;
          border-radius: 18px; padding: 28px 34px; margin-bottom: 8px; }
  .hero h1 { color: #f0f0eb; font-size: 2.3rem; margin: 0; letter-spacing: .5px; }
  .hero h1 span { color: #c9a227; }
  .hero p { color: #aab2bc; font-size: 1.02rem; margin: 8px 0 0 0; }
  .card { background: #12283f; border: 1px solid #24405e; border-radius: 14px; padding: 18px 20px; }
  .rank { background: #12283f; border: 1px solid #24405e; border-left: 6px solid #c9a227;
          border-radius: 12px; padding: 14px 18px; margin-bottom: 10px; }
  .rank.first { border-left-color: #ffd94d; background: #16293f; }
  .chip { display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: .8rem; margin: 2px 3px 2px 0; }
  .ok { background: #173d2a; color: #7ee2a8; border: 1px solid #2c6e4c; }
  .miss { background: #3d2424; color: #f0a3a3; border: 1px solid #6e2c2c; }
  .big { font-size: 1.5rem; font-weight: 700; color: #f0f0eb; }
  .lbl { color: #aab2bc; font-size: .85rem; text-transform: uppercase; letter-spacing: 1px; }
  div.stButton > button { background: #c9a227; color: #0d1b2a; font-weight: 700; border: none;
                         border-radius: 10px; padding: .6rem 2rem; }
  div.stButton > button:hover { background: #ffd94d; color: #0d1b2a; }
  section[data-testid="stSidebar"] { background: #0a1622; }
</style>
<div class="hero">
  <h1>🎯 Resume <span>Screening</span> System</h1>
  <p>Classement de CV anonymisés, expliqué compétence par compétence.<br>
  Le score aide au tri — <b>la décision reste humaine</b>. Aucune donnée conservée.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### À propos")
    st.write("Outil NLP (TF-IDF) de **Nimath Barbara Saroukou** — analyste de données & gouvernance.")
    st.markdown("### Gouvernance")
    st.write("- CV **anonymisés** seulement (C001, C002…)\n"
             "- Score **explicable** : compétences trouvées et manquantes\n"
             "- **Audit d'équité** intégré : écart de 0,6 point entre groupes sur les paires synthétiques\n"
             "- Traitement en mémoire, **rien n'est conservé**")
    st.markdown("### Liens")
    st.write("[GitHub](https://github.com/Barbaranimath/resume-screening-system) · "
             "[Portfolio](https://portfolio-ashy-nine-41.vercel.app/projects/resume-screening-system)")

default_job = ("Analyste de donnees et intelligence d'affaires. Python SQL Power BI. "
               "Nettoyage et validation de la qualite des donnees, modelisation, tableaux de bord DAX, "
               "gouvernance des donnees, documentation, Loi 25. Excel Power Query, pipelines ETL.")

job = st.text_area("📋 1 · Colle le texte de l'offre d'emploi", value=default_job, height=130)

st.markdown("#### 📂 2 · Dépose les CV")
st.caption("Fichiers .txt (un CV par fichier) ou un .csv avec les colonnes `id` et `texte`. Identifiants anonymisés seulement.")
files = st.file_uploader("CV à classer", type=["txt", "csv"], accept_multiple_files=True, label_visibility="collapsed")
use_examples = st.checkbox("Utiliser les 5 CV synthétiques d'exemple", value=not files)

resumes = []
if files:
    for f in files:
        raw = f.read().decode("utf-8", errors="ignore")
        if f.name.lower().endswith(".csv"):
            for row in csv.DictReader(io.StringIO(raw)):
                resumes.append((row.get("id", "CV"), row.get("texte", "")))
        else:
            resumes.append((f.name.rsplit(".", 1)[0], raw))
elif use_examples:
    path = pathlib.Path(__file__).parent / "data" / "cv_exemples.csv"
    for row in csv.DictReader(open(path, encoding="utf-8")):
        resumes.append((row["id"], row["texte"]))

if st.button("🚀 Classer les CV") and job.strip() and resumes:
    docs = [tokens(job)] + [tokens(t) for _, t in resumes]
    vecs = tfidf(docs)
    rows = []
    for (cid, text), vec in zip(resumes, vecs[1:]):
        s_global = round(cosine(vecs[0], vec) * 100, 1)
        s_skills, found, missing = score_skills(job, text)
        rows.append((cid, s_global, s_skills, found, missing))
    rows.sort(key=lambda r: -r[1])

    st.markdown("### 🏆 3 · Classement expliqué")
    c1, c2, c3 = st.columns(3)
    c1.metric("CV classés", len(rows))
    c2.metric("Meilleur score", f"{rows[0][1]} / 100", rows[0][0])
    c3.metric("Score moyen", f"{round(sum(r[1] for r in rows) / len(rows), 1)} / 100")

    medals = ["🥇", "🥈", "🥉"]
    for i, (cid, s_global, s_skills, found, missing) in enumerate(rows):
        medal = medals[i] if i < 3 else "▸"
        css = "rank first" if i == 0 else "rank"
        chips_ok = "".join(f'<span class="chip ok">{s}</span>' for s in found) or '<span class="chip miss">aucune</span>'
        chips_miss = "".join(f'<span class="chip miss">{s}</span>' for s in missing)
        st.markdown(f"""<div class="{css}">
          <span class="big">{medal} {cid}</span>
          &nbsp;&nbsp;<span class="lbl">Score global</span> <b>{s_global} / 100</b>
          &nbsp;·&nbsp;<span class="lbl">Compétences</span> <b>{s_skills} / 100</b><br>
          <span class="lbl">Trouvées</span> {chips_ok}<br>
          <span class="lbl">Manquantes</span> {chips_miss}</div>""", unsafe_allow_html=True)
        st.progress(int(s_global))

    csv_out = "candidat,score_global,score_competences,trouvees,manquantes\n" + "\n".join(
        f'{cid},{g},{s},"{", ".join(f)}","{", ".join(m)}"' for cid, g, s, f, m in rows)
    st.download_button("⬇ Télécharger le classement (CSV)", data=csv_out,
                       file_name="classement.csv", mime="text/csv")
    st.info("Audit d'équité (v2, paires synthétiques équivalentes) : écart moyen de **0,6 point** entre groupes, "
            "sélection 25 % / 25 %. Échantillon de démonstration seulement.")
elif not resumes:
    st.warning("Dépose au moins un CV, ou coche les exemples.")
