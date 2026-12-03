"""Générer la carte autonome pour GitHub Pages avec le moteur de CampusBot."""
import json
from pathlib import Path

from campusbot import CARTE, EXPLICATIONS, NOMS, itineraire, naviguer

racine = Path(__file__).resolve().parent
web = racine / "web"
scenarios = {}
for demande in EXPLICATIONS:
    for retiree in (0, 1):
        resultat = naviguer(demande, imprimante_retiree=bool(retiree))
        scenarios[f"{demande}/{retiree}"] = resultat["candidats"]

variantes = []
for ferme in (False, True):
    passages = naviguer("repas", passage_ferme=ferme)["passages"]
    trajets = {
        depart: {
            cible: itineraire(passages, depart, {cible})
            for cible in NOMS
        } for depart in NOMS
    }
    variantes.append({"passages": passages, "trajets": trajets})

donnees = dict(lieux=CARTE["lieux"], noms=NOMS, scenarios=scenarios,
               raisons=EXPLICATIONS, variantes=variantes)
js = "const campus = " + json.dumps(donnees, ensure_ascii=False, separators=(",", ":")) + ";\n"
js += (web / "pages.js").read_text()
html = (web / "index.html").read_text().replace(
    '<link rel="stylesheet" href="style.css">',
    "<style>" + (web / "style.css").read_text() + "</style>"
).replace('<script defer src="app.js"></script>', '')
html = html.replace("</body>", "<script>" + js + "\n" + (web / "app.js").read_text() + "</script></body>")
(racine / "docs/index.html").write_text(html, encoding="utf-8")
