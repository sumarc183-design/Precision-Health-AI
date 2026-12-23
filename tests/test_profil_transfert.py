import unittest
from unittest.mock import patch

from src import profil_transfert as profile


def row(n):
    return {"statut": "mesuré", "cpu_s": n, "duree_s": n + 1,
            "pic_mio": 10 * n, "sha256": profile.EXPECTED}


class ProfileTests(unittest.TestCase):
    def test_digest_independent_of_field_order(self):
        self.assertEqual(profile.digest({"a": 1, "b": 2}), profile.digest({"b": 2, "a": 1}))
        self.assertNotEqual(profile.digest({"a": 1}), profile.digest({"a": 2}))

    def test_exclude_warmup_and_keep_peak(self):
        with patch.object(profile, "run", side_effect=[row(i) for i in [99, 2, 1, 4, 5, 3]]):
            self.assertEqual(profile.profile(), {"statut": "conforme", "repetitions": 5,
                             "duree_mediane_s": 4, "cpu_median_s": 3, "pic_max_mio": 50})

    def test_drift_at_any_step_aborts(self):
        with patch.object(profile, "run", side_effect=[row(0), dict(row(1), sha256="autre")]):
            with self.assertRaisesRegex(ValueError, "différents"):
                profile.profile()

    def test_missing_data_or_unavailable_memory_counter(self):
        with patch.object(profile, "run", return_value={"statut": "données insuffisantes"}):
            self.assertEqual(profile.profile(), {"statut": "données insuffisantes"})
        with patch.object(profile, "run", return_value=dict(row(1), pic_mio=None)):
            self.assertIsNone(profile.profile()["pic_max_mio"])
