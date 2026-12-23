import unittest
from pathlib import Path
from unittest.mock import patch

from src.origines_prism import audit, bilan, plaques, profils_rna, relations, tailles


def cellule(n, parent="", soeur=""):
    return dict(ac=f"CVCL_{n}", dr=f"DepMap; ACH-{n:06}", hi=parent, oi=soeur)


class TestOriginesPrism(unittest.TestCase):
    def setUp(self):
        self.lignes = [dict(row_name=str(n), depmap_id=f"ACH-{n:06}") for n in range(4)]
        self.modeles = {r["depmap_id"] for r in self.lignes}
        self.groupes = [dict(row_name=str(n), screen_id="HTS", passed_str_profiling="TRUE",
                             pool_id=str(n), detection_pool=str(n // 2)) for n in range(4)]
        self.cellules = [cellule(0), cellule(1, soeur="CVCL_2 ! autre"), cellule(2), cellule(3)]

    def calcul(self, rna):
        return bilan(self.modeles, rna, self.lignes, self.groupes, self.cellules)

    def test_controles_par_plaque_et_non_par_serie(self):
        lignes = [dict(screen_id="HTS", detection_plate="A", perturbation_type=t)
                  for t in ("experimental_treatment", "positive_control", "vehicle_control")]
        lignes.append(dict(lignes[0], detection_plate="B"))
        lignes.extend(dict(r, detection_plate="B", screen_id="autre") for r in lignes[:3])
        self.assertEqual(plaques(lignes), {"plaques": 2, "plaques_avec_controles": 1})

    def test_pont_entre_lots(self):
        rapport = self.calcul(self.modeles)
        self.assertEqual(rapport["groupes_origine"], 3)
        self.assertEqual(rapport["blocs_avec_pools"], [2, 1, 1])
        self.assertEqual(rapport["blocs_avec_detection"], [4])
        self.assertEqual(rapport["independance"], "données insuffisantes")

    def test_transitivite_via_parent_hors_panel(self):
        liens, _ = relations([cellule(0, "CVCL_9"), cellule(1, "CVCL_9"),
                              cellule(2, soeur="CVCL_1"), cellule(3)])
        self.assertEqual(tailles(self.modeles, liens), [3, 1])

    def test_ambiguite_et_absence(self):
        self.cellules.pop()
        self.cellules.append(dict(cellule(0), ac="CVCL_X"))
        rapport = self.calcul(self.modeles)
        self.assertEqual(rapport["accessions_multiples"], 1)
        self.assertEqual(rapport["sans_accession"], 1)
        self.assertEqual(rapport["rna_et_accession_unique"], 2)
        self.assertEqual(self.calcul(set())["statut"], "données insuffisantes")

    def test_lot_ambigu(self):
        self.groupes.append(dict(self.groupes[0], pool_id="autre"))
        with self.assertRaises(ValueError):
            self.calcul(self.modeles)

    def test_rna_uniquement_et_controle_du_modele(self):
        defaut = dict(ModelID="M", ProfileID="P", ProfileType="rna")
        profil = dict(ModelID="M", ProfileID="P", Datatype="rna")
        self.assertEqual(profils_rna([defaut, dict(defaut, ProfileType="dna")], [profil]), {"M"})
        for fiches in ([], [dict(profil, ModelID="N")], [profil, profil]):
            with self.assertRaises(ValueError):
                profils_rna([defaut], fiches)

    def test_refus_empreinte_et_abstention(self):
        with patch("src.origines_prism.lire", side_effect=FileNotFoundError):
            self.assertEqual(audit(Path("fictif"))["statut"], "données insuffisantes")
        with patch("src.origines_prism.lire", return_value=[]), \
                patch("src.origines_prism.par_serie", return_value={"HTS": set()}), \
                patch.object(Path, "read_bytes", return_value=b"alteration"):
            with self.assertRaisesRegex(ValueError, "Empreinte"):
                audit(Path("fictif"))
