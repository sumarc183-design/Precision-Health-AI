import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from src import draw_locus


class FakeResponse:
    """Réponse HTTP minimale, utilisable comme gestionnaire de contexte."""

    def __init__(self, body):
        self.body = body.encode("utf-8")

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *_exception):
        return False


class RanksTests(unittest.TestCase):
    def test_draw_is_reproducible_and_within_the_population(self):
        first = draw_locus.drawn_ranks(250_000)
        second = draw_locus.drawn_ranks(250_000)
        self.assertEqual(first, second, "la graine 42 doit rendre le même tirage")
        self.assertEqual(sorted(first), first)
        self.assertEqual(len(set(first)), draw_locus.DRAW_SIZE, "tirage sans remise")
        self.assertTrue(all(0 <= rank < 250_000 for rank in first))

    def test_another_seed_draws_elsewhere(self):
        self.assertNotEqual(draw_locus.drawn_ranks(250_000, seed=43),
                            draw_locus.drawn_ranks(250_000, seed=42))

    def test_a_population_smaller_than_the_draw_is_refused(self):
        with self.assertRaisesRegex(ValueError, "population trop petite"):
            draw_locus.drawn_ranks(3)


class RequestTests(unittest.TestCase):
    def setUp(self):
        draw_locus._last_request = 0.0

    def test_requests_are_spaced_and_a_refusal_is_retried(self):
        import urllib.error

        pauses = []
        answers = [
            urllib.error.HTTPError("u", 429, "Too Many Requests", {}, None),
            FakeResponse('{"esearchresult": {"count": "7", "idlist": ["42"]}}'),
        ]

        def opener(url, timeout=None):
            answer = answers.pop(0)
            if isinstance(answer, Exception):
                raise answer
            return answer

        with (
            patch.object(draw_locus.urllib.request, "urlopen", opener),
            patch.object(draw_locus.time, "sleep", pauses.append),
        ):
            result = draw_locus.request_ids(0, 1)

        self.assertEqual(result, {"count": 7, "idlist": ["42"]})
        self.assertTrue(pauses, "une attente doit séparer les requêtes")
        self.assertGreaterEqual(
            max(pauses), draw_locus.PAUSE_SECONDS,
            "le refus 429 doit être suivi d'une attente plus longue",
        )

    def test_another_http_error_is_not_retried(self):
        import urllib.error

        def opener(url, timeout=None):
            raise urllib.error.HTTPError("u", 500, "Server Error", {}, None)

        with (
            patch.object(draw_locus.urllib.request, "urlopen", opener),
            patch.object(draw_locus.time, "sleep", lambda _seconds: None),
        ):
            with self.assertRaises(urllib.error.HTTPError):
                draw_locus.request_ids(0, 1)

    def test_an_unexpected_payload_is_refused(self):
        with (
            patch.object(draw_locus.urllib.request, "urlopen",
                         lambda url, timeout=None: FakeResponse('{"erreur": "x"}')),
            patch.object(draw_locus.time, "sleep", lambda _seconds: None),
        ):
            with self.assertRaisesRegex(ValueError, "réponse ClinVar inattendue"):
                draw_locus.request_ids(0, 1)


class PopulationTests(unittest.TestCase):
    def test_the_query_and_the_count_are_written_without_drawing(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "population.json"
            with patch.object(draw_locus, "request_ids",
                              return_value={"count": 123456, "idlist": ["1"]}) as request:
                population = draw_locus.record_population(path)
            request.assert_called_once_with(0, 1)
        self.assertEqual(population["requete"], draw_locus.POPULATION_QUERY)
        self.assertEqual(population["effectif"], 123456)
        self.assertEqual(population["graine"], 42)
        self.assertEqual(len(population["sha256"]), 64)
        self.assertNotIn("loci", population, "fixer la population ne tire rien")


class DrawTests(unittest.TestCase):
    def population(self, directory, effectif=250_000):
        path = Path(directory) / "population.json"
        path.write_text(json.dumps({
            "requete": draw_locus.POPULATION_QUERY, "effectif": effectif,
            "graine": 42, "tirage_prevu": 5, "date": "2026-12-15",
        }), encoding="utf-8")
        return path

    def test_each_drawn_rank_is_requested_once(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.population(directory)
            target = Path(directory) / "tirage.json"
            expected = draw_locus.drawn_ranks(250_000)

            def answer(retstart, retmax):
                return {"count": 250_000, "idlist": [f"id-{retstart}"]}

            with patch.object(draw_locus, "request_ids", side_effect=answer) as request:
                result = draw_locus.draw(source, target)

        self.assertEqual([call.args[0] for call in request.call_args_list], expected)
        self.assertEqual(result["rangs"], expected)
        self.assertEqual([locus["clinvar_id"] for locus in result["loci"]],
                         [f"id-{rank}" for rank in expected])
        self.assertEqual(len(result["sha256"]), 64)

    def test_a_changed_population_stops_the_draw(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.population(directory)
            with patch.object(draw_locus, "request_ids",
                              return_value={"count": 249_999, "idlist": ["x"]}):
                with self.assertRaisesRegex(ValueError, "effectif changé"):
                    draw_locus.draw(source, Path(directory) / "tirage.json")

    def test_an_empty_rank_stops_the_draw(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.population(directory)
            with patch.object(draw_locus, "request_ids",
                              return_value={"count": 250_000, "idlist": []}):
                with self.assertRaisesRegex(ValueError, "aucun identifiant au rang"):
                    draw_locus.draw(source, Path(directory) / "tirage.json")


class MainTests(unittest.TestCase):
    def test_drawing_without_a_population_stops(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(draw_locus, "DATA_DIR", Path(directory)):
                with self.assertRaises(SystemExit) as stop:
                    main_output = io.StringIO()
                    with redirect_stdout(main_output):
                        draw_locus.main(["--tirage"])
        self.assertEqual(stop.exception.code, 2)

    def test_an_action_is_required(self):
        with self.assertRaises(SystemExit):
            draw_locus.main([])


if __name__ == "__main__":
    unittest.main()


class SealTests(unittest.TestCase):
    """Un fichier scellé ne se remplace pas, même par un tirage plus récent."""

    def test_sealing_writes_the_bytes_and_returns_their_fingerprint(self):
        from hashlib import sha256
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nouveau.json"
            digest = draw_locus.seal(path, b'{"a":1}')
            self.assertEqual(path.read_bytes(), b'{"a":1}')
            self.assertEqual(digest, sha256(b'{"a":1}').hexdigest())

    def test_sealing_refuses_an_existing_file_without_touching_it(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scelle.json"
            path.write_bytes(b'{"premier":true}')
            with self.assertRaises(FileExistsError) as caught:
                draw_locus.seal(path, b'{"second":true}')
            self.assertIn("scelle.json", str(caught.exception))
            self.assertEqual(path.read_bytes(), b'{"premier":true}')


class SecondDrawTests(unittest.TestCase):
    """Le second tirage prend sa graine et son effectif sans toucher au premier."""

    def test_the_population_records_the_seed_and_count_it_was_given(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "population-2.json"
            with patch.object(draw_locus, "request_ids",
                              return_value={"count": 2512092, "idlist": []}):
                population = draw_locus.record_population(path, seed=43, count=10)
        self.assertEqual(population["graine"], 43)
        self.assertEqual(population["tirage_prevu"], 10)
        self.assertEqual(population["requete"], draw_locus.POPULATION_QUERY)

    def test_a_second_draw_with_another_seed_is_not_a_superset_of_the_first(self):
        first = draw_locus.drawn_ranks(2512092, seed=42, count=5)
        second = draw_locus.drawn_ranks(2512092, seed=43, count=10)
        self.assertEqual(len(set(second)), 10)
        self.assertFalse(set(first) <= set(second))

    def test_the_same_seed_with_a_larger_count_does_keep_the_first_ranks(self):
        """Fait vérifié le 16 décembre, contre ce que le protocole affirmait.

        random.Random(42).sample consomme le même flux pour ses cinq premiers
        tirages, donc un effectif plus grand étend le tirage au lieu de le
        remplacer. La première rédaction du paragraphe sur la graine disait
        l'inverse ; cet essai empêche de la réécrire.
        """
        five = draw_locus.drawn_ranks(2512092, seed=42, count=5)
        fifteen = draw_locus.drawn_ranks(2512092, seed=42, count=15)
        self.assertTrue(set(five) <= set(fifteen))
        self.assertEqual(len(set(fifteen) - set(five)), 10)

    def test_the_suffix_sends_each_file_beside_the_first_draw(self):
        seen = {}

        def remember(path, seed=draw_locus.SEED, count=draw_locus.DRAW_SIZE):
            seen["path"] = path
            seen["seed"] = seed
            seen["count"] = count
            return {"effectif": 2512092}

        with patch.object(draw_locus, "record_population", remember):
            with redirect_stdout(io.StringIO()):
                draw_locus.main(["--population", "--graine", "43",
                                 "--effectif", "10", "--suffixe", "2"])
        self.assertEqual(seen["path"].name, "clinvar-population-locus-2.json")
        self.assertEqual((seen["seed"], seen["count"]), (43, 10))
