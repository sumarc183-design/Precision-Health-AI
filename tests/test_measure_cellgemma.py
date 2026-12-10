import subprocess
import sys
import unittest
from pathlib import Path

from src.measure_cellgemma import derive_timings, median

ROOT = Path(__file__).resolve().parents[1]


class MedianTests(unittest.TestCase):
    def test_odd_count_returns_middle_value(self):
        self.assertEqual(median([3.0, 1.0, 2.0]), 2.0)

    def test_even_count_returns_mean_of_middle_values(self):
        self.assertEqual(median([4.0, 1.0, 3.0, 2.0]), 2.5)

    def test_single_value(self):
        self.assertEqual(median([0.7]), 0.7)


class DeriveTimingsTests(unittest.TestCase):
    def test_prefill_is_first_token_minus_one_decode_step(self):
        timings = derive_timings(
            single_times=[6.0, 5.0, 7.0],
            full_times=[13.0, 12.5, 14.0],
            decode_steps=[0.5, 0.4, 0.6, 0.5],
            new_tokens=16,
        )
        self.assertEqual(timings["premier_jeton_s"], 6.0)
        self.assertEqual(timings["decodage_s_par_jeton"], 0.5)
        self.assertAlmostEqual(timings["passage_avant_s"], 5.5)
        self.assertAlmostEqual(timings["decodage_par_generate_s_par_jeton"], 7.0 / 15)

    def test_decode_uses_median_so_one_slow_step_does_not_shift_it(self):
        timings = derive_timings([6.0], [13.0], [0.5, 0.5, 9.0], new_tokens=4)
        self.assertEqual(timings["decodage_s_par_jeton"], 0.5)

    def test_rejects_fewer_than_two_generated_tokens(self):
        with self.assertRaises(ValueError):
            derive_timings([6.0], [6.0], [0.5], new_tokens=1)

    def test_rejects_empty_series(self):
        with self.assertRaises(ValueError):
            derive_timings([], [13.0], [0.5], new_tokens=4)


class CommandLineTests(unittest.TestCase):
    def run_script(self, *arguments):
        return subprocess.run(
            [sys.executable, "-m", "src.measure_cellgemma", "--snapshot", "absent", *arguments],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_refuses_one_generated_token_before_loading_the_model(self):
        result = self.run_script("--new-tokens", "1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("deux jetons générés", result.stderr)

    def test_refuses_zero_repeats_before_loading_the_model(self):
        result = self.run_script("--repeats", "0")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("au moins une répétition", result.stderr)


if __name__ == "__main__":
    unittest.main()
