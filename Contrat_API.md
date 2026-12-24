# Contrat API — /api/itineraire

## Requête (POST JSON)
{
  "depart": "universite",
  "besoin": "laboratoire_avec_imprimante",
  "passages_fermes": ["r03"],
  "equipements_retires": ["imprimante_labA"]
}

## Réponse (200 JSON)
{
  "candidats": ["sciences", "chimie"],
  "destination": "sciences",
  "etapes": ["universite", "doctorat", "sciences"],
  "distance": 855.254,
  "justification": "Sciences est le laboratoire informatique avec imprimante le plus proche (855 m) sur les passages ouverts.",
  "passages_utilises": ["r01", "r02", "e02"]
}

## Cas d'erreur
- 400 : depart inconnu / besoin inconnu
- 200 avec candidats: [], destination: null → aucun lieu ne satisfait la requête