import hashlib
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from src.controle_dp7 import bilan, controle, lignes, revision
from src.qualite_hts import exemple, fictive, panel


class TestControleDP7(unittest.TestCase):
    def test_seuls_les_champs_autorises_sont_convertis(self):
        brut = b",autre,HTS\nDP8,secret,secret\nDP7,secret,2\n"
        with patch("src.controle_dp7.float", wraps=float, create=True) as convertir:
            resultat = list(lignes(BytesIO(brut), hashlib.sha256(brut).hexdigest(),
                                   {"DP7"}, {"HTS"}))
            convertir.assert_called_once_with(b"2")
        self.assertEqual(resultat, [("DP7", {"HTS": 2.0})])

    def test_refus_empreinte_et_colonnes(self):
        brut = b",x\nA,2\n"
        for sha in ("0" * 64, hashlib.sha256(brut).hexdigest()):
            with self.assertRaises(ValueError):
                list(lignes(BytesIO(brut), sha, {"A"}, {"y"}))

    def test_refus_avant_selection(self):
        with patch("src.controle_dp7.revision", return_value=None), \
                patch("src.controle_dp7.selection") as selection:
            self.assertEqual(controle(Path("demo"), True)["statut"], "données insuffisantes")
            selection.assert_not_called()

    def test_plan_modifie(self):
        with patch("src.controle_dp7.subprocess.run") as git:
            git.side_effect = [unittest.mock.Mock(stdout=v) for v in
                               ("commit", "docs/plans/QUALITE-HTS.md", "ancien", "nouveau")]
            self.assertIsNone(revision())

    def test_aucun_gain_sur_panel_incomplet(self):
        arn = [("a", {"x": 0.}), ("b", {"x": float("nan")}), ("c", {"x": 1.})]
        hts = [("a", fictive(1)), ("b", None), ("c", dict.fromkeys(fictive(1), 1))]
        r = bilan(panel(exemple()), set("abc"), arn, hts)
        self.assertEqual(r["statut"], "données insuffisantes")
        self.assertEqual(r["arn_complets"], 2)
        self.assertEqual(r["hts_complets"], 2)
        self.assertEqual(r["origines_valides"], 1)
        self.assertEqual(sum(r["refus_hts"].values()), 2)
        self.assertNotIn("ecarts_apparies", r)

    def test_origine_absente_ou_dupliquee(self):
        arn = [("a", {"x": 1.})]
        self.assertEqual(bilan(panel(exemple()), {"a"}, arn, [])["statut"],
                         "données insuffisantes")
        with self.assertRaises(ValueError):
            bilan(panel(exemple()), {"a"}, arn * 2, [])

    def test_panel_complet(self):
        r = bilan(panel(exemple()), {"a"}, [("a", {"x": 0.})], [("a", fictive(0))])
        self.assertEqual(r["statut"], "panel complet")
        self.assertEqual(r["origines_valides"], 1)
