import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.identite_transfert import (classer_si_separe, noms_communs, echantillons,
                                    lire_hub, recouper_versions)


class IdentiteTests(unittest.TestCase):
    def test_pont_indirect_et_doublon(self):
        ancien = [{"broad_id": "id1", "name": "alpha", "smiles": "NA"}]
        def ligne(cle, nom, synonymes, serie="REP.1M"):
            return {"IDs": cle, "Drug.Name": nom, "Synonyms": synonymes, "screen": serie}

        cat = [ligne("id2", "Beta", "ALPHA, b", "REP.PRIMARY"),
               ligne("id3", "b", "b, gamma"), ligne("id4", " gamma ", "gamma"),
               ligne("id5", "autre", "NA")]
        r = noms_communs(ancien, cat)
        self.assertEqual(r["noms_directs"], 0)
        self.assertEqual(r["supplementaires"], 2)
        self.assertEqual(r["groupes_internes_entrees"], 2)
        self.assertEqual(r["dp7_avec_smiles"], 0)
        self.assertFalse(r["passage_autorise"])
        self.assertEqual(noms_communs(ancien, cat + cat[:2])["statut"], "données insuffisantes")

    def setUp(self):
        self.x = ({"p": [1], "q": [2]}, {"a": [1], "b": [2]},
                  {"p": {"a": 0, "b": 1}, "q": {"a": 1, "b": 0}},
                  {"r": [3]}, {"c": [3]})
        self.meta = dict(familles_origines=dict(p="P", q="Q", r="R"),
                         familles_chimiques=dict(a="A", b="B", c="C"),
                         lots_appris=dict(p=("a", "b", "c"), q=("a", "b", "c")),
                         lots_reserves=dict(r=("d", "e", "f")))

    def test_separation_declaree(self):
        self.assertEqual(classer_si_separe(*self.x, **self.meta)["statut"], "exploratoire")

    @patch("src.identite_transfert.classer")
    def test_refus_avant_calcul(self, calcul):
        for champ, cle, v in (("familles_origines", "r", " p "),
                              ("familles_chimiques", "c", "a"),
                              ("familles_chimiques", "c", "NA"),
                              ("lots_reserves", "r", ("d", "B", "f"))):
            with self.subTest(champ=champ), patch.dict(self.meta[champ], {cle: v}):
                self.assertEqual(classer_si_separe(*self.x, **self.meta)["statut"],
                                 "données insuffisantes")
        del self.meta["familles_chimiques"]["b"]
        self.assertEqual(classer_si_separe(*self.x, **self.meta)["statut"], "données insuffisantes")
        calcul.assert_not_called()

    def test_cles_et_connectivites_sans_tronquer_les_ids(self):
        def ligne(cle, suffixe):
            return dict(broad_id=cle, InChIKey="A" * 14 + "-" + suffixe * 10 + "-N")

        lignes = [ligne("x", "B"), ligne("y", "B"), ligne("z", "C"),
                  ligne("ambigu", "B"), ligne("ambigu", "D")]
        r = echantillons({"x"}, {"y", "z", "x-lot", "ambigu"}, lignes, {"y"})
        self.assertEqual(r["rep1m_ids"], 3)
        self.assertEqual(r["rep1m_cles"], 2)
        self.assertEqual(r["cles_communes"], 1)
        self.assertEqual(r["connectivites_communes"], 2)
        self.assertEqual(r["hors_alertes_noms"], 1)

    def test_hub_altere(self):
        with TemporaryDirectory() as dossier:
            racine = Path(dossier)
            (racine / "repurposing_samples_20240610.txt").write_bytes(b"faux")
            with self.assertRaises(ValueError):
                lire_hub(racine)

    def test_anciens_identifiants_et_conflit_tardif(self):
        def ligne(cle, bloc, ancien=""):
            return dict(broad_id=cle, deprecated_broad_id=ancien,
                        InChIKey=bloc * 14 + "-AAAAAAAAAA-A" if bloc else "")

        versions = [[ligne("a", "A"), ligne("pont", "", "a|a")],
                    [ligne("nouveau", "A", "pont"), ligne("b", "A")],
                    [ligne("b", "B"), ligne("", "A", "c")]]
        r = noms_communs([dict(broad_id="a", name="alpha", smiles="")],
                         [{"IDs": k, "Drug.Name": k, "Synonyms": "", "screen": "REP.1M"}
                          for k in ("b", "c")], versions=versions)
        self.assertEqual(r["jusqua_2024"]["rep1m"], dict(uniques=1, conflits=0, absentes=1))
        self.assertEqual(r["versions"]["rep1m"], dict(uniques=0, conflits=1, absentes=1))
        self.assertEqual(r["versions"]["sans_identifiant"], 1)
        self.assertEqual(r["versions"]["hors_noms"], 1)
        self.assertFalse(r["passage_autorise"])

    def test_lien_indirect_sans_cle_sur_les_deux_extremites(self):
        lignes = [dict(broad_id="pont", deprecated_broad_id="source", InChIKey=""),
                  dict(broad_id="lot", deprecated_broad_id="pont|reserve",
                       InChIKey="A" * 14 + "-AAAAAAAAAA-A")]
        r = recouper_versions({"source"}, {"reserve"}, [lignes], {"reserve"})
        self.assertEqual(r["connectivites_possibles"], 1)
        self.assertEqual(r["union_alertes"], 1)
        self.assertEqual(r["hors_noms"], 0)

    def test_archive_alteree_chaque_version(self):
        with TemporaryDirectory() as dossier:
            racine = Path(dossier)
            for an, fichier in ((2020, "repurposing_samples_20200324.txt"),
                                (2025, "repo-sample-annotation-20250818.txt")):
                (racine / fichier).write_bytes(b"faux")
                with self.assertRaises(ValueError) as leve:
                    lire_hub(racine, an, retrospectif=True)
                self.assertIn("Empreinte", str(leve.exception))

    def test_version_posterieure_refusee_hors_retrospectif(self):
        with TemporaryDirectory() as dossier:
            racine = Path(dossier)
            with self.assertRaises(ValueError) as leve:
                lire_hub(racine, 2025)
            self.assertIn("rétrospectif", str(leve.exception))
            # Le refus précède la lecture : aucun fichier n'a été ouvert.
            for an in (2020, 2024):
                with self.assertRaises(FileNotFoundError):
                    lire_hub(racine, an)
