"""
Resume Screening System - v1 (bibliotheque standard seulement)
Classe des CV anonymises par rapport a une offre d'emploi, explique chaque score.
Aucune donnee personnelle reelle : identifiants C001, C002... seulement.
"""
import csv, math, re, sys
from collections import Counter
from pathlib import Path

STOP = set("le la les de des du un une et en a au aux pour avec sur dans par plus tres tres bon bonne bonnes niveau experience experiences annees an ans poste travail equipe projets projet donnees analyse analyste".split())

def tokens(text):
    words = re.findall(r"[a-zàâäéèêëîïôöùûüç0-9+#.]+", text.lower())
    return [w.strip(".") for w in words if len(w) > 2 and w not in STOP]

def tfidf(docs):
    df = Counter()
    tfs = []
    for d in docs:
        c = Counter(d); tfs.append(c)
        for w in set(d): df[w] += 1
    n = len(docs)
    idf = {w: math.log((n + 1) / (v + 1)) + 1 for w, v in df.items()}
    vecs = [{w: (1 + math.log(c)) * idf[w] for w, c in tf.items()} for tf in tfs]
    return vecs

def cosine(a, b):
    common = set(a) & set(b)
    dot = sum(a[w] * b[w] for w in common)
    na = math.sqrt(sum(v * v for v in a.values())); nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0

def main(job_path, resumes_path, out_path):
    job = Path(job_path).read_text(encoding="utf-8")
    rows = list(csv.DictReader(open(resumes_path, encoding="utf-8")))
    docs = [tokens(job)] + [tokens(r["texte"]) for r in rows]
    vecs = tfidf(docs)
    job_vec, job_words = vecs[0], set(tokens(job))
    results = []
    for row, vec, doc in zip(rows, vecs[1:], docs[1:]):
        score = round(cosine(job_vec, vec) * 100, 1)
        matched = sorted(set(doc) & job_words, key=lambda w: -job_vec.get(w, 0))[:8]
        missing = sorted(job_words - set(doc), key=lambda w: -job_vec.get(w, 0))[:5]
        results.append({"candidat": row["id"], "score": score,
                        "mots_trouves": ", ".join(matched), "mots_manquants": ", ".join(missing)})
    results.sort(key=lambda r: -r["score"])
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["candidat", "score", "mots_trouves", "mots_manquants"]); w.writeheader(); w.writerows(results)
    for r in results: print(f"{r['candidat']}  {r['score']}/100  trouves: {r['mots_trouves']}")
    print(f"\nClassement ecrit dans {out_path}")

if __name__ == "__main__":
    base = Path(__file__).parent
    main(sys.argv[1] if len(sys.argv) > 1 else base / "data/offre.txt",
         sys.argv[2] if len(sys.argv) > 2 else base / "data/cv_exemples.csv",
         sys.argv[3] if len(sys.argv) > 3 else base / "output/classement.csv")
