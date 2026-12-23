import unittest

from src.controles_hts import MESURE, POSITIF, VEHICULE, centrer_hts, plan_hts


def exemple():
    return [dict(screen_id="HTS", detection_plate=p, compound_plate="S",
                 column_name=p + str(i), well=str(i), perturbation_type=role, broad_id="lot")
            for p in ("A", "B")
            for i, role in enumerate((VEHICULE, VEHICULE, POSITIF, MESURE))]


class TestControlesHTS(unittest.TestCase):
    def setUp(self):
        self.plan = plan_hts(exemple())
        self.ligne = dict(A0=1, A1=4, A2=100, A3=4, B0=4, B1=16, B2=10, B3=4)

    def test_mediane_des_logs_par_plaque(self):
        self.assertEqual(centrer_hts(self.plan, self.ligne)["valeurs"], {"A3": 1, "B3": -1})

    def test_aucun_transfert_entre_plaques_ni_positif_dans_le_fond(self):
        modifiee = dict(self.ligne, A0=16, B2=1000)
        self.assertEqual(centrer_hts(self.plan, modifiee)["valeurs"], {"A3": -1, "B3": -1})

    def test_autre_serie_ignoree(self):
        lignes = exemple()
        lignes.append(dict(lignes[0], screen_id="HTS002"))
        self.assertEqual(plan_hts(lignes), self.plan)

    def test_pas_de_secours_avec_un_autre_temoin(self):
        for valeur in (None, float("inf"), float("nan"), 0, -1, True):
            bilan = centrer_hts(self.plan, dict(self.ligne, A0=valeur))
            self.assertEqual(bilan["statut"], "données insuffisantes")
        for ligne in (dict(self.ligne, CONTROL=1), {"A0": 2}):
            self.assertEqual(centrer_hts(self.plan, ligne)["statut"], "données insuffisantes")

    def test_refus_plan_ambigu(self):
        lignes = exemple()
        for invalide in (lignes[2:], lignes + lignes[:1],
                         lignes[:-1] + [dict(lignes[-1], broad_id="autre")],
                         lignes[:-1] + [dict(lignes[-1], well="0")]):
            with self.assertRaises(ValueError):
                plan_hts(invalide)
