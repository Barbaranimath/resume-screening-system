"""
v2 - Extraction de competences structuree + audit d'equite.
Le score n'utilise QUE le texte du CV anonymise.
L'attribut de groupe (fichier d'audit separe) n'est JAMAIS donne au scoreur :
il sert uniquement, apres coup, a verifier qu'il n'y a pas d'ecart systematique.
"""
import csv, re
from pathlib import Path
from screening import tokens, tfidf, cosine

# Taxonomie : competence -> variantes acceptees (francais / anglais)
SKILLS = {
    "Python": ["python"], "SQL": ["sql"], "Power BI": ["power bi"],
    "DAX": ["dax"], "Power Query": ["power query"], "Excel": ["excel"],
    "ETL": ["etl", "pipeline", "pipelines"], "Gouvernance": ["gouvernance"],
    "Loi 25": ["loi 25"], "Qualite des donnees": ["qualite"],
    "Modelisation": ["modelisation", "modeles"], "Machine Learning": ["machine learning", "xgboost", "modelisation predictive"],
    "Tableaux de bord": ["tableaux de bord", "dashboard", "dashboards"],
    "Documentation": ["documentation"], "Parties prenantes": ["parties prenantes"],
}

def extract(text):
    low = " " + re.sub(r"\s+", " ", text.lower()) + " "
    return {s for s, variants in SKILLS.items() if any(v in low for v in variants)}

def score_skills(job_text, resume_text):
    required = extract(job_text)
    found = extract(resume_text) & required
    return round(100 * len(found) / len(required), 1) if required else 0.0, sorted(found), sorted(required - found)

def main():
    base = Path(__file__).parent
    job = (base / "data/offre.txt").read_text(encoding="utf-8")
    rows = list(csv.DictReader(open(base / "data/cv_exemples.csv", encoding="utf-8")))
    out = []
    for r in rows:
        s, found, missing = score_skills(job, r["texte"])
        out.append({"candidat": r["id"], "score_competences": s, "trouvees": "; ".join(found), "manquantes": "; ".join(missing)})
        print(f"{r['id']}  competences {s}/100  trouvees: {', '.join(found)}")
    with open(base / "output/competences.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=out[0].keys()); w.writeheader(); w.writerows(out)

    # --- Audit d'equite sur paires synthetiques equivalentes ---
    audit = list(csv.DictReader(open(base / "data/cv_audit.csv", encoding="utf-8")))
    docs = [tokens(job)] + [tokens(r["texte"]) for r in audit]
    vecs = tfidf(docs)
    scores = {}
    for r, v in zip(audit, vecs[1:]):
        scores[r["id"]] = round(cosine(vecs[0], v) * 100, 1)
    groups = {}
    for r in audit: groups.setdefault(r["groupe_audit"], []).append(scores[r["id"]])
    means = {g: round(sum(v) / len(v), 1) for g, v in groups.items()}
    gap = round(abs(means["A"] - means["B"]), 1) if len(means) == 2 else None
    seuil = 40
    taux = {g: round(100 * sum(1 for s in v if s >= seuil) / len(v), 1) for g, v in groups.items()}
    print("\n--- Audit d'equite (groupes synthetiques, attribut jamais donne au scoreur) ---")
    for r in audit: print(f"{r['id']}  groupe {r['groupe_audit']}  paire {r['paire']}  score {scores[r['id']]}")
    print(f"Moyenne groupe A : {means.get('A')} | groupe B : {means.get('B')} | ecart : {gap} points")
    print(f"Taux >= {seuil} : A {taux.get('A')}% | B {taux.get('B')}%")
    with open(base / "output/audit_equite.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["groupe", "score_moyen", "taux_selection_40"])
        for g in sorted(groups): w.writerow([g, means[g], taux[g]])
        w.writerow(["ecart_moyen_AB", gap, ""])

if __name__ == "__main__":
    main()
