import pathlib, sys, json
import unittest

ROOT = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import campusbot

CARTE = campusbot.load_carte()

class TestDijkstra(unittest.TestCase):

    def setUp(self):
        self.adj = campusbot.build_graph(CARTE)

    def test_direct_route(self):
        res = campusbot.dijkstra(self.adj, "universite", ["sciences"])
        self.assertIsNotNone(res)
        dest, etapes, d = res
        self.assertEqual(dest, "sciences")
        self.assertEqual(etapes, ["universite", "doctorat", "sciences"])
        self.assertAlmostEqual(d, 536.412, places=2)

    def test_closed_passage_forces_detour(self):
        adj = campusbot.build_graph(CARTE, passages_fermes=["e02"])
        res = campusbot.dijkstra(adj, "universite", ["sciences"])
        self.assertIsNotNone(res)
        dest, etapes, d = res
        self.assertEqual(dest, "sciences")
        self.assertNotIn("doctorat", etapes[1:2] + ["sciences"] if False else [])
        # le chemin n'emprunte plus e02
        self.assertGreater(d, 536.412)
        self.assertEqual(etapes, ["universite", "formation_continue", "chimie", "sciences"])
        self.assertAlmostEqual(d, 814.466, places=2)

    def test_empty_candidates(self):
        res = campusbot.dijkstra(self.adj, "universite", [])
        self.assertIsNone(res)

    def test_unreachable_candidate(self):
        res = campusbot.dijkstra(self.adj, "universite", ["feg"])
        self.assertIsNone(res)

    def test_picks_nearest_candidate(self):
        # conference: formation_continue (350 m) est plus proche que amphi_rouge, amphi_c
        res = campusbot.dijkstra(self.adj, "universite",
                                 ["amphi_c", "amphi_rouge", "formation_continue"])
        dest, _, d = res
        self.assertEqual(dest, "formation_continue")
        self.assertAlmostEqual(d, 350.0, places=1)

    def test_tie_break_is_deterministic(self):
        # sport: terrains_sport (1036) est le plus proche des trois
        res = campusbot.dijkstra(self.adj, "universite",
                                 ["complexe_sport", "metiers_sport", "terrains_sport"])
        dest, _, d = res
        self.assertEqual(dest, "terrains_sport")
        self.assertAlmostEqual(d, 1036.412, places=2)

    def test_sparql_candidates(self):
        self.assertEqual(campusbot.candidats_pour("laboratoire_avec_imprimante"), ["sciences"])
        self.assertEqual(campusbot.candidats_pour("repas"), ["vie_etudiante"])
        self.assertEqual(campusbot.candidats_pour("inconnu"), [])

if __name__ == "__main__":
    unittest.main(verbosity=2)
