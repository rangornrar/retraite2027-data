"""Valide v1/programmes.json (mesures par thème, hors retraite et impôts).

    python3 tools/valider_programmes.py v1/programmes.json v1/scenarios.json [v1/fiscalite.json]

Refuse : format inconnu, liste de thèmes différente de THEMES, candidats différents de ceux de
scenarios.json (et fiscalite.json s'il est donné), thème manquant ou en trop pour un candidat,
statut inconnu, mesures présentes alors que le statut ne le permet pas (ou absentes alors qu'il
l'exige), texte vide ou de plus de 200 caractères, source sans libellé, URL non https, date
illisible ou postérieure à publishedAt, identifiant de mesure en double.
Avertit (sans bloquer) : mot évaluatif dans un texte, vérification de plus de 10 jours,
cases encore « toCheck ».

Les thèmes Retraites et Impôts ne sont pas dans ce fichier : l'app les construit à partir de
scenarios.json et fiscalite.json, qui portent déjà les mesures sourcées.
"""
import datetime as dt
import json
import re
import sys

THEMES = [
    ("pouvoir-achat", "Pouvoir d'achat, salaires et emploi", "Salaires"),
    ("finances-publiques", "Finances publiques et dette", "Finances"),
    ("sante", "Santé", "Santé"),
    ("education", "Éducation et jeunesse", "Éducation"),
    ("logement", "Logement", "Logement"),
    ("securite-justice", "Sécurité et justice", "Sécurité"),
    ("immigration", "Immigration", "Immigration"),
    ("ecologie-energie", "Écologie et énergie", "Écologie"),
    ("agriculture", "Agriculture et ruralité", "Agriculture"),
    ("institutions", "Institutions et démocratie", "Institutions"),
    ("europe-defense", "Europe, international et défense", "Europe"),
    ("numerique-societe", "Numérique, culture et société", "Société"),
]
STATUTS = {"measures", "nothingPublished", "toCheck"}
STATUTS_PROGRAMME = {"published", "partial", "none"}
# Racines : « courage » attrape courageux, courageuse, courageusement.
MOTS_EVALUATIFS = ["dangereu", "irréalis", "irresponsab", "courage", "ambitieu", "démagog", "populis",
                   "absurd", "excellen", "scandal", "utopi", "généreu", "audacieu", "historique"]
TEXTE_MAX = 200
VERIFICATION_MAX_JOURS = 10

erreurs, avertissements = [], []


def date_ok(ou, valeur, limite):
    try:
        d = dt.date.fromisoformat(valeur)
    except (TypeError, ValueError):
        erreurs.append(f"{ou} : date illisible {valeur!r}")
        return None
    if limite and d > limite:
        erreurs.append(f"{ou} : date {valeur} postérieure à publishedAt")
    return d


def source_ok(ou, s, limite):
    if not isinstance(s, dict) or not s.get("label"):
        return erreurs.append(f"{ou} : source sans libellé")
    if not re.fullmatch(r"https://\S+", s.get("url", "")):
        erreurs.append(f"{ou} : URL absente ou non https")
    date_ok(ou, s.get("date"), limite)


def ids_candidats(chemin, cle, filtre=None):
    d = json.load(open(chemin, encoding="utf-8"))
    return {x["id"] for x in d[cle] if filtre is None or filtre(x)}


def main(chemin, chemin_scenarios, chemin_fiscalite=None):
    d = json.load(open(chemin, encoding="utf-8"))
    if d.get("formatVersion") != 1:
        erreurs.append("formatVersion doit valoir 1")
    publie = date_ok("publishedAt", d.get("publishedAt"), None)

    attendus = [{"id": i, "label": l, "shortLabel": c} for i, l, c in THEMES]
    if d.get("themes") != attendus:
        erreurs.append("la liste des thèmes doit être exactement THEMES (ids, libellés, ordre)")
    for t in attendus:
        if len(t["shortLabel"]) > 12:
            erreurs.append(f"{t['id']} : libellé court de plus de 12 caractères")

    candidats = d.get("candidates", [])
    ids = [c["id"] for c in candidats]
    if len(set(ids)) != len(ids):
        erreurs.append("candidats en double")
    scen = ids_candidats(chemin_scenarios, "scenarios", lambda s: s["type"] == "candidate")
    if set(ids) != scen:
        erreurs.append(f"candidats différents de scenarios.json : manquants {sorted(scen - set(ids))}, "
                       f"en trop {sorted(set(ids) - scen)}")
    if chemin_fiscalite:
        fisc = json.load(open(chemin_fiscalite, encoding="utf-8"))
        fids = {c["id"] for c in fisc.get("candidates", fisc.get("scenarios", [])) if c.get("type", "candidate") == "candidate"}
        if fids and not set(ids) <= fids | {"loi-actuelle"}:
            avertissements.append(f"candidats absents de fiscalite.json : {sorted(set(ids) - fids)}")

    vus, a_verifier = set(), 0
    for c in candidats:
        cid = c["id"]
        p = c.get("programme", {})
        if p.get("status") not in STATUTS_PROGRAMME:
            erreurs.append(f"{cid}.programme : statut inconnu {p.get('status')!r}")
        elif p["status"] != "none":
            source_ok(f"{cid}.programme", {"label": p.get("label"), "url": p.get("url"), "date": p.get("date")}, publie)
        themes = c.get("themes", {})
        if set(themes) != {t[0] for t in THEMES}:
            erreurs.append(f"{cid} : thèmes manquants ou en trop")
        for tid, t in themes.items():
            ou = f"{cid}.{tid}"
            st, mesures = t.get("status"), t.get("measures", [])
            if st not in STATUTS:
                erreurs.append(f"{ou} : statut inconnu {st!r}")
                continue
            if st == "toCheck":
                a_verifier += 1
                if mesures:
                    erreurs.append(f"{ou} : pas de mesure tant que la case est « toCheck »")
                continue
            verifie = date_ok(f"{ou}.checkedAt", t.get("checkedAt"), publie)
            if verifie and publie and (publie - verifie).days > VERIFICATION_MAX_JOURS:
                avertissements.append(f"{ou} : vérifié il y a plus de {VERIFICATION_MAX_JOURS} jours")
            if (st == "measures") != bool(mesures):
                erreurs.append(f"{ou} : des mesures si et seulement si le statut est « measures »")
            for m in mesures:
                mou = f"{ou}.{m.get('id')}"
                if m.get("id") in vus:
                    erreurs.append(f"{mou} : identifiant de mesure en double")
                vus.add(m.get("id"))
                texte = m.get("text", "")
                if not 1 <= len(texte) <= TEXTE_MAX:
                    erreurs.append(f"{mou} : texte vide ou de plus de {TEXTE_MAX} caractères")
                for mot in MOTS_EVALUATIFS:
                    if re.search(rf"\b{mot}", texte, re.IGNORECASE):
                        avertissements.append(f"{mou} : mot évaluatif « {mot} »")
                source_ok(mou, m.get("source"), publie)
                ajout = date_ok(f"{mou}.addedAt", m.get("addedAt"), publie)
                maj = date_ok(f"{mou}.updatedAt", m.get("updatedAt"), publie)
                if ajout and maj and maj < ajout:
                    erreurs.append(f"{mou} : updatedAt antérieur à addedAt")

    if a_verifier:
        avertissements.append(f"{a_verifier} cases encore à vérifier (toCheck)")
    for a in avertissements:
        print("avertissement :", a)
    for e in erreurs:
        print("ERREUR :", e)
    print(f"{len(candidats)} candidats, {len(THEMES)} thèmes, {len(vus)} mesures, "
          f"{len(erreurs)} erreur(s), {len(avertissements)} avertissement(s)")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
