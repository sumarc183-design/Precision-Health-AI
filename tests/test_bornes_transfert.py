import unittest
from itertools import permutations, product

from src.bornes_transfert import encadrer
from src.identite_transfert import classer_si_separe


def prediction():
    return classer_si_separe(
        {"p": [1, 0], "q": [0, 1]}, {"x": [1, 0], "y": [0, 1]},
        {"p": {"x": 1, "y": 0}, "q": {"x": 0, "y": 1}},
        {"r": [1, 0], "s": [0, 1]}, {"a": [1, 0], "b": [0, 1]},
        familles_origines={i: i for i in "pqrs"}, familles_chimiques={i: i for i in "xyab"},
        lots_appris={i: ("1", "2", "3") for i in "pq"},
        lots_reserves={i: ("4", "5", "6") for i in "rs"})


class BornesTests(unittest.TestCase):
    def test_transfert_et_origine_vide_conservee(self):
        p = prediction()
        y = {"r": {"a": -1, "b": 0}, "s": {"a": 0, "b": -1}}
        r = encadrer(p, y, k=1)
        self.assertEqual((r["borne_basse"], r["borne_haute"]), (.5, .5))
        y["s"] = {"b": None, "a": None}
        r = encadrer(p, y, k=1)
        self.assertEqual((r["sans_mesure"], r["absents"], r["couples"]), (1, 2, 4))
        self.assertEqual((r["borne_basse"], r["borne_haute"]), (0, .5))

    def test_enumeration_independante_avec_egalites(self):
        # Moyenne sur tous les ordres compatibles avec les mesures complétées.
        p = dict(statut="exploratoire", reference=list(zip("abcd", (1, 1, 0, 0))),
                 par_origine={"r": list(zip("abcd", (0, 0, 1, 1)))})
        for valeurs in product((0, 1, None), repeat=4):
            if all(v is None for v in valeurs):
                continue
            y = dict(zip("abcd", valeurs))
            possibles = []
            for choix in product((-1, 2), repeat=valeurs.count(None)):
                it = iter(choix)
                complet = {i: next(it) if v is None else v for i, v in y.items()}
                ordres = [o for o in permutations("abcd")
                          if list(map(complet.get, o)) == sorted(complet.values())]
                possibles.append(sum(sum(1 if i in "cd" else -1 for i in o[:2])
                                      for o in ordres) / (2 * len(ordres)))
            r = encadrer(p, {"r": y}, k=2)
            self.assertAlmostEqual(r["borne_basse"], min(possibles))
            self.assertAlmostEqual(r["borne_haute"], max(possibles))

    def test_meme_couverture_conclusions_differentes(self):
        ids = "abcdefghij"
        p = dict(statut="exploratoire", reference=[(i, int(i == "a")) for i in ids],
                 par_origine={"r": [(i, int(i == "b")) for i in ids]})
        for absent, attendu in (("j", (0, 1)), ("a", (-1, 1))):
            y = {i: 0 if i == "b" else 1 for i in ids}
            y[absent] = None
            r = encadrer(p, {"r": y}, k=1)
            self.assertEqual((r["borne_basse"], r["borne_haute"]), attendu)

    def test_dix_places_et_dix_pour_cent_absents(self):
        ids = [f"{g}{j}" for g in "AB" for j in range(10)]
        p = dict(statut="exploratoire", reference=[(i, int(i.startswith("A"))) for i in ids],
                 par_origine={"r": [(i, int(i.startswith("B"))) for i in ids]})
        for groupes, bornes in (("BBBBBBBBBBAAAAAAAA", (.6, 1)),
                                ("AAAABBBBBBBBAAAABB", (-.2, .2))):
            y = dict.fromkeys(ids)
            index = {"A": 0, "B": 0}
            for rang, groupe in enumerate(groupes):
                y[groupe + str(index[groupe])] = rang
                index[groupe] += 1
            r = encadrer(p, {"r": y})
            self.assertEqual((r["k"], r["absents"], r["couples"]), (10, 2, 20))
            self.assertEqual((r["borne_basse"], r["borne_haute"]), bornes)

    def test_abstentions(self):
        p = prediction()
        y = {i: {"a": 0, "b": -1} for i in "rs"}
        for k in (0, True, 3):
            self.assertEqual(encadrer(p, y, k=k)["statut"], "données insuffisantes")
        for ligne in ({}, {"a": 0}, {"a": True, "b": 1}, {"a": float("nan"), "b": 1}):
            self.assertEqual(encadrer(p, dict(y, r=ligne), k=1)["statut"], "données insuffisantes")
        vides = {i: dict(a=None, b=None) for i in "rs"}
        self.assertEqual(encadrer(p, vides, k=1)["statut"], "données insuffisantes")
        for ligne in ([("a", 1), ("a", 0)], [("a", 0), ("b", float("inf"))], [("c", 1)]):
            p["par_origine"]["r"] = ligne
            self.assertEqual(encadrer(p, y, k=1)["statut"], "données insuffisantes")
