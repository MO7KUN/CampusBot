import unittest

from campusbot import naviguer


class ValidationCampusBot(unittest.TestCase):
    def test_laboratoire_avec_imprimante(self):
        resultat = naviguer("laboratoire_imprimante")
        self.assertEqual(resultat["candidats"], ["LabA"])
        self.assertEqual(resultat["chemin"], ["Accueil", "CarrefourOuest", "CarrefourEst", "LabA"])
        self.assertEqual(resultat["distance_m"], 27)

    def test_passage_ferme(self):
        resultat = naviguer("laboratoire_imprimante", passage_ferme=True)
        self.assertEqual(resultat["chemin"], ["Accueil", "CarrefourOuest", "Bibliotheque", "CarrefourEst", "LabA"])
        self.assertEqual(resultat["distance_m"], 39)

    def test_information_imprimante_absente(self):
        for demande in ("laboratoire_imprimante", "imprimante"):
            with self.subTest(demande=demande):
                resultat = naviguer(demande, imprimante_retiree=True)
                self.assertEqual(resultat["candidats"], [])
                self.assertEqual(resultat["position"], "Accueil")
                self.assertIsNone(resultat["distance_m"])

    def test_plusieurs_laboratoires(self):
        resultat = naviguer("laboratoire")
        self.assertEqual(resultat["candidats"], ["LabA", "LabB"])
        self.assertEqual((resultat["destination"], resultat["distance_m"]), ("LabB", 16))

    def test_equipement_et_service(self):
        self.assertEqual(naviguer("imprimante")["destination"], "LabA")
        self.assertEqual(naviguer("scolarite")["distance_m"], 29)

    def test_depart_sur_la_destination(self):
        resultat = naviguer("laboratoire_imprimante", depart="LabA")
        self.assertEqual((resultat["chemin"], resultat["distance_m"]), (["LabA"], 0))


if __name__ == "__main__":
    unittest.main()
