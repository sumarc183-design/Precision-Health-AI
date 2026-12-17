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
    text = identifier.strip().replace("_", ":").upper()
    prefix, separator, suffix = text.partition(":")
    if not separator or not suffix:
        raise InsufficientData(f"identifiant de maladie non reconnu : {identifier!r}.")
    return f"{prefix}:{suffix}"


def clinvar_conditions(record: Mapping) -> list[str]:
    """Maladies que ClinVar nomme pour ce variant, en identifiants normalisés.

    Seule la classification germinale est lue : c'est elle que le moteur 1 utilise
    pour décider d'entrer ou de s'abstenir. Les identifiants d'une autre ontologie
    que celles partagées avec Open Targets sont ignorés, faute de pouvoir les
    apparier ; un appariement par nom serait une heuristique, et une heuristique
    est un réglage déguisé.
    """
    traits = ((record or {}).get("germline_classification") or {}).get("trait_set")
    if traits is None:
        raise InsufficientData("ClinVar ne déclare aucune classification germinale.")
    found: list[str] = []
    for trait in traits:
        for xref in (trait or {}).get("trait_xrefs") or []:
            source = str((xref or {}).get("db_source") or "").upper()
            if source not in SHARED_PREFIXES:
                continue
            # ClinVar écrit tantôt « MONDO:0020989 », tantôt « mondo_0020989 »,
            # tantôt « 0020989 » : le séparateur est donc unifié AVANT de
            # regarder le préfixe. Le tester sur la forme brute laissait passer
            # la forme en souligné et produisait « MONDO:MONDO:0020989 », qui ne
            # s'apparie jamais — le bras C aurait paru inerte partout.
            raw = str((xref or {}).get("db_id") or "").strip().replace("_", ":").upper()
            identifier = raw if raw.startswith(f"{source}:") else f"{source}:{raw}"
            try:
                normalised = normalise_identifier(identifier)
            except InsufficientData:
                continue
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
    shuffled = list(candidates)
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
