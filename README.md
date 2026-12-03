# CampusBot

Prototype de navigation sémantique sur un campus fictif de 24 lieux et 32 passages.

## Installation et lancement

Python 3.10 ou supérieur est requis. Depuis le dossier extrait `CampusBot`, lancer :

```sh
python -m venv .venv
```

Activer l’environnement avec `.venv\Scripts\activate` sous Windows (Invite de commandes) ou `source .venv/bin/activate` sous macOS et Linux. Exécuter ensuite :

```sh
python -m pip install -r exigences.txt
python campusbot.py
```

Ouvrir http://127.0.0.1:8000 dans un navigateur. L’installation de RDFLib requiert un accès à un dépôt Python ou à des fichiers d’installation locaux. Après installation, le serveur et l’interface fonctionnent localement.

## Démonstration

| Demande et réglage | Résultat attendu |
|---|---|
| Laboratoire informatique avec imprimante | Laboratoire A à 27 m |
| Même demande, passage entre les carrefours fermé | Laboratoire A à 39 m via la bibliothèque |
| Même demande, imprimante retirée | Aucun lieu correspondant dans les données |
| Laboratoire informatique, réglages réinitialisés | Laboratoire B à 16 m parmi les deux candidats |
| Lieu équipé d’une imprimante | Laboratoire A à 27 m, avec l’imprimante recensée |
| Service de scolarité | Scolarité à 29 m |

Choisissez un départ et un besoin ou cliquez sur un lieu pour vous y rendre directement. Les boutons de catégorie filtrent les repères visibles. Glissez la carte pour la déplacer. Utilisez la molette ou les boutons + et − pour zoomer, puis la cible pour recentrer. **Suivre le trajet** anime le déplacement.

Les sept nouveaux scénarios couvrent les repas, la révision, les soins, le sport, les transports partagés, les conférences et le logement étudiant. Par exemple, partez de la bibliothèque pour prendre un repas puis partez de l’accueil avec la même demande. Le candidat accessible le plus proche peut changer selon le départ.

Les réglages sous **Conditions du campus** s’appliquent au calcul en cours. Pour retrouver le scénario initial, choisissez Accueil, sélectionnez Laboratoire avec imprimante et décochez les deux conditions.

## Fichiers et vérification

- `data/ontologie.ttl` définit les classes et propriétés OWL. `data/campus.ttl` contient les instances. Ces fichiers Turtle s’ouvrent dans Protégé.
- `data/carte.json` porte les coordonnées de dessin et les distances des passages bidirectionnels.
- `requetes/` contient onze requêtes SPARQL.
- `campusbot.py` charge le graphe RDF, exécute SPARQL puis applique Dijkstra. `web/` contient la carte 2D et le formulaire en HTML, CSS et JavaScript.
- `python -m unittest -v` exécute les tests fonctionnels.

L’API locale est accessible à `/api/itineraire`. Les paramètres sont `demande` (le nom d’une requête sans extension), `passage_ferme` et `imprimante_retiree` (0 ou 1), `depart` (identifiant de lieu, `Accueil` par défaut) et `destination` (lieu précis facultatif).

## Documents de soutenance

Les trois livrables sont la [présentation](docs/Presentation_CampusBot.pptx), le [rapport](docs/Rapport_CampusBot.pdf) et le [guide de contribution](docs/Guide_Equipe_CampusBot.pdf). La [répartition](docs/Repartition_CampusBot.md) précise les interventions.
