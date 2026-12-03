"""Sélection SPARQL, itinéraire et serveur local de CampusBot."""

import json
from heapq import heappop, heappush
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from rdflib import Graph, Namespace

DOSSIER = Path(__file__).resolve().parent
CAMPUS = Namespace("https://exemple.org/campus/")
CARTE = json.loads((DOSSIER / "data/carte.json").read_text(encoding="utf-8"))
NOMS = {lieu["id"]: lieu["nom"] for lieu in CARTE["lieux"]}
PASSAGE_DIRECT = {"CarrefourOuest", "CarrefourEst"}
EXPLICATIONS = {
    "repas": "propose un service pour prendre un repas",
    "revision": "propose un service pour réviser au calme",
    "soins": "propose un service pour consulter l’infirmerie",
    "sport": "propose un service pour faire du sport",
    "transport": "propose un service pour prendre un transport partagé",
    "conference": "propose un service pour assister à une conférence",
    "logement": "propose un service pour rejoindre un logement étudiant",
    "laboratoire": "appartient au département informatique",
    "laboratoire_imprimante": "appartient au département informatique et contient une imprimante recensée",
    "imprimante": "contient une imprimante recensée",
    "scolarite": "est déclaré comme service administratif de scolarité",
}


def itineraire(passages, depart, candidats):
    """Renvoie le chemin de coût minimal vers un candidat, ou None."""
    voisins = {lieu: [] for lieu in NOMS}
    for passage in passages:
        if passage["ouvert"]:
            debut, fin, poids = passage["de"], passage["vers"], passage["distance_m"]
            voisins[debut].append((fin, poids))
            voisins[fin].append((debut, poids))

    file = [(0, depart)]
    distances = {depart: 0}
    precedents = {}
    while file:
        distance, lieu = heappop(file)
        if distance != distances[lieu]:
            continue
        if lieu in candidats:
            chemin = [lieu]
            while chemin[-1] != depart:
                chemin.append(precedents[chemin[-1]])
            return chemin[::-1], distance
        for voisin, poids in voisins[lieu]:
            cout = distance + poids
            if cout < distances.get(voisin, float("inf")):
                distances[voisin] = cout
                precedents[voisin] = lieu
                heappush(file, (cout, voisin))
    return None


def naviguer(demande, passage_ferme=False, imprimante_retiree=False, depart="Accueil", destination=None):
    if depart not in NOMS or (destination is not None and destination not in NOMS) or (destination is None and demande not in EXPLICATIONS):
        raise ValueError("La demande ou le point de départ est inconnu.")
    passages = [
        {**p, "ouvert": not (passage_ferme and {p["de"], p["vers"]} == PASSAGE_DIRECT)}
        for p in CARTE["passages"]
    ]
    graphe = Graph()
    for nom in ("ontologie.ttl", "campus.ttl"):
        graphe.parse(DOSSIER / "data" / nom, format="turtle")
    graphe.set((CAMPUS.CampusBot, CAMPUS.positionActuelle, CAMPUS[depart]))
    if imprimante_retiree:
        graphe.remove((CAMPUS.LabA, CAMPUS.contient, CAMPUS.Imprimante1))
    for passage in passages:
        if passage["ouvert"]:
            debut, fin = CAMPUS[passage["de"]], CAMPUS[passage["vers"]]
            graphe.add((debut, CAMPUS.connecteA, fin))
            graphe.add((fin, CAMPUS.connecteA, debut))
    if destination is not None:
        candidats = [destination]
    else:
        requete = (DOSSIER / "requetes" / f"{demande}.rq").read_text(encoding="utf-8")
        ids = {CAMPUS[lieu]: lieu for lieu in NOMS}
        candidats = [ids[ligne[0]] for ligne in graphe.query(requete) if ligne[0] in ids]
    resultat = {"lieux": CARTE["lieux"], "passages": passages, "candidats": candidats,
                "depart": depart, "position": depart, "chemin": [], "distance_m": None}
    if not candidats:
        return {**resultat, "message": "Aucun lieu ne satisfait la demande selon les données disponibles."}
    trajet = itineraire(passages, depart, set(candidats))
    if trajet is None:
        return {**resultat, "message": "Les lieux correspondants sont inaccessibles par les passages ouverts."}
    chemin, distance = trajet
    selection_directe = destination is not None
    destination = chemin[-1]
    raison = (f"Trajet vers {NOMS[destination]}." if selection_directe
              else f"{NOMS[destination]} {EXPLICATIONS[demande]}.")
    if len(candidats) > 1:
        raison += " C’est le lieu correspondant accessible au moindre coût."
    return {**resultat, "destination": destination, "position": destination,
            "chemin": chemin, "distance_m": distance, "message": raison}


class ServeurCampus(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DOSSIER / "web"), **kwargs)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/api/itineraire":
            return super().do_GET()
        parametres = parse_qs(url.query)
        try:
            resultat = naviguer(
                parametres.get("demande", ["laboratoire_imprimante"])[0],
                parametres.get("passage_ferme", ["0"])[0] == "1",
                parametres.get("imprimante_retiree", ["0"])[0] == "1",
                parametres.get("depart", ["Accueil"])[0],
                parametres.get("destination", [None])[0],
            )
            statut = 200
        except ValueError as erreur:
            resultat, statut = {"message": str(erreur)}, 400
        contenu = json.dumps(resultat, ensure_ascii=False).encode("utf-8")
        self.send_response(statut)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(contenu)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(contenu)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8000), ServeurCampus) as serveur:
        print("CampusBot est disponible sur http://127.0.0.1:8000", flush=True)
        try:
            serveur.serve_forever()
        except KeyboardInterrupt:
            pass
