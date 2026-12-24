# Requetes SPARQL pour les 11 besoins de CampusBot
# Prefixe commun : <https://exemple.org/campus/>

PREFIX = "PREFIX : <https://exemple.org/campus/>\n"

QUERIES = {
    "laboratoire": PREFIX + """
        SELECT DISTINCT ?lieu WHERE { ?lieu a :Laboratoire . }
        ORDER BY ?lieu
    """,

    "laboratoire_equipe": PREFIX + """
        SELECT DISTINCT ?lieu WHERE {
            ?lieu a :Laboratoire ;
                  :contient ?eq .
        }
        ORDER BY ?lieu
    """,

    "laboratoire_avec_imprimante": PREFIX + """
        SELECT DISTINCT ?lieu WHERE {
            ?lieu a :Laboratoire ;
                  :appartientA :DepartementInformatique ;
                  :contient ?eq .
            ?eq a :Imprimante .
        }
        ORDER BY ?lieu
    """,

    "imprimante": PREFIX + """
        SELECT DISTINCT ?lieu WHERE {
            ?lieu :contient ?eq .
            ?eq a :Imprimante .
        }
        ORDER BY ?lieu
    """,

    "revision": PREFIX + """
        SELECT DISTINCT ?lieu WHERE { ?lieu :proposeService :Revision . }
        ORDER BY ?lieu
    """,

    "conference": PREFIX + """
        SELECT DISTINCT ?lieu WHERE { ?lieu :proposeService :Conference . }
        ORDER BY ?lieu
    """,

    "repas": PREFIX + """
        SELECT DISTINCT ?lieu WHERE { ?lieu :proposeService :Repas . }
        ORDER BY ?lieu
    """,

    "soins": PREFIX + """
        SELECT DISTINCT ?lieu WHERE { ?lieu :proposeService :Soins . }
        ORDER BY ?lieu
    """,

    "sport": PREFIX + """
        SELECT DISTINCT ?lieu WHERE { ?lieu :proposeService :Sport . }
        ORDER BY ?lieu
    """,

    "transport": PREFIX + """
        SELECT DISTINCT ?lieu WHERE { ?lieu :proposeService :Transport . }
        ORDER BY ?lieu
    """,

    "logement": PREFIX + """
        SELECT DISTINCT ?lieu WHERE { ?lieu :proposeService :Logement . }
        ORDER BY ?lieu
    """,

    "scolarite": PREFIX + """
        SELECT DISTINCT ?lieu WHERE { ?lieu :proposeService :Scolarite . }
        ORDER BY ?lieu
    """,
}
