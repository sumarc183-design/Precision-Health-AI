import unittest

from src.structures_dp7 import bilan


def hub(ident, s, lettre, ancien=""):
    return dict(broad_id=ident, smiles=s, InChIKey=lettre * 14 + "-AAAAAAAAAA-A",
                deprecated_broad_id=ancien)


def entree(ident, s):
    return dict(broad_id=ident, smiles=s, screen_id="HTS")


class StructuresTests(unittest.TestCase):
    def test_pont_structure_et_casse(self):
        lignes = [entree("a", "C"), entree("a", "C"), entree("b", "c")]
        r = bilan({"a", "b"}, {"z"}, lignes, [[hub("z", "C", "A")]])
        self.assertEqual(r["initial"]["dp7"]["absentes"], 2)
        self.assertEqual(r["par_texte"]["dp7"]["absentes"], 1)
        self.assertEqual(r["par_texte"]["connectivites_possibles"], 1)
        self.assertFalse(r["passage_autorise"])

    def test_ne_tranche_pas_une_collision(self):
        versions = [[hub("a", "x", "A")], [hub("z", "x", "B")]]
        r = bilan({"a"}, {"z"}, [entree("a", "x")], versions)
        self.assertEqual(r["par_texte"]["dp7"]["conflits"], 1)
        self.assertEqual(r["par_texte"]["connectivites_possibles"], 1)

    def test_structure_absente_ou_multiple(self):
        lignes = [entree("a", "NA"), entree("b", "x"), entree("b", "y")]
        r = bilan({"a", "b"}, {"z"}, lignes, [[hub("z", "x", "A")]], self.fail)
        self.assertEqual((r["sans_structure"], r["ambigues"]), (1, 1))
        self.assertEqual(r["cumule"]["dp7"]["absentes"], 2)

    def test_conversion_invalide_ou_contradictoire(self):
        lignes = [entree("a", "x"), entree("b", "y"), entree("c", "z")]
        convertir = {"x": hub("", "", "C")["InChIKey"], "y": None, "z": "invalide"}.get
        r = bilan({"a", "b", "c"}, {"d"}, lignes, [[hub("d", "x", "A")]], convertir)
        self.assertEqual(r["echecs"], 2)
        self.assertEqual(r["desaccords_texte"], 1)
        self.assertEqual(r["cumule"]["dp7"]["conflits"], 1)
        self.assertFalse(r["passage_autorise"])

    def test_refus_panels_partages(self):
        self.assertEqual(bilan({"a"}, {"a"}, [], [])["statut"], "données insuffisantes")

    def test_valeurs_multiples_et_champs_vides(self):
        lignes = [entree("a", "x, , x"), entree("b", "x, y"), entree("c", "")]
        def convertir(v):
            return hub("", "", v.upper())["InChIKey"]

        r = bilan({"a", "b", "c"}, {"d"}, lignes, [[]], convertir)
        self.assertEqual(r["initialement_absentes"], dict(uniques=1, conflits=1, absentes=1))
        self.assertEqual(r["incompletes"], 1)
        self.assertEqual(r["divergentes"], 1)
        self.assertEqual(r["plusieurs_connectivites"], 1)

    def test_cles_distinctes_meme_connectivite(self):
        def convertir(_):
            return "A" * 14 + "-BBBBBBBBBB-A"

        r = bilan({"a"}, {"d"}, [entree("a", "x")], [[hub("a", "x", "A")]], convertir)
        self.assertEqual(r["cumule"]["dp7"]["conflits"], 1)
        self.assertEqual(r["plusieurs_connectivites"], 0)

    def test_conversion_locale_si_disponible(self):
        from src.structures_dp7 import conversion_rdkit
        try:
            convertir = conversion_rdkit()
        except ModuleNotFoundError as exc:
            if exc.name != "rdkit":
                raise
            self.skipTest("RDKit optionnel absent")
        self.assertEqual(convertir("C"), "VNWKTOKETHGBQD-UHFFFAOYSA-N")
        self.assertIsNone(convertir("C texte"))
        self.assertIsNone(convertir("*"))
