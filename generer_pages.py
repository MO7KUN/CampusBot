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
    return [p["id"] for p in carte["passages"] if p.get("ouvert", True)]

def compute_variants():
    variantes = []
    fermables = passages_fermables(CARTE)

    for depart, besoin in itertools.product(DEPARTS, BESOINS):
        candidats = campusbot.candidats_pour(besoin)

        adj = campusbot.build_graph(CARTE)
        res = campusbot.dijkstra(adj, depart, candidats)
        variantes.append({
            "depart": depart, "besoin": besoin, "fermes": [],
            "candidats": candidats,
            "destination": res[0] if res else None,
            "etapes": res[1] if res else [],
            "distance": round(res[2], 3) if res else None,
        })

        for pid in fermables:
            adj = campusbot.build_graph(CARTE, passages_fermes=[pid])
            res = campusbot.dijkstra(adj, depart, candidats)
            variantes.append({
                "depart": depart, "besoin": besoin, "fermes": [pid],
                "candidats": candidats,
                "destination": res[0] if res else None,
                "etapes": res[1] if res else [],
                "distance": round(res[2], 3) if res else None,
            })
    return variantes

def write_index(variantes):
    html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "web" / "style.css").read_text(encoding="utf-8")
    js = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
    carte_json = json.dumps(CARTE, ensure_ascii=False)
    variants_json = json.dumps(variantes, ensure_ascii=False)

    html = html.replace(
        '<link rel="stylesheet" href="style.css">',
        f"<style>\n{css}\n</style>"
    )
    data_block = (
        "<script>\n"
        f"window.__CARTE__ = {carte_json};\n"
        f"window.__VARIANTS__ = {variants_json};\n"
        "</script>\n"
    )
    html = html.replace(
        '<script src="app.js"></script>',
        data_block + f"<script>\n{js}\n</script>"
    )
    (DOCS / "index.html").write_text(html, encoding="utf-8")

if __name__ == "__main__":
    variantes = compute_variants()
    write_index(variantes)
    print(f"docs/index.html ecrit : {len(variantes)} variantes (mode statique complet)")
