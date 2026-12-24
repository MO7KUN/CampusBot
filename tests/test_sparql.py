import pathlib
import rdflib
import sys

ROOT = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "data"))
from requetes import QUERIES  # noqa: E402

g = rdflib.Graph()
g.parse(str(ROOT / "data/ontologie.ttl"), format="turtle")
g.parse(str(ROOT / "data/campus.ttl"), format="turtle")

def ids(query, graph=g):
    return sorted(str(r[0]).split("/")[-1] for r in graph.query(query))

# --- Les 12 requetes doivent toutes renvoyer au moins un candidat ---
NEEDS = [
    "laboratoire", "laboratoire_equipe", "laboratoire_avec_imprimante",
    "imprimante", "revision", "conference", "repas", "soins", "sport",
    "transport", "logement", "scolarite",
]

print("=== Resultats des requetes ===")
for name in NEEDS:
    res = ids(QUERIES[name])
    print(f"{name:30s} -> {res}")
    assert len(res) > 0, f"La requete '{name}' ne renvoie aucun candidat"

# --- Verifications precises du scenario de demonstration ---
assert ids(QUERIES["laboratoire"]) == ["chimie", "sciences"]
assert ids(QUERIES["laboratoire_avec_imprimante"]) == ["sciences"]
assert ids(QUERIES["repas"]) == ["vie_etudiante"]
assert sorted(ids(QUERIES["sport"])) == ["complexe_sport", "metiers_sport", "terrains_sport"]

# --- Scenario "retrait de l'imprimante" : on retire le fait du graphe ---
g2 = rdflib.Graph()
g2.parse(str(ROOT / "data/ontologie.ttl"), format="turtle")
g2.parse(str(ROOT / "data/campus.ttl"), format="turtle")
IMPRIMANTE = rdflib.URIRef("https://exemple.org/campus/Imprimante")
# Retirer tous les triplets qui declarent un equipement de type Imprimante
for s, p, o in list(g2.triples((None, rdflib.RDF.type, IMPRIMANTE))):
    g2.remove((s, p, o))

assert ids(QUERIES["laboratoire_avec_imprimante"], graph=g2) == [], \
    "Sans imprimante, la requete doit renvoyer une liste vide"

print("\nOK: toutes les requetes SPARQL passent (y compris retrait imprimante).")
