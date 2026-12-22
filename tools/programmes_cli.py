"""Lire et modifier v1/programmes.json par petits morceaux, sans l'afficher en entier.

    python3 tools/programmes_cli.py anciens [n]
    python3 tools/programmes_cli.py voir <candidat> [theme]
    python3 tools/programmes_cli.py extraire <candidat> <theme> > case.json
    python3 tools/programmes_cli.py remplacer <candidat> <theme> case.json
    python3 tools/programmes_cli.py publier AAAA-MM-JJ
"""
import datetime as dt
import json
import os
import sys
from pathlib import Path

CHEMIN = Path(__file__).resolve().parent.parent / "v1" / "programmes.json"


def ecrire(d):
    tmp = CHEMIN.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    os.replace(tmp, CHEMIN)


def trouver(d, cid, tid):
    c = next((c for c in d["candidates"] if c["id"] == cid), None)
    if c is None:
        sys.exit("Candidat inconnu. Valeurs : " + ", ".join(c["id"] for c in d["candidates"]))
    if tid is not None and tid not in c["themes"]:
        sys.exit("Thème inconnu. Valeurs : " + ", ".join(c["themes"]))
    return c


def main(args):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    d = json.loads(CHEMIN.read_text(encoding="utf-8"))
    match args:
        case ["anciens", *reste] if len(reste) <= 1:
            n = int(reste[0]) if reste else 5
            dates = sorted((min(t.get("checkedAt") or "0000" for t in c["themes"].values()), c["id"]) for c in d["candidates"])
            for date, cid in dates[:n]:
                print("jamais" if date == "0000" else date, cid)
        case ["voir", cid, *reste] if len(reste) <= 1:
            c = trouver(d, cid, reste[0] if reste else None)
            for tid, t in c["themes"].items():
                if reste and tid != reste[0]:
                    continue
                print(f"## {tid} [{t['status']}, vérifié {t.get('checkedAt', 'jamais')}]")
                for m in t.get("measures", []):
                    print(f"- {m.get('id', '')} : {m.get('text', '')}")
        case ["extraire", cid, tid]:
            print(json.dumps(trouver(d, cid, tid)["themes"][tid], ensure_ascii=False, indent=2))
        case ["remplacer", cid, tid, fichier]:
            nouvelle = json.loads(Path(fichier).read_text(encoding="utf-8-sig"))
            if not isinstance(nouvelle, dict) or "status" not in nouvelle:
                sys.exit("Le fichier doit contenir une case complète, avec « status ».")
            trouver(d, cid, tid)["themes"][tid] = nouvelle
            ecrire(d)
            print(f"{cid}.{tid} remplacé. Lancer ensuite les validateurs.")
        case ["publier", date]:
            d["publishedAt"] = dt.date.fromisoformat(date).isoformat()
            ecrire(d)
            print("publishedAt =", d["publishedAt"])
        case _:
            sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
