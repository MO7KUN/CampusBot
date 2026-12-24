# CampusBot — Ibn Tofail University

Navigation sémantique sur le campus : RDF/SPARQL pour choisir un lieu, Dijkstra pour calculer le trajet.

## Structure

- data/carte.json — 24 lieux, 32 passages (19 reels + 13 estimes), poids en metres
- data/ontologie.ttl, data/campus.ttl — modele RDF (Achraf)
- campusbot.py — serveur local + /api/itineraire (Naita)
- generer_pages.py — generation GitHub Pages (Naita)
- web/ — interface (Hiba)
- docs/ — version hebergee generee

## Lancer en local

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r exigences.txt
    python campusbot.py

Ouvrir http://127.0.0.1:8000

## Tests

    python3 tests/test_carte.py
    python3 -m unittest -v

## Equipe

Mohamed Laaribi · Achraf Elmzougui · Hiba Sarhri · Naita Arrgaibi
