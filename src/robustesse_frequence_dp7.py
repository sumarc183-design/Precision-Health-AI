"""Bornes agrégées de précision à dix sur le seul lot de développement DP7."""

import json

import numpy as np

from src import apprentissage_top10_dp7 as apprentissage
from src import top10_dp7 as top
from src import validation_interne_dp7 as base
from src.reponse_lignees import missing

PLAN = "docs/plans/ROBUSTESSE-FREQUENCE-DP7.md"
SHA = "09e68b0c95e7dfba2de800dc47e41bc4185e491ec216e1a8ca029e81cbac5efe"
K, TOL = top.K, 1e-12


def enveloppe(y, freq, med):
    """Deux bornes par plafond, prédictions fixes et vérité commune."""
    obs = np.isfinite(y)
    diff = top.poids(freq) - top.poids(med)
    inconnus = np.sort(diff[~obs])
    limites = np.empty((K + 1, 2))
    valeurs, connus = y[obs], diff[obs]
    for plafond in range(K + 1):
        m = min(plafond, len(inconnus))
        fixe = top.poids(valeurs, K - m) @ connus
        limites[plafond] = (fixe + inconnus[:m].sum(), fixe + inconnus[::-1][:m].sum())
    limites[:, 0] = np.minimum.accumulate(limites[:, 0])
    limites[:, 1] = np.maximum.accumulate(limites[:, 1])
    return limites / K


def comparer(y, freq, med):
    if (y.ndim != 2 or not y.size or freq.shape != y.shape or med.shape != y.shape
            or np.isinf(y).any() or not np.isfinite(freq).all()
            or not np.isfinite(med).all()):
        return missing("panel ou scores incomplets")
    bornes, controles, precisions = [], [], []
    for cible, f, m in zip(y, freq, med, strict=True):
        obs = np.isfinite(cible)
        valeurs = cible[obs]
        if len(valeurs) <= K or valeurs.min() == valeurs.max():
            return missing("origine sans classement exploitable")
        verite = top.poids(valeurs)
        precisions.append([verite @ top.poids(p[obs]) / K for p in (f, m)])
        intervalle = enveloppe(cible, f, m)
        controle = top.sensibilite(cible, f, m)
        if not np.allclose(intervalle[-1], controle[2:], atol=TOL, rtol=0):
            return missing("bornes incompatibles")
        bornes.append(intervalle)
        controles.append(controle[:2])
    courbe = np.mean(bornes, axis=0)
    seuil = next((i for i, (bas, _) in enumerate(courbe) if bas <= TOL), None)
    return dict(statut="développement DP7", origines=len(y),
                precisions=np.mean(precisions, axis=0).tolist(),
                couvertures=np.mean(controles, axis=0).tolist(),
                intervalles=courbe.tolist(), premier_plafond_non_positif=seuil,
                robuste=bool(courbe[-1, 0] > TOL))


def execution(data):
    plans = ((PLAN, SHA), (apprentissage.PLAN, apprentissage.SHA), (top.PLAN, top.SHA))
    if not all(base.autorise(p, sha) for p, sha in plans):
        return missing("plan absent ou modifié")
    panel = top.app.panel_verifie(data)
    if isinstance(panel, dict):
        return panel
    y, temoins, groupes = panel
    obs = np.isfinite(y)
    if (obs.sum(axis=1) <= K).any() or np.isinf(y).any():
        return missing("observations insuffisantes")
    etiquettes = np.zeros_like(y, dtype=float)
    for i, masque in enumerate(obs):
        etiquettes[i, masque] = top.poids(y[i, masque])
    freq = np.full(y.shape, np.nan)
    for nom in np.unique(groupes):
        train = groupes != nom
        effectifs = obs[train].sum(axis=0)
        if not effectifs.all():
            return missing("sortie sans apprentissage")
        freq[~train] = -etiquettes[train].sum(axis=0) / effectifs
    bilan = comparer(y, freq, temoins["mediane"])
    attendus = [0.4050212852678774, 0.273943661971831]
    if "precisions" in bilan and not np.allclose(bilan["precisions"], attendus,
                                                  atol=1e-10, rtol=0):
        return missing("précisions historiques non reproduites")
    return bilan


def rapport(bilan, revision):
    titre = "# DP7 — fréquence contre médiane sur le panel complet"
    pied = (f"[Plan](plans/ROBUSTESSE-FREQUENCE-DP7.md) et "
            f"[code](../src/robustesse_frequence_dp7.py) publiés dans `{revision}` "
            "avant calcul. Aucune réponse réservée consultée.")
    if "intervalles" not in bilan:
        return f"{titre}\n\n**Données insuffisantes** — {bilan['motif']}.\n\n{pied}\n"
    def nombre(x):
        return f"{100*x:.3f}".replace(".", ",")
    bas, haut = bilan["intervalles"][-1]
    limite = bilan["premier_plafond_non_positif"]
    conclusion = ("La fréquence garde un avantage sous toutes les affectations étudiées."
                  if bilan["robuste"] else
                  "Les données ne démontrent pas un avantage robuste de la fréquence.")
    seuil = ("La borne basse reste positive pour les onze plafonds." if limite is None else
             f"Le premier plafond où la borne basse cesse d’être positive est **{limite}**.")
    f, m = map(nombre, bilan["couvertures"])
    pf, pm = map(nombre, bilan["precisions"])
    lignes = "\n".join(f"| {i} | {nombre(a)} | {nombre(b)} |"
                       for i, (a, b) in enumerate(bilan["intervalles"]))
    return f"""{titre}

**{conclusion}** Sans restriction sur les absences d’évaluation, l’écart
de précision à dix, fréquence moins médiane, est compris entre
**{nombre(bas)} et {nombre(haut)} points** sur {bilan['origines']} origines.
{seuil}

Les [précisions sur sorties observées](APPRENTISSAGE-TOP10-DP7.md) sont
reproduites à {pf} % et {pm} %. Sur le panel complet, {f} % des positions
retenues par la fréquence et {m} % de celles de la médiane sont observables.
Les deux listes sont fixées avant consultation du masque. Même au plafond
zéro, une prédiction sans observation garde sa place dans la liste.

Chaque plafond limite le nombre de réponses manquantes parmi les dix
vraies premières de chaque origine. Les deux règles partagent la même
vérité hypothétique. Les bornes sont en points de pourcentage.

| Plafond par origine | Borne basse | Borne haute |
|---:|---:|---:|
{lignes}

Les extrêmes ne donnent aucune probabilité. Les absences d’apprentissage
restent inchangées. Ce contrôle interne ne démontre ni personnalisation,
ni supériorité face à Open Targets, ni utilité thérapeutique.

{pied}
"""


if __name__ == "__main__":
    sortie = base.RACINE / "docs/ROBUSTESSE-FREQUENCE-DP7.md"
    if sortie.exists():
        raise SystemExit("Rapport déjà présent.")
    revision = base.revision()
    try:
        bilan = execution(base.RACINE / "data")
    except FileNotFoundError:
        bilan = missing("source absente")
    if not revision or revision != base.revision():
        raise SystemExit("Révision absente ou modifiée.")
    with sortie.open("x", encoding="utf8", newline="\n") as flux:
        flux.write(rapport(bilan, revision))
    print(json.dumps(bilan, ensure_ascii=False, allow_nan=False))
