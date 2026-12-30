"""Mesure le temps et le pic de mémoire des parcours des moteurs 1 et 2.

Chaque cas tourne dans son propre processus : le pic de mémoire résidente est
cumulatif sur la vie d'un processus, donc mesurer plusieurs cas dans le même
processus attribuerait au second le pic du premier. Une exécution de chauffe
précède les exécutions mesurées, les premières lectures de fichier étant
sensiblement plus lentes. Les requêtes réseau ne font pas partie de la mesure :
les parcours lisent les réponses archivées sous `data/`.
"""

import argparse
import ctypes
import ctypes.wintypes as wintypes
import io
import json
import runpy
import subprocess
import sys
import time

MODULE = "src.check_annotation_demo"
CASES: dict[str, list[str]] = {
    "hbs-piste": ["--hypothesis", "complet"],
    "hbs-manquant": ["--hypothesis", "incomplet"],
    "hbs-observation": ["--hypothesis", "complet", "--include-synthetic-lab"],
    "hbs-liaison": ["--synthetic"],
    "hbs-preuves": [],
    "pah-piste": ["--pah", "--hypothesis", "complet"],
    "pah-manquant": ["--pah", "--hypothesis", "incomplet"],
    "pah-preuves": ["--pah-evidence"],
}


class MemoryCounters(ctypes.Structure):
    """PROCESS_MEMORY_COUNTERS, tel que psapi le renseigne."""

    _fields_ = [
        ("cb", wintypes.DWORD),
        ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


def peak_working_set_mib() -> float:
    """Pic de mémoire résidente du processus courant, en Mio.

    Lu sur le processus lui-même : après sa fin, Windows ne rend plus la
    valeur, et un échantillonnage depuis l'extérieur manque les pics courts.
    """
    if sys.platform in ("linux", "darwin"):
        import resource

        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        # Linux fournit des Kio, macOS des octets.
        return peak / (1024 if sys.platform == "linux" else 1024 ** 2)
    if sys.platform != "win32":
        raise NotImplementedError("Mesure du pic indisponible sur ce système.")
    kernel32 = ctypes.WinDLL("kernel32")
    psapi = ctypes.WinDLL("psapi")
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    psapi.GetProcessMemoryInfo.argtypes = [
        wintypes.HANDLE, ctypes.POINTER(MemoryCounters), wintypes.DWORD
    ]
    psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    counters = MemoryCounters()
    counters.cb = ctypes.sizeof(MemoryCounters)
    if not psapi.GetProcessMemoryInfo(
        kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb
    ):
        raise OSError("GetProcessMemoryInfo a échoué.")
    return counters.PeakWorkingSetSize / (1024 * 1024)


def run_once(argv: list[str]) -> dict:
    """Exécute un parcours dans ce processus et rend sa mesure."""
    captured, errors = io.StringIO(), io.StringIO()
    original = sys.stdout, sys.stderr
    saved_argv = sys.argv
    sys.argv = [MODULE, *argv]
    code = 0
    start = time.perf_counter()
    try:
        sys.stdout, sys.stderr = captured, errors
        runpy.run_module(MODULE, run_name="__main__")
    except SystemExit as stop:
        code = stop.code or 0
    finally:
        elapsed = (time.perf_counter() - start) * 1000
        sys.stdout, sys.stderr = original
        sys.argv = saved_argv
    return {
        "temps_ms": round(elapsed, 1),
        "pic_mio": round(peak_working_set_mib(), 1),
        "code": code,
        "sortie": captured.getvalue().strip(),
    }


def measure_case(name: str, runs: int, python: str | None = None) -> dict:
    """Lance un cas dans des processus séparés, chauffe comprise."""
    executable = python or sys.executable
    measures = []
    for index in range(runs + 1):
        completed = subprocess.run(
            [executable, "-m", __spec__.name, "--cas", name, "--une-execution"],
            capture_output=True, text=True, check=True,
        )
        if index:
            measures.append(json.loads(completed.stdout))
    times = [measure["temps_ms"] for measure in measures]
    peaks = [measure["pic_mio"] for measure in measures]
    codes = {measure["code"] for measure in measures}
    return {
        "cas": name,
        "temps_min": min(times), "temps_max": max(times),
        "pic_min": min(peaks), "pic_max": max(peaks),
        "codes": sorted(codes),
        "sortie": measures[-1]["sortie"][:80],
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cas", choices=sorted(CASES), metavar="CAS",
                        help="Un cas parmi : " + ", ".join(sorted(CASES)))
    parser.add_argument("--une-execution", action="store_true",
                        help="Mesure une seule exécution, sans chauffe ni sous-processus.")
    parser.add_argument("--executions", type=int, default=3)
    args = parser.parse_args(argv)
    if args.une_execution:
        if not args.cas:
            parser.error("--une-execution exige --cas")
        print(json.dumps(run_once(CASES[args.cas]), ensure_ascii=False))
        return
    names = [args.cas] if args.cas else sorted(CASES)
    print("| Cas | Temps écoulé | Pic de mémoire | Code |")
    print("| --- | ---: | ---: | ---: |")
    for name in names:
        result = measure_case(name, args.executions)
        codes = ", ".join(str(code) for code in result["codes"])
        print(f"| {name} | {result['temps_min']} à {result['temps_max']} ms "
              f"| {result['pic_min']} à {result['pic_max']} Mio | {codes} |")


if __name__ == "__main__":
    main()
