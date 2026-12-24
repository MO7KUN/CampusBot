import json, pathlib, itertools
import campusbot

ROOT = pathlib.Path(__file__).parent
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

CARTE = campusbot.load_carte()
DEPARTS = ["universite", "bibliotheque", "vie_etudiante", "sciences"]
BESOINS = [
    "laboratoire", "laboratoire_equipe", "laboratoire_avec_imprimante",
    "imprimante", "revision", "conference", "repas", "soins", "sport",
    "transport", "logement", "scolarite",
]

def passages_fermables(carte):
    """Tous les passages ouverts, pour generer les variantes 'fermer X'."""
    return [p["id"] for p in carte["passages"] if p.get("ouvert", True)]

def compute_variants():
    variantes = []
    fermables = passages_fermables(CARTE)

    for depart, besoin in itertools.product(DEPARTS, BESOINS):
        candidats = campusbot.candidats_pour(besoin)

        # variante de base (aucun passage ferme)
        adj = campusbot.build_graph(CARTE)
        res = campusbot.dijkstra(adj, depart, candidats)
        variantes.append({
            "depart": depart,
            "besoin": besoin,
            "fermes": [],
            "candidats": candidats,
            "destination": res[0] if res else None,
            "etapes": res[1] if res else [],
            "distance": round(res[2], 3) if res else None,
        })

        # variante pour chaque passage ferme (uniquement les fermables)
        for pid in fermables:
            adj = campusbot.build_graph(CARTE, passages_fermes=[pid])
            res = campusbot.dijkstra(adj, depart, candidats)
            variantes.append({
                "depart": depart,
                "besoin": besoin,
                "fermes": [pid],
                "candidats": candidats,
                "destination": res[0] if res else None,
                "etapes": res[1] if res else [],
                "distance": round(res[2], 3) if res else None,
            })
    return variantes

def write_index(variantes):
    html = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>CampusBot — GitHub Pages</title>
<style>
  body { font-family: system-ui, sans-serif; margin: 2rem; }
  code { background: #f4f4f4; padding: .1rem .3rem; border-radius: 4px; }
</style>
</head>
<body>
<h1>CampusBot — version hébergée</h1>
<p>Variantes précalculées : <span id="count"></span></p>
<script>
window.__VARIANTS__ = __VARIANTS_JSON__;
document.getElementById('count').textContent = window.__VARIANTS__.length;
</script>
</body>
</html>
"""
    html = html.replace("__VARIANTS_JSON__", json.dumps(variantes, ensure_ascii=False))
    (DOCS / "index.html").write_text(html, encoding="utf-8")

if __name__ == "__main__":
    variantes = compute_variants()
    write_index(variantes)
    print(f"docs/index.html ecrit : {len(variantes)} variantes")
