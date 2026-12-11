"""Tests de l'ordre des requêtes de test et du comptage des unités complètes."""

import argparse
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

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

    def test_deux_sorties_finies_arretent_le_calcul(self):
        records = [record("X", "batch3", statut="echec", sortie=None), record("X", "batch3", sortie="+C")]
        with self.assertRaises(SystemExit):
            q4_run.complete_units(records, ["X"])

    def test_relance_apres_erreur_gpu_acceptee(self):
        records = [
            record("X", "batch3", statut="a_relancer", sortie=None),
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


SYMBOLS = ["A", "B", "C", "D"]
REFERENCE = np.array([0.1, -0.2, 0.3, 0.0])
TRUTH = np.array([1.0, -1.0, 0.2, 0.0])


def fake_context(sample):
    means = {}
    for batch in ("batch3", "batch4"):
        control = np.array([1.0, 2.0, 3.0, 4.0])
        means[(batch, "Nontargeting")] = control
        for p in sample:
            means[(batch, p)] = control + TRUTH
    return {
        "means": means, "reference": REFERENCE, "evaluated": np.arange(4), "symbols": SYMBOLS,
        "batches": {"batch3", "batch4"}, "summary": {"echantillon_test": sample},
    }


def perfect(text, baseline):
    return TRUTH - REFERENCE


class TestEvaluateUnits(unittest.TestCase):
    def test_prediction_parfaite_donne_un_ecart_positif(self):
        row, = q4_run.evaluate_units([("X", {"batch3": "+A -B", "batch4": "+A -B"})], fake_context(["X"]), perfect)
        expected = 1.0 - np.corrcoef(REFERENCE, TRUTH)[0, 1]
        self.assertAlmostEqual(row["ecart"], expected)
        self.assertGreater(row["r_signature"], 0)

    def test_echec_vaut_un_ecart_nul(self):
        row, = q4_run.evaluate_units([("X", {"batch3": None, "batch4": None})], fake_context(["X"]), perfect)
        self.assertEqual((row["ecart"], row["r_signature"], row["echecs"]), (0.0, 0.0, 2))

    def test_prediction_parfaite_dans_un_lot_sur_deux(self):
        row, = q4_run.evaluate_units([("X", {"batch3": "+A", "batch4": None})], fake_context(["X"]), perfect)
        self.assertAlmostEqual(row["ecart"], (1.0 - np.corrcoef(REFERENCE, TRUTH)[0, 1]) / 2)


class TestResidual(unittest.TestCase):
    def test_gene_absent_reste_nul(self):
        values = q4_run.residual(
            "+b -D +INCONNU", np.array([1.0, 2.0, 3.0, 4.0]), SYMBOLS,
            lambda features, baseline: np.array([10 * b if f[0] else -b for f, b in zip(features, baseline)]),
        )
        self.assertEqual(values.tolist(), [0.0, 20.0, 0.0, -4.0])

    def test_sortie_illisible_donne_un_residu_nul(self):
        values = q4_run.residual("rien", np.ones(4), SYMBOLS, None)
        self.assertEqual(values.tolist(), [0.0] * 4)


class TestSummarize(unittest.TestCase):
    @staticmethod
    def rows(gaps):
        return [{"ecart": g, "r_signature": 0.0} for g in gaps]

    def test_dix_neuf_unites_sans_mesure_publiee(self):
        result = q4_run.summarize(self.rows([0.1] * 19))
        self.assertEqual(result["statut_q4"], "non mesurable")
        self.assertEqual(result["decision"], "pivot (Q4 non mesurable)")
        self.assertNotIn("ic95", result)
        self.assertNotIn("ecart_moyen", result)

    def test_vingt_unites_mesurees(self):
        self.assertEqual(q4_run.summarize(self.rows([0.1] * 20))["decision"], "go")
        self.assertEqual(q4_run.summarize(self.rows([-0.1] * 20))["decision"], "pivot")
        self.assertEqual(q4_run.summarize(self.rows([0.0] * 20))["decision"], "pivot")

    def test_aucune_unite(self):
        self.assertEqual(q4_run.summarize([])["statut_q4"], "non mesurable")

    def test_ecart_indefini_non_mesurable(self):
        result = q4_run.summarize(self.rows([0.1] * 20 + [float("nan")]))
        self.assertEqual(result["statut_q4"], "non mesurable")
        self.assertNotIn("ic95", result)


class TestScore(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.dir = Path(temporary.name)
        self.sample = [f"G{i}" for i in range(40)]
        decoder = self.dir / "decoders" / "vcc"
        decoder.mkdir(parents=True)
        for path in (decoder / "model.safetensors", self.dir / "requetes.jsonl", self.dir / "test.npz",
                     self.dir / "prep.npz", self.dir / "prep.json"):
            path.write_bytes(b"fictif")
        self.arguments = argparse.Namespace(
            output=self.dir / "score.json", requetes=self.dir / "requetes.jsonl", snapshot=self.dir,
            genes=None, prepared=self.dir / "prep.npz", aggregats=self.dir / "test.npz",
            sorties=self.dir / "sorties.jsonl", arret_17_decembre=False,
        )
        self.records = [
            {"perturbation": p, "lot": b, "graine": s, "statut": "ok", "sortie": "+A -B",
             "duree_s": 1.0, "jetons_generes": 2000}
            for p, b, s in q4_run.test_requests(self.sample)
        ]

    def run_score(self, context=None):
        self.arguments.sorties.write_text(
            "\n".join(json.dumps(r) for r in self.records), encoding="utf-8"
        )
        with (
            mock.patch.object(q4_run, "load_context", return_value=context or fake_context(self.sample)),
            mock.patch.object(q4_run, "ExpressionDecoder"),
            mock.patch.object(q4_run, "residual", lambda text, base, symbols, decoder: perfect(text, base)),
            mock.patch.object(q4_run, "TEST_REQUESTS_SHA256",
                              q4_run.file_sha256(self.dir / "requetes.jsonl")),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            q4_run.score(self.arguments)
        return json.loads(
            self.arguments.output.read_text(encoding="utf-8"),
            parse_constant=lambda name: self.fail(f"JSON non strict : {name}"),
        )

    def test_passage_complet(self):
        result = self.run_score()
        self.assertEqual((result["unites"], result["statut_q4"], result["decision"]), (40, "mesuré", "go"))
        self.assertEqual(result["jetons_generes"]["coupees_a_la_limite"], 80)
        self.assertEqual(result["provenance"]["decodeur"], "vcc")
        self.assertEqual(result["provenance"]["sha256"]["sorties"], q4_run.file_sha256(self.arguments.sorties))

    def test_second_score_refuse(self):
        self.run_score()
        with self.assertRaises(SystemExit):
            self.run_score()

    def test_requetes_differentes_refusees(self):
        with self.assertRaises(SystemExit):
            q4_run.score(self.arguments)

    def test_generation_incomplete_refusee_avant_l_echeance(self):
        self.records.pop()
        with self.assertRaises(SystemExit):
            self.run_score()
        self.assertFalse(self.arguments.output.exists())

    def test_arret_du_17_decembre_accepte_39_unites(self):
        self.records.pop()
        self.arguments.arret_17_decembre = True
        self.assertEqual(self.run_score()["unites"], 39)

    def test_sortie_d_un_autre_passage_refusee(self):
        self.records[0]["graine"] = 2000
        with self.assertRaises(SystemExit):
            self.run_score()

    def test_ligne_tronquee_refusee(self):
        path = self.dir / "tronque.jsonl"
        path.write_text('{"perturbation": "G0", "lo', encoding="utf-8")
        with self.assertRaises(SystemExit):
            q4_run.read_outputs(path, self.sample)

    def test_reference_constante_donne_un_json_strict(self):
        context = fake_context(self.sample) | {"reference": np.zeros(4)}
        result = self.run_score(context)
        self.assertEqual(result["statut_q4"], "non mesurable")
        self.assertIsNone(result["par_perturbation"][0]["ecart"])


if __name__ == "__main__":
    unittest.main()
