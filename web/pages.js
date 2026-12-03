function trajetStatique(args) {
  const depart = args.get('depart');
  const demande = args.get('demande');
  const cible = args.get('destination');
  const variante = campus.variantes[Number(args.get('passage_ferme'))];
  const candidats = cible ? [cible] : campus.scenarios[demande + '/' + args.get('imprimante_retiree')];
  const resultat = {lieux: campus.lieux, passages: variante.passages, depart, position: depart,
    candidats, chemin: [], distance_m: null};
  const possibles = candidats.filter(id => variante.trajets[depart][id]).sort();
  possibles.sort((a, b) => variante.trajets[depart][a][1] - variante.trajets[depart][b][1]);
  const destination = possibles[0];
  if (!destination) {
    resultat.message = candidats.length ? 'Les lieux correspondants sont inaccessibles par les passages ouverts.'
      : 'Aucun lieu ne satisfait la demande selon les données disponibles.';
    return resultat;
  }
  const [chemin, distance_m] = variante.trajets[depart][destination];
  let message = cible ? 'Trajet vers ' + campus.noms[cible] + '.' : campus.noms[destination] + ' ' + campus.raisons[demande] + '.';
  if (candidats.length > 1) message += ' C’est le lieu correspondant accessible au moindre coût.';
  return {...resultat, position: destination, destination, chemin, distance_m, message};
}
