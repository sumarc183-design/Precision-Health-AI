import unittest

from src.transfert_fonction import SOURCE, REVIEWED, baseline, combine, compare, ranks


class TransferTests(unittest.TestCase):
    def test_no_shared_gene(self):
        for target, source in SOURCE.items():
            self.assertNotEqual(REVIEWED[target][0], REVIEWED[source][0])
        with self.assertRaises(ValueError):
            compare("00001319-a-1", "00001320-a-1", {}, {}, {})

    def test_unseen_pair_uses_source_only(self):
        source = {("A", 1, "T"): 3, ("A", 2, "T"): 5, ("G", 4, "A"): -1}
        keys = [("A", 9, "T"), ("T", 9, "A")]
        result, missing = baseline(source, keys)
        self.assertEqual((list(result.values()), missing), ([4, 3], 1))

    def test_ties_and_disagreement(self):
        a, b, c = [("A", 1, x) for x in "BCD"]
        first = {a: 1, b: 2, c: 2}
        self.assertEqual(ranks([a, b, c], first), {a: 2, b: 5, c: 5})
        fused, counts = combine(first, {a: 4, b: 1, c: 1})
        self.assertEqual(len(set(fused.values())), 1)
        self.assertEqual(counts, {"paires_sans_egalite": 2, "sens_opposes": 2})

    def test_missing_source(self):
        self.assertEqual(compare("00000716-a-1", "00001319-a-1", {}, {}, {})["statut"],
                         "données insuffisantes")
