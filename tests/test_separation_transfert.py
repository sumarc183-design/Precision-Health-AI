import unittest

from src.separation_transfert import compter, examiner


def cle(c):
    return c * 14 + "-AAAAAAAAAA-A"


class SeparationTransfertTests(unittest.TestCase):
    def test_pont_exterieur_ambigu_conserve(self):
        cles = {"x": {cle("A")}, "pont": {cle("B"), cle("A")}, "z": {cle("B")}}
        r = compter({"x"}, {"z"}, cles, set(), {"pont"})
        for lot in r.values():
            self.assertEqual(lot["partagees"], 1)
            self.assertEqual(lot["plafond"], 0)

    def test_meme_bloc_avec_suffixe_different(self):
        r = compter({"x"}, {"z"}, {"x": {cle("A")}, "z": {cle("A")[:-1] + "B"}}, [], set())
        self.assertEqual(r["rep1m"]["partagees"], 1)

    def test_chaque_entree_est_comptee_une_fois(self):
        cles = {k: {cle(k.upper())} for k in "abcdef"}
        r = compter(set("abc"), set("defg"), cles, [("d", "e"), ("b", "c")], {"f"})
        self.assertEqual(sum(r["dp7"].values()), 3)
        self.assertEqual(sum(r["rep1m"].values()), 4)
        self.assertEqual(r["dp7"]["plafond"], 1)
        self.assertEqual(r["rep1m"]["doublons"], 2)
        self.assertEqual(r["rep1m"]["incompletes"], 1)
        self.assertEqual(r["rep1m"]["cles_non_uniques"], 1)

    def test_ancien_identifiant_et_synonyme(self):
        hist = [dict(broad_id="d", name="alpha", smiles="A")]
        cat = [{"IDs": "r", "screen": "REP.1M", "Drug.Name": "beta", "Synonyms": "beta, b"},
               {"IDs": "pont", "screen": "REP.PRIMARY", "Drug.Name": "B", "Synonyms": ""}]
        hub = [dict(broad_id="pont", deprecated_broad_id="d", smiles="A", InChIKey=cle("A")),
               dict(broad_id="r", deprecated_broad_id="", smiles="B", InChIKey=cle("B"))]
        r = examiner(hist, cat, [hub], cle)
        self.assertEqual(r["dp7"]["partagees"], 1)
        self.assertEqual(r["rep1m"]["partagees"], 1)

    def test_conflit_hors_panel(self):
        r = compter({"x"}, {"z"}, {"x": {cle("A")}, "z": {cle("B")}, "lot": {cle("C")}},
                    [("lot", "z")], set())
        self.assertEqual(r["rep1m"]["cles_non_uniques"], 1)

    def test_refus_cles_invalides_et_panels_superposes(self):
        with self.assertRaises(ValueError):
            compter({"x"}, {"x"}, {}, [], set())
        with self.assertRaises(ValueError):
            compter({"x"}, {"y"}, {"x": {"invalide"}}, [], set())

    def test_extension_uniquement_pour_le_hub(self):
        hist = [dict(broad_id="d", name="alpha", smiles="A")]
        cat = [{"IDs": "r", "screen": "REP.1M", "Drug.Name": "beta", "Synonyms": ""}]
        hub = [dict(broad_id="r", deprecated_broad_id="", smiles="B |exemple|", InChIKey=cle("B"))]

        def extension(s):
            self.assertEqual(s, "B |exemple|")
            return cle("B")

        r = examiner(hist, cat, [hub], cle, extension)
        self.assertEqual(r["rep1m"]["plafond"], 1)
        self.assertEqual(r["plafond_rep1m_sans_extension"], 0)

    def test_extensions_strictes_si_disponibles(self):
        from src.separation_transfert import lecteur_hub
        try:
            convertir = lecteur_hub()
        except ModuleNotFoundError as exc:
            if exc.name != "rdkit":
                raise
            self.skipTest("RDKit optionnel absent")
        self.assertIsNone(convertir("C commentaire"))
        self.assertIsNone(convertir("C |incomplet"))
        self.assertIsNone(convertir("*"))

    def test_positions_variables_et_controles_par_plaque(self):
        from src.separation_transfert import controle_b
        lignes = []
        for n in range(3):
            base = dict(screen="REP1M", culture="PR500B", compound_plate="a",
                        prism_replicate=str(n), rep=f"X{n + 1}")
            lignes.append(dict(base, perturbation_type="trt_cp", broad_id="test",
                               perturbation_well=f"w{n}", dose="constante"))
            for role in ("ctl_vehicle", "trt_poscon"):
                for k in range(32):
                    lignes.append(dict(base, perturbation_type=role,
                                       perturbation_well=role + str(k)))
        stats, triplets, stricts = controle_b(lignes)
        self.assertEqual(stats["position_fixe"], 0)
        self.assertEqual(stricts, {"test"})
        self.assertEqual(controle_b(lignes[:-1])[1:], (triplets, set()))
        with self.assertRaises(ValueError):
            controle_b(lignes + [lignes[0]])
        lignes[0]["dose"] = "autre"
        self.assertFalse(controle_b(lignes)[1])
