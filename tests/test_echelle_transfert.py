import math
import unittest

from src.echelle_transfert import controle_echelle
from src.qualite_hts import separation_temoins


def triplet():
    return {f"X{i}": {"vehicules": [5 + i, 7 + i] * 16,
                      "positifs": [-2 + i, i] * 16, "mesure": x}
            for i, x in enumerate([0, -1, 4], 1)}


class EchelleTests(unittest.TestCase):
    def test_equivalence_et_reference_hts(self):
        logs = triplet()
        brut = {k: {"vehicules": list(map(math.exp2, p["vehicules"])),
                    "positifs": list(map(math.exp2, p["positifs"])),
                    "mesure": math.exp2(p["mesure"])} for k, p in logs.items()}
        a = controle_echelle(brut, unite="MFI")
        b = controle_echelle(logs, unite="LMFI")
        self.assertEqual(a, b)
        self.assertEqual(a["centrage"], -7)
        self.assertEqual(a["separation"], separation_temoins(
            [x for p in brut.values() for x in p["vehicules"]],
            [x for p in brut.values() for x in p["positifs"]]))

    def test_unite_inconnue_ou_mfi_non_positive(self):
        for unite in ("MFI", "LFC_cb", None):
            self.assertEqual(controle_echelle(triplet(), unite=unite)["statut"],
                             "données insuffisantes")

    def test_refus_qualite(self):
        for valeur in (None, float("nan"), True, float("inf")):
            t = triplet()
            t["X2"]["mesure"] = valeur
            self.assertEqual(controle_echelle(t, unite="LMFI")["statut"], "données insuffisantes")
        t = triplet()
        for p in t.values():
            p["positifs"] = p["vehicules"]
        self.assertEqual(controle_echelle(t, unite="LMFI")["statut"], "données insuffisantes")

    def test_pas_de_retrait_des_absences(self):
        t = triplet()
        t["X1"]["positifs"].pop()
        self.assertEqual(controle_echelle(t, unite="LMFI")["statut"], "données insuffisantes")
        del t["X1"]
        self.assertEqual(controle_echelle(t, unite="LMFI")["statut"], "données insuffisantes")
