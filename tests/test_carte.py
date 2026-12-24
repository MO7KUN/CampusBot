import json
from collections import deque

with open("data/carte.json", encoding="utf-8") as f:
    carte = json.load(f)

noeuds = carte["noeuds"]
passages = carte["passages"]

assert len(noeuds) == 24, f"attendu 24 noeuds, trouve {len(noeuds)}"
assert len(passages) == 32, f"attendu 32 passages, trouve {len(passages)}"

ids = {n["id"] for n in noeuds}
for p in passages:
    assert p["de"] in ids and p["vers"] in ids, f"extremite inconnue: {p}"
    assert p["distance"] > 0, f"distance non positive: {p}"

adj = {i: [] for i in ids}
for p in passages:
    adj[p["de"]].append(p["vers"])
    adj[p["vers"]].append(p["de"])

relies = {n["id"] for n in noeuds if n.get("distance_source") != "none"}
depart = next(iter(relies))
vus = {depart}
q = deque([depart])
while q:
    u = q.popleft()
    for v in adj[u]:
        if v not in vus:
            vus.add(v)
            q.append(v)

assert relies <= vus, f"noeuds non atteints: {relies - vus}"
assert len(passages) > len(relies) - 1, "aucun cycle: pas de detour possible"

for p in passages:
    assert p.get("source") in ("routed", "estimated"), f"source manquante: {p}"

print(f"OK: {len(noeuds)} noeuds, {len(passages)} passages, "
      f"{len(relies)} relies, connexe, avec cycles")