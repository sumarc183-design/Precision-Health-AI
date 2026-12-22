import unittest
from copy import deepcopy
from unittest.mock import patch

from src import controles_pah as controls


class PahControls(unittest.TestCase):
    def setUp(self):
        self.payload = {
            "vep": [{"transcript_consequences": [{"mane_select": "demo"}]}],
            "clinvar": {"result": {"577": {"germline_classification": {"trait_set": [1]}}}},
            "opentargets": {"data": {"target": {"associatedDiseases": {"count": 1, "rows": [1]}}}},
        }

    def test_isolated_removals_never_change_original(self):
        original = deepcopy(self.payload)
        for mode, source in (("sans_condition", "clinvar"), ("sans_mane", "vep"),
                             ("sans_association", "opentargets")):
            changed = controls.remove_one(self.payload, mode)
            self.assertEqual([k for k in original if changed[k] != original[k]], [source])
            with self.assertRaisesRegex(ValueError, "aucune preuve"):
                controls.remove_one(changed, mode)
        self.assertEqual(self.payload, original)

    def test_hash_failure_stops_before_execution(self):
        with patch.object(controls, "verified", side_effect=ValueError("empreinte")), \
                patch.object(controls, "run_case") as launch:
            with self.assertRaises(ValueError):
                controls.audit()
            launch.assert_not_called()

    def test_false_lead_or_silent_positive_control_is_visible(self):
        import json
        positive = {"statut": "piste de recherche", "piste": "fictive"}
        negative = {"statut": "données insuffisantes", "motif": controls.REMOVALS["sans_mane"]}
        inputs = [b"test", *(json.dumps(self.payload[key]).encode() for key in controls.SOURCES)]
        with patch.object(controls, "verified", side_effect=inputs), \
                patch.object(controls, "DATA_DIR", controls.DATA_DIR.parent), \
                patch.object(controls, "run_case", side_effect=[negative, positive, negative, negative]):
            rows = controls.audit()["controles"]
        self.assertTrue(rows["sans_mane"]["conforme"])
        for key in ("complet", "sans_condition", "sans_association"):
            self.assertFalse(rows[key]["conforme"])
