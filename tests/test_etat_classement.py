import json
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from src import etat_classement as state
from src.barriere_abstention import REMOVALS, historical_reasons


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.enterContext(patch.object(state.pilot, "FOLDER", self.folder))
        self.enterContext(patch.object(state.pilot, "run_once", side_effect=AssertionError))
        self.digests = {}

    def save(self, key, value):
        raw = json.dumps(value).encode()
        (self.folder / state.FILES[key]).write_bytes(raw)
        self.digests[key] = sha256(raw).hexdigest()

    def controls(self, false_lead=False):
        def negative(case, mode, reason):
            return dict(cas=case, mode=mode, code=0,
                        sortie=dict(statut="données insuffisantes", motif=reason))
        rows = [negative(k, "historique", v) for k, v in historical_reasons().items()]
        rows.extend(negative("V0", k, v) for k, v in REMOVALS.items())
        positive = dict(statut="piste de recherche", piste="TEST_NON_PUBLIC")
        rows.append(dict(cas="V0", mode="complet", code=0, sortie=positive))
        if false_lead:
            rows[0]["sortie"] = positive
        self.save("panel", ["V0"])
        self.save("sorties", rows)

    def test_inventory_without_digests_does_not_decode_or_reserve(self):
        self.assertCountEqual(state.inspect()["fichiers_absents"], state.FILES.values())
        (self.folder / state.FILES["panel"]).write_bytes(b"invalid")
        self.assertEqual(state.inspect()["empreintes_absentes"], [state.FILES["panel"]])
        self.assertEqual(len(list(self.folder.iterdir())), 1)

    def test_bad_digest_is_technical_failure(self):
        self.save("panel", ["V0"])
        with self.assertRaisesRegex(ValueError, "Empreinte"):
            state.inspect(panel="0" * 64)

    def test_false_lead_has_priority_even_without_provenance(self):
        self.controls(True)
        result = state.inspect(**self.digests)
        self.assertEqual(result["barriere"]["fausses_pistes"], 1)
        self.assertIn("échec", result["statut"])
        self.assertNotIn("TEST_NON_PUBLIC", json.dumps(result))

    def test_even_complete_declarations_never_authorize_execution(self):
        self.controls()
        def refs(i):
            return dict(pmids=[str(i)], organismes=[f"demo:{i}"])
        rows = [dict(gene=f"G{i}", variant=f"V{i}", uniprot=refs(1), clinvar=refs(2),
                     opentargets=refs(3)) for i in range(30)]
        self.save("provenance", rows[:-1])
        self.assertEqual(state.inspect(**self.digests)["statut"], "données insuffisantes")
        self.save("provenance", rows)
        result = state.inspect(**self.digests)
        self.assertEqual(result["statut"], "revue manuelle requise")
        self.assertFalse(result["passage_lance"])
        (self.folder / "passage-unique-objectif-b").mkdir()
        self.assertEqual(state.inspect(**self.digests)["statut"], "données insuffisantes")
