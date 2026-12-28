"""Définition unique du manifeste des quinze loci historiques.

Deux représentations de ce fichier ont circulé. Les octets du dépôt utilisent LF,
conformément à `.gitattributes`. Une copie de travail en CRLF a existé sur le poste
de développement jusqu'au 26 décembre 2026. Les deux sont identiques après
conversion des seules fins de ligne, ce qui a été vérifié ligne à ligne.
Le contrat applicatif porte sur les octets LF du dépôt, les seuls qu'un clone neuf
ou une archive produit. Voir docs/FINS-DE-LIGNE.md.
"""

from hashlib import sha256
from pathlib import Path

NOM = "locus-non-prepare.json"
CHEMIN = Path(__file__).resolve().parents[1] / "docs" / "sources" / NOM

# Octets LF du dépôt : contrat vérifié par le programme.
SHA256 = "9eb8a1a05c6ace95781a93a1c38d2eccdeb812405252860be6615a020778b1ef"

# Copie de travail historique en CRLF, conservée comme preuve d'origine.
# Cette valeur n'est jamais acceptée par une vérification d'intégrité.
SHA256_CRLF_HISTORIQUE = (
    "fe7508daf9deed3c3852ee3fd153e2c6e67f0b8caca9005f68b78a6688e98bbc"
)

# Nombre de loci attendus dans le manifeste.
LOCI_ATTENDUS = 15


def octets(chemin=None):
    """Octets du manifeste après vérification de l'empreinte LF du dépôt."""
    raw = (chemin or CHEMIN).read_bytes()
    if sha256(raw).hexdigest() != SHA256:
        raise ValueError("Le manifeste des contrôles historiques a changé.")
    return raw
