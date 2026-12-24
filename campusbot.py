from http.server import HTTPServer, SimpleHTTPRequestHandler
import json, pathlib, os, heapq, sys
import rdflib

ROOT = pathlib.Path(__file__).parent
WEB = ROOT / "web"
sys.path.insert(0, str(ROOT / "data"))
from requetes import QUERIES  # noqa: E402

# ---------- Chargement de la carte et du graphe RDF ----------
def load_carte():
    return json.loads((ROOT / "data" / "carte.json").read_text(encoding="utf-8"))

RDF = rdflib.Graph()
RDF.parse(str(ROOT / "data" / "ontologie.ttl"), format="turtle")
RDF.parse(str(ROOT / "data" / "campus.ttl"), format="turtle")

def candidats_pour(besoin):
    """Retourne la liste triee des identifiants de lieux satisfaisant le besoin."""
    if besoin not in QUERIES:
        return []
    return sorted(str(r[0]).split("/")[-1] for r in RDF.query(QUERIES[besoin]))

def build_graph(carte, passages_fermes=None):
    """Retourne {node_id: [(voisin_id, distance), ...]} en ignorant les passages fermes."""
    fermes = set(passages_fermes or [])
    adj = {n["id"]: [] for n in carte["noeuds"]}
    for p in carte["passages"]:
        if p["id"] in fermes or not p.get("ouvert", True):
            continue
        a, b, d = p["de"], p["vers"], p["distance"]
        adj[a].append((b, d))
        adj[b].append((a, d))
    return adj

# ---------- Dijkstra ----------
def dijkstra(adj, depart, candidats):
    """
    Retourne (destination, etapes, distance) ou None si aucun candidat n'est atteignable.
    """
    candidats = set(candidats)
    if not candidats or depart not in adj:
        return None
    dist = {depart: 0.0}
    pred = {}
    pq = [(0.0, depart)]
    vus = set()

    while pq:
        d, u = heapq.heappop(pq)
        if u in vus:
            continue
        vus.add(u)
        if u in candidats:
            etapes = [u]
            while etapes[-1] != depart:
                etapes.append(pred[etapes[-1]])
            etapes.reverse()
            return u, etapes, d
        for v, w in adj.get(u, []):
            nd = d + w
            if nd < dist.get(v, float("inf")):
                dist[v] = nd
                pred[v] = u
                heapq.heappush(pq, (nd, v))
    return None

# ---------- Serveur HTTP ----------
class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB), **kwargs)

    def do_GET(self):
        if self.path == "/api/carte":
            data = (ROOT / "data" / "carte.json").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        super().do_GET()

    def do_POST(self):
        if self.path != "/api/itineraire":
            self.send_error(404)
            return
        n = int(self.headers.get("Content-Length", 0))
        req = json.loads(self.rfile.read(n) or b"{}")

        besoin = req.get("besoin")
        if besoin:
            candidats = candidats_pour(besoin)
        else:
            candidats = req.get("candidats", [])

        depart = req.get("depart", "universite")
        fermes = req.get("passages_fermes", [])
        carte = load_carte()
        adj = build_graph(carte, fermes)
        res = dijkstra(adj, depart, candidats)

        if res is None:
            resp = {
                "candidats": candidats,
                "destination": None,
                "etapes": [],
                "distance": None,
                "justification": "Aucun candidat atteignable depuis le depart.",
            }
        else:
            dest, etapes, d = res
            resp = {
                "candidats": candidats,
                "destination": dest,
                "etapes": etapes,
                "distance": round(d, 3),
                "justification": f"{dest} est le candidat le plus proche ({round(d, 1)} m).",
            }

        body = json.dumps(resp).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"CampusBot: http://127.0.0.1:{port}")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
