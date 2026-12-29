"""Métadonnées fictives, sans accès aux mesures."""

import hashlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src import faisabilite_prism_24q2 as audit


def ligne(i, culture="A"):
    return dict(screen="REP1M", culture="PR500" + culture, row_id=str(i) + culture,
                pool_id=culture, depmap_id=f"ACH-{i:06d}")


def mesure(culture, sortie="BRD-X-2"):
    return dict(screen="REP1M", culture="PR500" + culture, profile_id=culture,
                prism_replicate=culture, compound_plate="P", perturbation_type="trt_cp", broad_id=sortie)


class Faisabilite(unittest.TestCase):
    def test_matrice_refusee_avant_acces_disque(self):
        with patch.object(Path, "read_bytes") as lecture:
            with self.assertRaisesRegex(ValueError, "métadonnées"):
                audit.charger(Path("46631125.csv"))
            lecture.assert_not_called()

    def test_empreinte_avant_decodage(self):
        with TemporaryDirectory() as dossier:
            f = Path(dossier) / "46630978.csv"
            registre = f.with_suffix(".md")
            registre.write_text(f"`46630978.csv` | `{hashlib.sha256(b'ok').hexdigest()}`")
            with patch.object(audit, "REGISTRE", registre):
                f.write_bytes(b"ok")
                self.assertEqual(audit.charger(f), "ok")
                f.write_bytes(b"\xff")
                with self.assertRaisesRegex(ValueError, "Empreinte"):
                    audit.charger(f)

    def test_pas_de_transfert_par_prefixe_ou_bloc_historique(self):
        catalogue = [dict(screen=s, IDs=f"BRD:BRD-X-{i}") for i, s in
                     enumerate(("REP.PRIMARY", "REP.1M", "REP.300"), 1)]
        mesures = [mesure("A"), dict(mesure("B", "BRD-X-3"), screen="REP300"),
                   dict(mesure("B", "BRD-X-1 - QC Failure"), screen="REP300")]
        bilan = audit.croiser({"BRD-X-1"}, catalogue, mesures)
        self.assertEqual(bilan["historiques"], 1)
        self.assertEqual(bilan["REP1M"]["communs"], 0)
        self.assertEqual(bilan["REP300"]["communs"], 0)
        self.assertEqual(bilan["REP300"]["exclus_qc"], 1)
        with self.assertRaises(ValueError):
            audit.croiser({"BRD-X-1"}, catalogue, mesures[1:])

    def test_collision_entre_series_avant_filtrage(self):
        lignes = [ligne(1), dict(ligne(2), screen="REP300")]
        profils = [mesure("A"), dict(mesure("B"), screen="REP300")]
        self.assertEqual(audit.verifier_axes(lignes, profils), {"row_id": 2, "profile_id": 2})
        for table, cle in ((lignes, "row_id"), (profils, "profile_id")):
            with self.subTest(cle=cle), patch.dict(table[1], {cle: table[0][cle]}):
                with self.assertRaises(ValueError):
                    audit.verifier_axes(lignes, profils)

    def test_meme_cible_sans_partage_de_mesure(self):
        a, b = mesure("A"), mesure("B")
        self.assertEqual(audit.verifier_mesures([a, b])["sorties_communes"], 1)
        self.assertEqual(audit.verifier_mesures([a, b])["plaques_communes"], 1)
        for cle, valeur in (("compound_plate", "NA"), ("profile_id", "A"), ("prism_replicate", "A"),
                            ("broad_id", "BRD-Y"), ("culture", "PR500C")):
            with self.subTest(cle=cle), self.assertRaises(ValueError):
                audit.verifier_mesures([a, {**b, cle: valeur}])

    def setUp(self):
        self.ids = [ligne(i)["depmap_id"] for i in range(10)]
        self.index = {m: [m] for m in self.ids}
        self.a, self.b = ligne(1), ligne(2, "B")

    def repartir(self, lignes, liens=()):
        return audit.partage(lignes, {self.ids[1]}, {self.ids[9]}, liens,
                             self.index, set(self.ids))

    def test_historique_autorise_seulement_en_apprentissage(self):
        bilan = self.repartir([self.a, self.b])
        self.assertEqual(bilan["plafond_a"], 1)
        self.assertEqual(bilan["plafond_b"], 1)
        bilan = self.repartir([ligne(0), ligne(1, "B")])
        self.assertEqual(bilan["plafond_b"], 0)

    def test_origines_et_temoins(self):
        m = self.ids
        lignes = [self.a, self.b, ligne(3), ligne(4, "B"), ligne(5), ligne(6, "B"), ligne(0),
                  ligne(7, "B"), ligne(8, "B"), dict(ligne(8, "B"), row_id="autre")]
        lignes.extend(dict(ligne(10, c), pool_id="CTLBC", depmap_id="prism invariant 1")
                      for c in "AB")
        del self.index[m[7]]
        liens = [(m[3], "hors"), ("hors", m[4]), (m[5], m[9]), (m[6], m[1])]
        bilan = self.repartir(lignes, liens)
        self.assertEqual(bilan["plafond_a"], 1)
        self.assertEqual(bilan["plafond_b"], 1)
        self.assertEqual(bilan["controles_communs"], 1)
        self.assertEqual(bilan["familles_communes"], 2)
        self.assertEqual(bilan["familles_ambigues"], 1)

    def test_rejet_des_groupes_et_identifiants_ambigus(self):
        for cle, valeur in (("row_id", "1A"), ("pool_id", "A"), ("pool_id", "CTLBC"),
                            ("depmap_id", "inconnu"), ("pool_id", "NA")):
            with self.subTest(cle=cle), self.assertRaises(ValueError):
                self.repartir([self.a, {**self.b, cle: valeur}])

    def test_parent_indirect_et_absence_de_profil(self):
        m = self.ids
        bilan = audit.compter_origines(
            [self.a, self.b, dict(ligne(3), screen="REP300"), ligne(4)],
            {m[1]}, [(m[1], "hors"), ("hors", m[2])], self.index, {m[3]})
        self.assertEqual(bilan["directs"], 1)
        self.assertEqual(bilan["indirects"], 1)
        self.assertEqual(bilan["familles_distinctes"], 2)
        self.assertEqual(bilan["familles_avec_profil"], 1)
