"""Disponibilité et comparabilité des profils ARN de REP1M sur métadonnées."""

import csv
import hashlib
import io
import json
from collections import Counter

from src import listes_prism as listes
from src.faisabilite_prism_24q2 import ROOT, charger, partage, verifier_mesures
from src.origines_prism import relations, table
from src.reponse_lignees import missing
from src.separation_prism import composantes


ORIENTATION = {"True": "oriente", "False": "non_oriente"}


def _orientation(fiche):
    return ORIENTATION.get(fiche["Stranded"], "orientation_inconnue")


def historique_arn(lignes, profils):
    metadata = listes.uniques(profils, "ProfileID")
    lignes_par_profil = listes.uniques(lignes, "profil")
    compte = Counter()
    for pid, ligne in lignes_par_profil.items():
        fiche = metadata.get(pid)
        if (not fiche or fiche["Datatype"] != "rna" or fiche["ModelID"] != ligne["modele"]
                or fiche["ModelCondition"] != ligne["condition"]):
            raise ValueError("profil historique discordant")
        compte[_orientation(fiche)] += 1
    return {k: compte[k] for k in ("oriente", "non_oriente", "orientation_inconnue")}


def bilan(lignes, dp7, dp8, liens, index, correspondances, profils):
    """Compter les familles sans arbitrer entre plusieurs profils possibles."""
    base = partage(lignes, dp7, dp8, liens, index, set(correspondances))
    if dp7 & dp8:
        raise ValueError("historique non disjoint")
    metadata = listes.uniques(profils, "ProfileID")
    affectations = {}
    occurrences = Counter()
    for r in lignes:
        if r["screen"] == "REP1M" and r["pool_id"] != "CTLBC":
            m = r["depmap_id"]
            occurrences[m] += 1
            affectations[m] = (r["culture"], r["pool_id"])
    groupes = {lot: Counter() for lot in ("PR500A", "PR500B")}
    pools = {lot: Counter() for lot in groupes}
    strates = {lot: Counter() for lot in groupes}
    for famille in composantes(affectations.keys() | dp7 | dp8, liens):
        membres = famille & affectations.keys()
        if (not membres or famille & dp8
                or any(occurrences[m] != 1 or len(index.get(m, ())) != 1 for m in membres)):
            continue
        lots = {affectations[m][0] for m in membres}
        if len(lots) != 1:
            continue
        lot = next(iter(lots))
        if lot == "PR500B" and famille & dp7:
            continue
        candidats = membres & correspondances.keys()
        c = groupes[lot]
        if not candidats:
            c["sans_profil"] += 1
            continue
        c["avec_profil"] += 1
        c["lien_dp7"] += bool(famille & dp7)
        if len(candidats) > 1:
            c["plusieurs_profils"] += 1
            continue
        m = next(iter(candidats))
        pid, condition = correspondances[m]
        fiche = metadata.get(pid)
        if (not fiche or fiche["ModelID"] != m or not condition
                or fiche["ModelCondition"] != condition or fiche["Datatype"] != "rna"):
            raise ValueError("métadonnées ARN discordantes")
        c["profil_unique"] += 1
        c["unique_hors_dp7"] += not bool(famille & dp7)
        c["produit_absent"] += not fiche["Product"].strip()
        c[_orientation(fiche)] += 1
        pool = affectations[m][1]
        pools[lot][pool] += 1
        if fiche["Stranded"] in ORIENTATION:
            strates[lot][pool, fiche["Stranded"]] += 1

    resultat = {}
    for lot, c in groupes.items():
        if c["avec_profil"] != base["plafond_" + lot[-1].lower()]:
            raise ValueError("effectifs incompatibles avec le contrôle de séparation")
        tailles = pools[lot].values()
        appariables = sum(n for n in strates[lot].values() if n > 1)
        resultat[lot] = {k: c[k] for k in (
            "sans_profil", "avec_profil", "lien_dp7", "plusieurs_profils", "profil_unique",
            "unique_hors_dp7", "produit_absent", "oriente", "non_oriente", "orientation_inconnue")}
        resultat[lot].update(avec_pair=appariables, sans_pair=c["profil_unique"] - appariables,
                             groupes=len(tailles), minimum=min(tailles, default=0),
                             maximum=max(tailles, default=0))
    return dict(lots=resultat, familles_communes_exclues=base["familles_communes"],
                profils_numeriques_verifies=False, passage_autorise=False)


def audit(data):
    dp = data / "controle-depmap"
    meta = data / "controle-prism" / "24q2"

    def historique(lot):
        brut = (dp / f"liste-{lot}.json").read_bytes()
        if hashlib.sha256(brut).hexdigest() != listes.LISTES[lot]:
            raise ValueError("liste historique modifiée")
        rows = json.loads(brut)["lignes"]
        return {m for r in rows for m in r["origine"]}, rows

    lignes = list(csv.DictReader(io.StringIO(charger(meta / "46630978.csv"))))
    mesures = verifier_mesures(csv.DictReader(io.StringIO(charger(meta / "46631146.csv"))))
    liens, index = relations(table(dp, "liens.tsv"))
    profils = list(table(dp, "OmicsProfiles.csv"))
    eligibles = listes.correspondances(
        {r["depmap_id"] for r in lignes if r["screen"] == "REP1M"},
        list(table(dp, "OmicsDefaultModelProfiles.csv")), profils,
        listes.charger(dp, "ModelCondition.csv"),
        listes.charger(dp, "OmicsDefaultModelConditionProfiles.csv"))
    dp7, historique_dp7 = historique("DP7")
    dp8, _ = historique("DP8")
    resultat = bilan(lignes, dp7, dp8, liens, index, eligibles, profils)
    resultat["dp7"] = historique_arn(historique_dp7, profils)
    resultat["plaques_communes"] = mesures["plaques_communes"]
    return resultat


if __name__ == "__main__":
    try:
        sortie = audit(ROOT / "data")
    except (FileNotFoundError, ValueError, KeyError) as exc:
        sortie = missing(str(exc))
    print(json.dumps(sortie, ensure_ascii=False))
