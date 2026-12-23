"""Contrôle du résultat agrégé et du coût du transfert sur les trois archives."""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = "3d70600793507c1da4a4afa4e5f31a8cdad52b1bc6d89a62521c899e6738b5af"


def digest(report):
    payload = json.dumps(report, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def peak_mib():
    if sys.platform == "win32":
        from src.measure_annotation_demo import peak_working_set_mib
        return peak_working_set_mib()
    if sys.platform in ("linux", "darwin"):
        import resource
        divisor = 1024 if sys.platform == "linux" else 1024 ** 2
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / divisor
    return None


def sample():
    start = time.process_time()
    from src.transfert_fonction import audit
    report = audit()
    cpu = time.process_time() - start
    if any(row["statut"] != "développement" for row in report.values()):
        return {"statut": "données insuffisantes"}
    return {"statut": "mesuré", "cpu_s": cpu, "pic_mio": peak_mib(), "sha256": digest(report)}


def run():
    start = time.perf_counter()
    output = subprocess.check_output(
        [sys.executable, "-B", "-X", "utf8", "-m", "src.profil_transfert", "--sample"],
        cwd=ROOT, timeout=120)
    duration = time.perf_counter() - start
    return {**json.loads(output), "duree_s": duration}


def profile():
    samples = []
    for _ in range(6):
        result = run()
        if result.get("statut") != "mesuré":
            return {"statut": "données insuffisantes"}
        if result["sha256"] != EXPECTED:
            raise ValueError("Résultats agrégés différents du relevé de développement")
        samples.append(result)
    rows = samples[1:]
    peaks = [row["pic_mio"] for row in rows]
    return {"statut": "conforme", "repetitions": len(rows),
            "duree_mediane_s": median(row["duree_s"] for row in rows),
            "cpu_median_s": median(row["cpu_s"] for row in rows),
            "pic_max_mio": max(peaks) if None not in peaks else None}


if __name__ == "__main__":
    result = sample() if sys.argv[1:] == ["--sample"] else profile()
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
