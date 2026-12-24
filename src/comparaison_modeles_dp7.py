"""Comparaison exploratoire par groupes de mesure sur DP7 uniquement."""

import hashlib
import json
from pathlib import Path

import numpy as np

from src import validation_interne_dp7 as base
from src.reponse_lignees import missing

PLAN = "docs/plans/COMPARAISON-MODELES-DP7.md"
SHA = "97a05dfde522f4b92c99b0db598ab1d310bda598e9e9ffd2f04c0b9bb5409c18"
TEMOINS = dict(zip(base.BRAS, (0.4952441662, 0.4539488556, 0.6077233766)))


def gaussien(g, c, diagonale):
    d = np.maximum(0, g.diagonal()[:, None] + g.diagonal() - 2 * g)
    echelle = np.median(d[np.triu_indices(len(g), 1)])
    if not echelle > 0:
        raise ValueError("Échelle gaussienne indéfinie.")
    dz = np.maximum(0, diagonale[:, None] + g.diagonal() - 2 * c)
    k = np.exp(-d / echelle)
    moyenne = k.mean(axis=0)

    def centrer(m):
        return m - moyenne - m.mean(axis=1, keepdims=True) + moyenne.mean()

    return centrer(k), centrer(np.exp(-dz / echelle))


def corrections(x, z, y, groupes, pli):
    a, b = base.standardiser(x, z)
    p = a.shape[1]
    g, c = a @ a.T / p, b @ a.T / p
    k, h = gaussien(g, c, (b ** 2).sum(axis=1) / p)
    identite = np.eye(len(a))
    poids = np.linalg.solve(g + 10 * identite, c.T).T
    valeurs, u = np.linalg.eigh(g)
    indices = np.flatnonzero(valeurs > valeurs[-1] * len(g) * np.finfo(float).eps)[-16:]
    axes = u[:, indices]
    poids_acp = ((c @ axes) / (valeurs[indices] + 10)) @ axes.T

    # Les sorties entièrement absentes sont aussi absentes de l'évaluation.
    med = np.zeros(y.shape[1])
    ok = np.isfinite(y).any(axis=0)
    med[ok] = np.nanmedian(y[:, ok], axis=0)
    residus = np.where(np.isfinite(y), y - med, 0)
    corriges = residus.copy()
    rng = np.random.default_rng(2412 + pli)
    permutation = np.arange(len(a))
    for groupe in np.unique(groupes):
        lignes = np.flatnonzero(groupes == groupe)
        n = np.isfinite(y[lignes]).sum(axis=0)
        decalage = residus[lignes].sum(axis=0) / np.maximum(n, 1)
        corriges[lignes] = np.where(np.isfinite(y[lignes]), residus[lignes] - decalage, 0)
        permutation[lignes] = rng.permutation(lignes)

    return {
        "mediane": np.broadcast_to(med, (len(z), len(med))),
        "forte": med + poids @ residus,
        "acp": med + poids_acp @ residus,
        "gaussien": med + np.linalg.solve(k + identite, h.T).T @ residus,
        "groupes": med + poids @ corriges,
        # Permuter les colonnes des poids revient à permuter les profils.
        "permutation": med + poids[:, permutation] @ residus,
    }


def comparer(x, y, groupes):
    groupes = np.asarray(groupes)
    if (len(x) != len(y) or groupes.shape != (len(x),) or len(np.unique(groupes)) < 2
            or not np.isfinite(x).all() or np.isinf(y).any()):
        return missing("entrées invalides")
    couverture = np.isfinite(y).sum(axis=1)
    if not couverture.all():
        return missing("origine sans cible")
    scores, details = {}, []
    for i, groupe in enumerate(np.unique(groupes)):
        test = groupes == groupe
        train = ~test
        cible = y[test]
        requis = np.isfinite(cible)
        if (requis.any(axis=0) & ~np.isfinite(y[train]).any(axis=0)).any():
            return missing("sortie sans apprentissage")
        if train.sum() < 2:
            return missing("moins de deux profils d'apprentissage")
        temoins, _ = base.predire(y[train], base.poids(x[train], x[test]))
        predictions = dict(zip(base.BRAS, temoins))
        predictions.update(corrections(x[train], x[test], y[train], groupes[train], i))
        detail = dict(pli=i + 1, origines=int(test.sum()), couples=int(requis.sum()))
        for nom, pred in predictions.items():
            if not np.isfinite(pred).all():
                return missing("prédiction non finie")
            ecart = np.where(requis, pred - cible, 0)
            erreurs = np.abs(ecart).sum(axis=1) / couverture[test]
            scores.setdefault(nom, np.empty(len(y)))[test] = erreurs
            if nom == "forte":
                detail.update(mae=float(erreurs.mean()),
                              biais=float((ecart.sum(axis=1) / couverture[test]).mean()))
        detail["delta"] = float((scores["forte"][test] - scores["mediane"][test]).mean())
        details.append(detail)

    bilan = {}
    for nom, valeurs in scores.items():
        delta = valeurs - scores["mediane"]
        retraits = [float(delta[groupes != g].mean()) for g in np.unique(groupes)]
        bilan[nom] = dict(mae=float(valeurs.mean()), delta_mediane=float(delta.mean()),
                          delta_moyenne=float((valeurs - scores["moyenne"]).mean()),
                          ameliores=sum(int(delta[groupes == g].mean() < 0)
                                        for g in np.unique(groupes)),
                          retraits=[min(retraits), max(retraits)])
    forte = bilan["forte"]
    piste = (forte["retraits"][1] < 0 and forte["delta_mediane"] < 0
             and forte["delta_moyenne"] < 0 and forte["mae"] < bilan["permutation"]["mae"])
    return dict(statut="développement DP7", piste=piste, bilan=bilan, plis=details)


def execution(data):
    if not base.autorise(PLAN, SHA):
        return missing("plan absent ou modifié")
    entrees = base.charger_dp7(data)
    if isinstance(entrees, dict):
        return entrees
    x, y, groupes, _ = entrees
    resultat = comparer(x, base.medianes(y), groupes)
    if "bilan" in resultat and any(abs(resultat["bilan"][b]["mae"] - valeur) > 1e-8
                                  for b, valeur in TEMOINS.items()):
        resultat.update(statut="interprétation suspendue", piste=None)
    return resultat


if __name__ == "__main__":
    data = base.RACINE / "data"
    sortie = data / "controle-depmap" / "comparaison-modeles-dp7.json"
    if sortie.exists():
        raise SystemExit("Rapport déjà présent.")
    try:
        rapport = execution(data)
    except FileNotFoundError:
        rapport = missing("source absente")
    if "bilan" in rapport:
        rapport.update(plan=SHA, revision=base.revision(), numpy=np.__version__,
                       code={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in (Path(__file__), Path(base.__file__))})
        with sortie.open("x", encoding="utf8") as f:
            f.write(json.dumps(rapport, ensure_ascii=False, allow_nan=False, indent=2))
    print(json.dumps(rapport, ensure_ascii=False, allow_nan=False))
