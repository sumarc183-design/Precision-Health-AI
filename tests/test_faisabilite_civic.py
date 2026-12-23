import unittest
from pathlib import Path
from unittest.mock import patch

from src.faisabilite_civic import bilan, lire


def fiche(i, traitements=(1,), maladie=1, profil=1, mois=4, an=2025, nct=None):
    return {"id": i, "therapies": [{"id": t} for t in traitements],
            "molecularProfile": {"id": profil}, "disease": {"id": maladie},
            "source": {"id": 8, "publicationYear": an, "publicationMonth": mois,
                       "clinicalTrials": [{"nctId": nct}] if nct else []}}


class TestFaisabiliteCivic(unittest.TestCase):
    def test_coupure_et_dates_partielles(self):
        r = bilan([fiche(1, mois=3), fiche(2), fiche(3, mois=None),
                   fiche(4, an=None), fiche(5, an=2024, mois=None)])
        self.assertEqual((r["avant_ou_le_31_mars"], r["apres"], r["date_indeterminee"]),
                         (2, 1, 2))

    def test_meme_profil_meme_maladie_et_therapies_distinctes(self):
        lignes = [fiche(1), fiche(2), fiche(3, (2,), maladie=2),
                  fiche(4, (2,), profil=2), fiche(5, (2, 3))]
        self.assertEqual(bilan(lignes)["groupes_comparables_au_plus"], 0)
        r = bilan(lignes + [fiche(6, (2,))])
        self.assertEqual(r["groupes_comparables_au_plus"], 1)
        self.assertEqual(r["fiches_groupes_comparables"], 3)
        self.assertEqual(r["sources_groupes_comparables"], 1)
        self.assertEqual(r["nct_groupes_comparables"], 0)
        self.assertEqual(r["independance"], "données insuffisantes")

    def test_reprise_essai_et_absence_identifiant(self):
        r = bilan([fiche(1, mois=2, nct="X"), fiche(2, nct="X"), fiche(3)])
        self.assertEqual(r["fiches_simples_nct_anterieur"], 1)
        self.assertEqual(r["fiches_simples_sans_nct"], 1)

    def test_doublon(self):
        with self.assertRaises(ValueError):
            bilan([fiche(1), fiche(1)])

    def test_empreinte_avant_decodage(self):
        with patch.object(Path, "read_bytes", return_value=b"x"):
            with self.assertRaisesRegex(ValueError, "Empreinte"):
                lire(Path("fictif"))
