"""Classement des maladies candidates par les moteurs 1 et 2, et sa mesure.

Applique docs/plans/PROTOCOLE-MOTEURS-1-2-CLASSEMENT.md. Le protocole part d'un
constat : la chaîne ne range rien par elle-même, puisqu'elle restitue les
premières associations d'Open Targets dans l'ordre d'Open Targets. Ce module
construit les quatre bras comparés et la mesure principale, pour que le gain —
s'il existe — soit mesurable.

Les quatre bras rangent exactement les mêmes candidates :

- `P` plancher : ordre arbitraire reproductible, ce qu'obtient un classement sans
  information ;
- `A` moteur 1 seul : les maladies que ClinVar nomme pour **ce variant** d'abord,
  le reste dans l'ordre du plancher, le moteur 1 n'ayant aucun avis dessus ;
- `B` moteur 2 seul : l'ordre d'Open Targets, qui est aussi l'outil existant tel
  qu'on s'en sert aujourd'hui ;
- `C` moteurs 1 et 2 : les maladies nommées par ClinVar d'abord, l'ordre d'Open
  Targets conservé à l'intérieur de chaque groupe.

Aucun poids n'est ajustable : un seul paramètre libre serait un réglage, et un
réglage sur le jeu d'évaluation annulerait la mesure.

Ce module ne contient que des fonctions pures. Il ne lit aucun fichier et
n'interroge aucune interface.

Recherche seulement : aucune sortie de ce module n'est une prescription, une dose
ou un diagnostic.
"""

from __future__ import annotations

import random
import re
from collections.abc import Mapping, Sequence

#: Longueur de la liste candidate, fixée par le protocole avant tout calcul.
CANDIDATES = 20

#: Graine du bras plancher et des départages, fixée pour tout le projet.
SEED = 42

#: Préfixes d'identifiants que les deux sources partagent.
SHARED_PREFIXES = ("MONDO", "EFO", "HP", "ORPHA", "DOID")


class InsufficientData(ValueError):
    """Lacune de preuve : il manque de quoi ranger, et on s'abstient de le faire."""


def normalise_identifier(identifier: str) -> str:
    """Identifiant d'ontologie sous une forme unique, `MONDO:0012866`.

    Open Targets écrit `MONDO_0012866`, ClinVar écrit `MONDO:0020989`. Sans cette
    normalisation, deux fois la même maladie ne s'apparie pas.
    """
    if not isinstance(identifier, str) or not identifier.strip():
        raise InsufficientData("identifiant de maladie absent.")
    text = identifier.strip().upper()
    if ":" not in text:
        text = text.replace("_", ":", 1)
    if not re.fullmatch(r"[A-Z][A-Z0-9.-]*:[A-Z0-9][A-Z0-9._-]*", text):
        raise InsufficientData(f"identifiant de maladie non reconnu : {identifier!r}.")
    return text


def clinvar_conditions(record: Mapping) -> list[str]:
    """Maladies que ClinVar nomme pour ce variant, en identifiants normalisés.

    Seule la classification germinale est lue : c'est elle que le moteur 1 utilise
    pour décider d'entrer ou de s'abstenir. Les identifiants d'une autre ontologie
    que celles partagées avec Open Targets sont ignorés, faute de pouvoir les
    apparier ; un appariement par nom serait une heuristique, et une heuristique
    est un réglage déguisé.
    """
    classification = record.get("germline_classification") if isinstance(record, Mapping) else None
    traits = classification.get("trait_set") if isinstance(classification, Mapping) else None
    if not isinstance(traits, list):
        raise InsufficientData("ClinVar ne déclare aucune classification germinale.")
    found: list[str] = []
    for trait in traits:
        if not isinstance(trait, Mapping):
            raise InsufficientData("Condition ClinVar illisible.")
        refs = trait.get("trait_xrefs", [])
        if not isinstance(refs, list):
            raise InsufficientData("Références ClinVar illisibles.")
        for xref in refs:
            if not isinstance(xref, Mapping):
                raise InsufficientData("Référence ClinVar illisible.")
            source = str((xref or {}).get("db_source") or "").upper()
            if source not in SHARED_PREFIXES:
                continue
            # ClinVar écrit tantôt « MONDO:0020989 », tantôt « mondo_0020989 »,
            # tantôt « 0020989 » : le séparateur est donc unifié AVANT de
            # regarder le préfixe. Le tester sur la forme brute laissait passer
            # la forme en souligné et produisait « MONDO:MONDO:0020989 », qui ne
            # s'apparie jamais — le bras C aurait paru inerte partout.
            raw = xref.get("db_id")
            if not isinstance(raw, str):
                raise InsufficientData("Identifiant ClinVar illisible.")
            raw = raw.strip().upper()
            if ":" not in raw and "_" not in raw:
                raw = f"{source}:{raw}"
            normalised = normalise_identifier(raw)
            if not normalised.startswith(f"{source}:"):
                raise InsufficientData("Préfixe ClinVar incohérent.")
            if normalised not in found:
                found.append(normalised)
    return found


def candidate_diseases(platform: Mapping, limit: int = CANDIDATES) -> list[str]:
    """Maladies candidates, dans l'ordre où Open Targets les rend.

    L'ordre reçu est l'ordre du score d'Open Targets, décroissant. Il est conservé
    tel quel : c'est le bras B, et le réordonner ici le fausserait.
    """
    if limit < 1:
        raise ValueError("La liste candidate compte au moins une maladie.")
    associations = ((platform or {}).get("data") or {}).get("target") or {}
    rows = (associations.get("associatedDiseases") or {}).get("rows")
    if not rows:
        raise InsufficientData("Open Targets ne rend aucune association.")
    ordered: list[str] = []
    for row in rows[:limit]:
        disease = (row or {}).get("disease") or {}
        identifier = normalise_identifier(disease.get("id"))
        if identifier not in ordered:
            ordered.append(identifier)
    return ordered


def _floor_order(candidates: Sequence[str], seed: int = SEED) -> list[str]:
    """Ordre arbitraire mais reproductible, indépendant de toute source."""
    shuffled = sorted(candidates)
    random.Random(seed).shuffle(shuffled)
    return shuffled


def rank_floor(candidates: Sequence[str], seed: int = SEED) -> list[str]:
    """Bras P : aucun signal. Sert de plancher, jamais de référence."""
    return _floor_order(candidates, seed)


def rank_engine_2(candidates: Sequence[str]) -> list[str]:
    """Bras B : l'ordre d'Open Targets, inchangé."""
    return list(candidates)


def rank_engine_1(
    candidates: Sequence[str], conditions: Sequence[str], seed: int = SEED
) -> list[str]:
    """Bras A : ce que ClinVar nomme d'abord, le reste sans avis.

    Le reste est rangé selon le plancher, et non selon Open Targets : emprunter
    l'ordre d'Open Targets ferait entrer le moteur 2 dans le bras censé mesurer le
    moteur 1 seul.
    """
    named = [c for c in conditions if c in set(candidates)]
    rest = [c for c in _floor_order(candidates, seed) if c not in set(named)]
    return named + rest


def rank_combined(candidates: Sequence[str], conditions: Sequence[str]) -> list[str]:
    """Bras C : ClinVar devant, l'ordre d'Open Targets conservé dans chaque groupe."""
    named_set = set(conditions)
    named = [c for c in candidates if c in named_set]
    rest = [c for c in candidates if c not in named_set]
    return named + rest


def combination_is_inert(candidates: Sequence[str], conditions: Sequence[str]) -> bool:
    """Vrai quand le bras C ne peut pas différer du bras B.

    Le protocole demande de compter ces cas à part : une part élevée signifie que
    l'association n'a pas lieu, et le gain doit alors être lu en regard d'elle.
    """
    return rank_combined(candidates, conditions) == rank_engine_2(candidates)


def reciprocal_rank(ranking: Sequence[str], truth: str) -> float:
    """Rang réciproque de la maladie établie, 0 si elle est absente du classement."""
    normalised = normalise_identifier(truth)
    for position, identifier in enumerate(ranking, start=1):
        if identifier == normalised:
            return 1.0 / position
    return 0.0


def mean_reciprocal_rank(rankings: Sequence[Sequence[str]], truths: Sequence[str]) -> float:
    """Mesure principale : moyenne des rangs réciproques sur les cas du jeu."""
    if len(rankings) != len(truths):
        raise ValueError("Un classement par cas, et une vérité par cas.")
    if not rankings:
        raise InsufficientData("Aucun cas à mesurer.")
    return sum(reciprocal_rank(r, t) for r, t in zip(rankings, truths)) / len(rankings)


#: Nombre de rééchantillonnages, fixé par la section 5 du protocole.
RESAMPLES = 10_000


def _resampled_means(
    values: Sequence[float], draws: int, seed: int
) -> list[float]:
    """Moyennes des rééchantillonnages, tirés avec remise sur les mêmes rangs.

    Les rangs tirés sont rendus à l'appelant par la graine seule : deux appels
    avec la même graine et le même effectif tirent les mêmes rangs. C'est ce qui
    rend l'appariement possible — comparer deux bras exige de les rééchantillonner
    **ensemble**, pas chacun de son côté.
    """
    count = len(values)
    draw = random.Random(seed)
    means = []
    for _ in range(draws):
        total = 0.0
        for _ in range(count):
            total += values[draw.randrange(count)]
        means.append(total / count)
    return means


def bootstrap_interval(
    values: Sequence[float], draws: int = RESAMPLES, seed: int = SEED
) -> tuple[float, float]:
    """Intervalle de confiance à 95 % par rééchantillonnage, bornes aux centiles.

    Un seul cas ne donne pas d'intervalle : il donne un point répété dix mille
    fois. C'est refusé plutôt que rendu, parce qu'un intervalle de largeur nulle
    se lit comme une certitude.
    """
    if len(values) < 2:
        raise InsufficientData("Un intervalle demande au moins deux cas.")
    means = sorted(_resampled_means(values, draws, seed))
    low = means[int(0.025 * (len(means) - 1))]
    high = means[int(0.975 * (len(means) - 1))]
    return (low, high)


def paired_difference(
    first: Sequence[float],
    second: Sequence[float],
    draws: int = RESAMPLES,
    seed: int = SEED,
) -> dict[str, float]:
    """Différence entre deux bras sur les **mêmes** cas, et son intervalle.

    L'appariement est la seule façon honnête de comparer deux bras ici : ils
    rangent les mêmes candidates sur les mêmes cas, et leurs écarts sont donc
    fortement liés. Les rééchantillonner séparément gonflerait l'intervalle et
    masquerait un gain réel — ou en laisserait passer un faux.

    La différence est calculée cas par cas **avant** la moyenne, ce qui n'est pas
    équivalent à soustraire deux moyennes rééchantillonnées indépendamment.
    """
    if len(first) != len(second):
        raise InsufficientData("Une comparaison appariée demande le même nombre de cas.")
    differences = [a - b for a, b in zip(first, second)]
    low, high = bootstrap_interval(differences, draws=draws, seed=seed)
    return {
        "difference": sum(differences) / len(differences),
        "borne_basse": low,
        "borne_haute": high,
    }
