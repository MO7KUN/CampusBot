# Répartition proposée pour CampusBot

Ce plan attribue à chaque membre une partie du projet, du rapport et de la soutenance. L’équipe peut ajuster les responsabilités selon les contributions effectives.

| Membre | Partie du projet | Partie du rapport | Diapositives |
|---|---|---|---|
| Mohamed Laaribi | Cadrage, plan de l’étage et cohérence des identifiants | Besoin, périmètre et carte | 1 à 3 |
| Achraf Elmzougui | Ontologie OWL, données Turtle et requêtes SPARQL | Modèle de connaissances et sélection | 4 à 5 |
| Naita Arrguibi | Calcul des trajets et intégration de l’API Python | Algorithme et intégration | 6 à 7 |
| Hiba Sarhri | Interface 2D, préparation des scénarios et validation | Résultats, limites et conclusion | 8 à 10 |

## Mohamed Laaribi

- Présenter l’équipe et le besoin du visiteur.
- Expliquer le plan fictif de neuf lieux et les passages bidirectionnels.
- Vérifier les identifiants de `data/carte.json` avec Achraf.

## Achraf Elmzougui

- Expliquer les classes `Laboratoire` et `Imprimante`, puis montrer les faits de `LabA` et `LabB`.
- Ouvrir `data/ontologie.ttl`, `data/campus.ttl` et `requetes/laboratoire_imprimante.rq`.
- Montrer pourquoi la requête avec imprimante retourne seulement `LabA`.

## Naita Arrguibi

- Expliquer le filtrage des passages fermés et le rôle de Dijkstra dans `campusbot.py`.
- Montrer les calculs de 27 m et 39 m. Expliquer comment l’API transmet le chemin et sa justification à l’interface.
- Vérifier avec Hiba que les deux itinéraires s’affichent correctement.

## Hiba Sarhri

- Lancer la démo depuis le navigateur et montrer successivement le trajet direct, le détour et le cas sans imprimante.
- Montrer le résultat de la demande sans contrainte d’équipement, puis expliquer l’effet des données manquantes.
- Conclure sur le périmètre 2D et préparer les tests décrits dans `README.md`.

## Répétition commune

Prévoir environ huit minutes, avec une transition entre chaque personne. Lancer le serveur et vérifier les scénarios avant la soutenance. Chaque membre relit la partie qu’il présente et valide la correspondance entre le code, le rapport et les diapositives.
