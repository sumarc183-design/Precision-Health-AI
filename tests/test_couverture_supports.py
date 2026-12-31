import unittest

from src.couverture_supports import decrire


class CouvertureTests(unittest.TestCase):
    def setUp(self):
        self.cat, self.mesures = [], []
        for i in range(2):
            self.cat.append({"IDs": f"BRD:{i}", "screen": "REP.1M",
                             "repurposing_target": ("A, B" if not i else "a, C"),
                             "MOA": ("NA" if not i else "exemple")})
            for rep in range(1, 4):
                base = dict(screen="REP1M", culture="PR500B", compound_plate=str(i),
                            prism_replicate=f"{i}-{rep}", rep=f"X{rep}")
                self.mesures.append(dict(base, perturbation_type="trt_cp", broad_id=str(i),
                                         perturbation_well=str(rep), dose="test"))
                for role in ("ctl_vehicle", "trt_poscon"):
                    for n in range(32 - i):
                        self.mesures.append(dict(base, perturbation_type=role,
                                                 perturbation_well=role + str(n)))

    def test_comptage_par_identifiant(self):
        r = decrire(self.mesures, self.cat)
        self.assertEqual(r["supports_representes"], 1)
        self.assertEqual(r["stricts"]["entrees"], 1)
        self.assertEqual(r["stricts"]["avec_mecanisme"], 0)
        self.assertEqual(r["autres_triplets"]["avec_mecanisme"], 1)
        self.assertEqual(r["cibles_communes"], 1)
        self.assertEqual(r["cibles_uniquement_exclues"], 1)
        self.assertFalse(r["passage_autorise"])
        self.assertEqual(r, decrire(self.mesures[::-1], self.cat[::-1]))

    def test_catalogue_incomplet_ou_duplique(self):
        for cat in (self.cat[:1], self.cat * 2):
            with self.assertRaises(ValueError):
                decrire(self.mesures, cat)

    def test_sans_groupe_de_comparaison(self):
        r = decrire([m for m in self.mesures if m["compound_plate"] == "0"], self.cat[:1])
        self.assertEqual(r["statut"], "données insuffisantes")
