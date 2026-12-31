import json
import unittest
from hashlib import sha256
from unittest.mock import patch

from src import attribution_profils as app


class AttributionTests(unittest.TestCase):
    def setUp(self):
        self.registre, self.archives, self.profils = app.exemple()
        self.plan = json.loads(self.registre)
        self.cle = "DEMO:3"

    def test_permutations(self):
        self.assertEqual(app.audit(), dict(permutations_refusees=23,
                                           temoin_intact=1, passage_autorise=False))

    def refusal(self, motif, registre=None, empreinte=None):
        brut = registre if registre is not None else app._encoder(self.plan)
        with patch.object(app, "proposer") as appel:
            r = app.rechercher(brut, empreinte or sha256(brut).hexdigest(),
                               self.archives, self.profils, {})
            appel.assert_not_called()
        self.assertEqual(r["statut"], "données insuffisantes")
        self.assertIn(motif, r["motif"])

    def changer(self, **champs):
        fiche = json.loads(self.archives[self.cle])
        brut = app._encoder({**fiche, **champs})
        self.archives[self.cle] = brut
        self.plan["fiches"][self.cle] = sha256(brut).hexdigest()

    def test_retrait_et_permutation_avant_classement(self):
        self.profils["DEMO:3"], self.profils["DEMO:4"] = self.profils["DEMO:4"], self.profils["DEMO:3"]
        self.refusal("profil diffère")
        del self.profils["DEMO:1"]
        self.refusal("Inventaire")

    def test_empreinte_avant_decodage(self):
        self.refusal("Empreinte", b"non json", app.EMPREINTE)
        self.archives[self.cle] = b"non json"
        self.refusal("empreinte de fiche")

    def test_date_identite_et_licence(self):
        self.changer(date="2026-01-03")
        self.refusal("Attribution")
        self.changer(date="2026-01-01", id="DEMO:4")
        self.refusal("Attribution")
        self.changer(id=self.cle, licence="")
        self.refusal("Attribution")

    def test_publication_organisme_et_referentiel(self):
        for pmid, org in (("PMID:5", "demo:3"), ("3", "DEMO:7"), ("3", "autre:3")):
            self.changer(references=dict(pmids=[pmid], organismes=[org]))
            self.refusal("Références")

    def test_sources_incompletes_et_doublons(self):
        del self.plan["sources"]["clinvar"]
        self.refusal("incomplètes")
        self.refusal("dupliquée", b'{"a":1,"a":2}')

    def test_la_coherence_ne_prouve_pas_la_justesse_initiale(self):
        self.profils["DEMO:3"], self.profils["DEMO:4"] = self.profils["DEMO:4"], self.profils["DEMO:3"]
        for cle in ("DEMO:3", "DEMO:4"):
            self.cle = cle
            self.changer(profil=self.profils[cle])
        modifie = app._encoder(self.plan)
        self.refusal("Empreinte", modifie, app.EMPREINTE)
        _, verifies = app.verifier(modifie, sha256(modifie).hexdigest(), self.archives, self.profils)
        self.assertEqual(verifies, self.profils)
