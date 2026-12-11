"""Tests de l'ordre des requêtes de test et du comptage des unités complètes."""

import unittest

from src import q4_run


def record(perturbation, batch, statut="ok", sortie="+A -B"):
    return {"perturbation": perturbation, "lot": batch, "statut": statut, "sortie": sortie}


class TestRequests(unittest.TestCase):
    def test_lots_consecutifs_et_graines(self):
        requests = q4_run.test_requests(["X", "Y"])
        self.assertEqual(
            requests,
            [("X", "batch3", 1000), ("X", "batch4", 1001), ("Y", "batch3", 1002), ("Y", "batch4", 1003)],
        )

    def test_quarante_perturbations_quatre_vingts_requetes(self):
        requests = q4_run.test_requests([f"G{i}" for i in range(40)])
        self.assertEqual(len(requests), 80)
        self.assertEqual(requests[-1][2], 1079)
        self.assertEqual(len({seed for _, _, seed in requests}), 80)


class TestCompleteUnits(unittest.TestCase):
    def test_unite_complete_seulement_avec_les_deux_lots(self):
        records = [record("X", "batch3"), record("X", "batch4"), record("Y", "batch3")]
        units = q4_run.complete_units(records, ["X", "Y"])
        self.assertEqual([p for p, _ in units], ["X"])

    def test_echec_vaut_none_et_compte_comme_fini(self):
        records = [record("X", "batch3"), record("X", "batch4", statut="echec", sortie=None)]
        (perturbation, outputs), = q4_run.complete_units(records, ["X"])
        self.assertEqual(perturbation, "X")
        self.assertIsNone(outputs["batch4"])
        self.assertEqual(outputs["batch3"], "+A -B")

    def test_dernier_enregistrement_l_emporte(self):
        records = [
            record("X", "batch3", statut="echec", sortie=None),
            record("X", "batch3", sortie="+C"),
            record("X", "batch4"),
        ]
        (_, outputs), = q4_run.complete_units(records, ["X"])
        self.assertEqual(outputs["batch3"], "+C")

    def test_ordre_du_tirage_conserve(self):
        records = [record(p, b) for p in ("Y", "X") for b in ("batch3", "batch4")]
        self.assertEqual([p for p, _ in q4_run.complete_units(records, ["X", "Y"])], ["X", "Y"])

    def test_statut_inconnu_non_compte(self):
        records = [record("X", "batch3"), record("X", "batch4", statut="en_cours")]
        self.assertEqual(q4_run.complete_units(records, ["X"]), [])


if __name__ == "__main__":
    unittest.main()
