from http.server import HTTPServer, SimpleHTTPRequestHandler
import json, pathlib, os

ROOT = pathlib.Path(__file__).parent
WEB = ROOT / "web"

def load_carte():
    return json.loads((ROOT / "data" / "carte.json").read_text(encoding="utf-8"))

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
        # TODO (Naita): selection SPARQL + Dijkstra
        resp = {
            "candidats": [],
            "destination": None,
            "etapes": [],
            "distance": None,
            "justification": "stub - moteur non encore branche",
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
