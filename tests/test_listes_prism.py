import unittest
from pathlib import Path
from unittest.mock import patch

from src.listes_prism import correspondances, partition, verifier


class TestListesPrism(unittest.TestCase):
    def setUp(self):
        self.condition = dict(ModelConditionID="C", ModelID="M", Drug="",
                              DrugConcentration="", DaysWithDrug="", ParentModelConditionID="")
        self.profil = dict(ProfileID="P", ModelID="M", ModelCondition="C",
                           Datatype="rna", Source="BROAD")
        self.ref = dict(ProfileID="P", ModelConditionID="C", ProfileType="rna")

    def selection(self):
        return correspondances({"M"}, [dict(ModelID="M", ProfileType="rna", ProfileID="P")],
                               [self.profil], [self.condition], [self.ref])

    def test_correspondance_complete(self):
        self.assertEqual(self.selection(), {"M": ("P", "C")})

    def test_condition_non_verifiable(self):
        for champ in ("Drug", "DrugConcentration", "DaysWithDrug", "ParentModelConditionID"):
            self.condition[champ] = "inconnu"
            with self.assertRaises(ValueError):
                self.selection()
            self.condition[champ] = ""
        self.ref["ProfileID"] = "autre"
        with self.assertRaises(ValueError):
            self.selection()

    def test_ordre_et_exclusion_des_ponts(self):
        lots = {"A": ("p", "D"), "B": ("p", "D"), "C": ("p", "D"),
                "D": ("q", "E"), "E": ("q", "E")}
        profils = {m: ("profil" + m, "c" + m) for m in "ABCE"}
        liens = [("B", "A"), ("C", "hors"), ("hors", "D")]
        groupes = partition(lots, profils, liens)
        self.assertEqual(groupes, partition(dict(reversed(list(lots.items()))), profils,
                                            list(reversed(liens))))
        self.assertEqual([r["modele"] for r in groupes["D"]], ["A"])
        self.assertEqual([r["modele"] for r in groupes["E"]], ["E"])

    def test_refus_pool_partage(self):
        with self.assertRaises(ValueError):
            partition({"a": ("p", "D"), "b": ("p", "E")}, {"a": ("p1", "c")}, [])

    @patch("src.listes_prism.construire", return_value={"DP7": []})
    def test_refus_derive_avant_ecriture(self, _):
        with patch.object(Path, "open") as ouvrir:
            with self.assertRaisesRegex(ValueError, "Reconstruction"):
                verifier(Path("fictif"), creer=True)
            ouvrir.assert_not_called()
