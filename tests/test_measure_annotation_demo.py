import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from src import measure_annotation_demo


class PeakMemoryTests(unittest.TestCase):
    def test_unites_de_la_memoire_residente(self):
        from unittest.mock import Mock

        resource = Mock()
        for systeme, unite in (("linux", 1024), ("darwin", 1024 ** 2)):
            with self.subTest(systeme=systeme), patch.dict("sys.modules", {"resource": resource}), \
                    patch("sys.platform", systeme):
                resource.getrusage.return_value.ru_maxrss = 3 * unite
                self.assertEqual(measure_annotation_demo.peak_working_set_mib(), 3.)
                resource.getrusage.assert_called_with(resource.RUSAGE_SELF)

    def test_peak_is_read_from_the_running_process(self):
        peak = measure_annotation_demo.peak_working_set_mib()
        self.assertGreater(peak, 0.0, "le pic lu sur le processus courant ne peut pas être nul")


class RunOnceTests(unittest.TestCase):
    def test_streams_are_restored_even_when_the_module_exits(self):
        import sys

        before = sys.stdout, sys.stderr, list(sys.argv)
        with patch.object(measure_annotation_demo, "runpy") as runpy:
            runpy.run_module.side_effect = SystemExit(3)
            result = measure_annotation_demo.run_once(["--hypothesis", "complet"])
        self.assertEqual((sys.stdout, sys.stderr, sys.argv), (*before[:2], before[2]))
        self.assertEqual(result["code"], 3)
        self.assertGreaterEqual(result["temps_ms"], 0.0)
        self.assertGreater(result["pic_mio"], 0.0)

    def test_output_is_captured_and_not_printed(self):
        def write_then_exit(*_args, **_kwargs):
            import sys

            sys.stdout.write("sortie du parcours")
            raise SystemExit(0)

        with patch.object(measure_annotation_demo, "runpy") as runpy:
            runpy.run_module.side_effect = write_then_exit
            with redirect_stdout(io.StringIO()) as visible:
                result = measure_annotation_demo.run_once([])
        self.assertEqual(result["sortie"], "sortie du parcours")
        self.assertEqual(visible.getvalue(), "")


class MeasureCaseTests(unittest.TestCase):
    def fake_run(self, measures):
        calls = []

        def run(command, **_kwargs):
            calls.append(command)
            payload = measures[len(calls) - 1]
            return type("Completed", (), {"stdout": json.dumps(payload)})()

        return run, calls

    def test_the_warm_up_run_is_executed_and_not_counted(self):
        measures = [
            {"temps_ms": 999.0, "pic_mio": 99.0, "code": 0, "sortie": "chauffe"},
            {"temps_ms": 21.0, "pic_mio": 19.2, "code": 0, "sortie": "mesure"},
            {"temps_ms": 23.0, "pic_mio": 19.4, "code": 0, "sortie": "mesure"},
        ]
        run, calls = self.fake_run(measures)
        with patch.object(measure_annotation_demo.subprocess, "run", run):
            result = measure_annotation_demo.measure_case("pah-piste", runs=2)
        self.assertEqual(len(calls), 3, "une chauffe puis deux exécutions mesurées")
        self.assertEqual((result["temps_min"], result["temps_max"]), (21.0, 23.0))
        self.assertEqual((result["pic_min"], result["pic_max"]), (19.2, 19.4))
        self.assertEqual(result["codes"], [0])
        self.assertIn("--cas", calls[0])

    def test_a_failing_run_keeps_its_code_visible(self):
        measures = [
            {"temps_ms": 1.0, "pic_mio": 1.0, "code": 0, "sortie": ""},
            {"temps_ms": 2.0, "pic_mio": 1.0, "code": 1, "sortie": ""},
        ]
        run, _calls = self.fake_run(measures)
        with patch.object(measure_annotation_demo.subprocess, "run", run):
            result = measure_annotation_demo.measure_case("hbs-piste", runs=1)
        self.assertEqual(result["codes"], [1])


class MainTests(unittest.TestCase):
    def test_table_covers_every_case(self):
        result = {
            "cas": "x", "temps_min": 1.0, "temps_max": 2.0,
            "pic_min": 3.0, "pic_max": 4.0, "codes": [0], "sortie": "",
        }
        with patch.object(measure_annotation_demo, "measure_case", return_value=result):
            with redirect_stdout(io.StringIO()) as stdout:
                measure_annotation_demo.main([])
        lines = stdout.getvalue().strip().splitlines()
        self.assertEqual(len(lines), 2 + len(measure_annotation_demo.CASES))
        self.assertTrue(all(line.startswith("|") for line in lines))

    def test_single_run_needs_a_case(self):
        with redirect_stderr(io.StringIO()) as message:
            with self.assertRaises(SystemExit):
                measure_annotation_demo.main(["--une-execution"])
        self.assertIn("--une-execution exige --cas", message.getvalue())


if __name__ == "__main__":
    unittest.main()
