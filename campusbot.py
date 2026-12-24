from http.server import HTTPServer, SimpleHTTPRequestHandler
import json, pathlib

def load_carte():
    return json.loads(pathlib.Path("data/carte.json").read_text(encoding="utf-8"))

class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/api/itineraire":
            self.send_error(404); return
        n = int(self.headers.get("Content-Length", 0))
        req = json.loads(self.rfile.read(n) or b"{}")
        # TODO (Naita): selection SPARQL + Dijkstra
        resp = {"candidats": [], "destination": None, "etapes": [],
                "distance": None, "justification": "stub"}
        body = json.dumps(resp).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()