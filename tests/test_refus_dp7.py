import hashlib
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from src.refus_dp7 import audit, decrire, motif


class TestRefusDP7(unittest.TestCase):
    def setUp(self):
        plaques = {"p": {"experimental_treatment": ["x", "y", "z"],
                         "vehicle_control": ["v"], "positive_control": ["p"]}}
        self.plan = ((plaques, {}), {}, {"s": ("x", "y", "z")}, "fictif")
        self.raw = (b",x,y,z,v,p,autre\nA,NA,0,2,1,1,NA\nB,,1,2,1,NaN,0\n"
                    b"reserve,?, ?,?, ?,?,?\n")

    def test_denombrement_et_exclusion_autre_serie(self):
        with patch("src.refus_dp7.float", wraps=float, create=True) as convertir:
            r = decrire(BytesIO(self.raw), hashlib.sha256(self.raw).hexdigest(),
                        {"A", "B"}, self.plan)
            self.assertEqual(convertir.call_count, 8)
        self.assertEqual(r["cellules_examinees"], 10)
        self.assertEqual(r["cellules_par_motif"], {"absent": 2, "non positif": 1, "non fini": 1})
        self.assertEqual(r["colonnes_invalides_partout"], 1)
        self.assertEqual(r["triplets_par_nombre_de_defauts"], {0: 0, 1: 1, 2: 1})
        self.assertEqual(r["origines_par_pire_triplet"], {1: 1, 2: 1})
        self.assertEqual(r["minimum_temoins_valides_par_plaque_et_origine"]["positive_control"], 0)

    def test_global_et_par_origine_ne_se_confondent_pas(self):
        brut = b",x,y,z,v,p\nA,,1,2,1,1\nB,1,,2,1,1\nC,1,2,,1,1\n"
        r = decrire(BytesIO(brut), hashlib.sha256(brut).hexdigest(), set("ABC"), self.plan)
        self.assertEqual(r["sorties_par_nombre_de_repetitions_touchees"], {3: 1})
        self.assertEqual(r["triplets_par_nombre_de_defauts"][1], 3)
        self.assertEqual(r["colonnes_invalides_partout"], 0)

    def test_motif(self):
        self.assertEqual(motif(b"abc"), "non numérique")
        self.assertEqual(motif(b"-1.2"), "non positif")
        self.assertEqual(motif(b"inf"), "non fini")
        self.assertIsNone(motif(b"1e-3"))

    def test_empreinte_et_selection(self):
        with self.assertRaises(ValueError):
            decrire(BytesIO(self.raw), "0" * 64, {"A"}, self.plan)
        r = decrire(BytesIO(self.raw), hashlib.sha256(self.raw).hexdigest(), {"absent"}, self.plan)
        self.assertEqual(r["statut"], "données insuffisantes")

    def test_plan_requis(self):
        with patch("src.refus_dp7.revision", return_value=None), \
                patch("src.refus_dp7.selection") as selection:
            self.assertEqual(audit(Path("fictif"))["statut"], "données insuffisantes")
            selection.assert_not_called()
