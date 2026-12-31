"""Construit une démonstration autonome sans embarquer les matrices du projet."""

import argparse
import hashlib
import io
import json
import math
import shutil
import tempfile
import zipfile
from pathlib import Path
from string import Template

from src.parcours_portail import CAS, executer

ROOT = Path(__file__).resolve().parents[1]
DOSSIER = ROOT / "data" / "livraison"
RAPPORTS = {
    "validation-dp8/rapport.json": "894199aa8a56337e5d7636e3a18ae7bf8491481ac8f2c940e737dec967faa747",
    "comparaison-modeles-dp7.json": "e4d155dc8c729f58f657c5d53a26052800e9ee1c6fd6096dd1085526c131a6ee",
    "ordre-reponses-dp7.json": "9b4c3598577e8c52266f57e86a6437a82004eb7eb0a56c96d4c83d3bd1629ebb",
    "robustesse-gain-dp7.json": "0962bda259ea247106ce1274ceb107d80dacfc3672ad9dbe28aca7471c738ea0",
    "apprentissage-top10-dp7.json": "c5e1c3404c416ccf17f9f48bff0b2554090e7b3f84d354f5aaa5f842b837cfcf",
}
BRAS = {"forte": "Régression ARN", "mediane": "Médiane",
        "moyenne": "Moyenne", "permutation": "Profils permutés"}
#: Les fichiers qui construisent la page. Leur empreinte tient lieu de révision :
#: une archive livrée n'a pas de dépôt Git, donc pas de numéro de commit à lire.
CODE = ("src/livraison.py", "src/portail.html", "src/development_demo.py",
        "src/parcours_portail.py", "src/classement_moteurs_1_2.py", "src/identite_transfert.py",
        "src/transfert_composes.py", "src/reponse_lignees.py", "src/pretraitement_prism.py",
        "src/check_pharmcat_demo.py", "src/prepare_pharmcat_demo.py")


def empreinte(contenu):
    return hashlib.sha256(contenu).hexdigest()


def revision_du_code():
    """Empreinte des fichiers qui construisent la page, lisible hors Git.

    Le destinataire ne peut pas vérifier ces empreintes depuis le ZIP seul : le
    code n'y est pas. Elles servent à relier une version livrée au dépôt publié,
    et c'est tout ce qu'elles prouvent.
    """
    return {nom: empreinte((ROOT / nom).read_bytes()) for nom in CODE}


def lire_agregats(dossier):
    fichiers = []
    for nom, attendu in RAPPORTS.items():
        brut = (dossier / nom).read_bytes()
        if empreinte(brut) != attendu:
            raise ValueError(f"Rapport modifié ({nom}).")
        fichiers.append(json.loads(brut))
    return fichiers


def nombre(x, decimales=3):
    return f"{x:.{decimales}f}".replace(".", ",")


def liste_courte(rapport):
    """Affiche le bilan agrégé figé, sans classement ni libellé individuel."""
    methodes = {"frequence": "Fréquence seule", "appartenance": "Fréquence corrigée par ARN",
                "echange": "Correction avec profils échangés", "mediane": "Médiane",
                "amplitude": "Régression sur l’amplitude"}
    scores = rapport.get("precision")
    panel = rapport.get("panel_complet")
    bornes = panel.get("bornes") if isinstance(panel, dict) else None

    def fini(x):
        return type(x) in (float, int) and math.isfinite(x)

    if (rapport.get("statut") != "développement DP7" or rapport.get("origines") != 284
            or rapport.get("groupes") != 12 or not isinstance(scores, dict)
            or set(scores) != set(methodes)
            or not all(fini(v) and 0 <= v <= 1 for v in scores.values())
            or not isinstance(bornes, list) or len(bornes) != 2 or not all(map(fini, bornes))
            or not -1 <= bornes[0] <= bornes[1] <= 1 or not fini(rapport.get("delta"))):
        raise ValueError("Rapport de précision à dix incomplet.")
    delta = scores["appartenance"] - scores["frequence"]
    if not math.isclose(delta, rapport["delta"], abs_tol=1e-12, rel_tol=0):
        raise ValueError("Écart de précision à dix incohérent.")
    lignes = "".join(
        f'<tr><th scope="row">{titre}</th><td>{nombre(100 * scores[cle], 2)} %</td></tr>'
        for cle, titre in methodes.items())
    return f"""
    <h3 id="top10">Que retrouve-t-on parmi les dix premières positions ?</h3>
    <div class="grille"><section class="carte">
    <table aria-labelledby="top10"><thead><tr><th>Méthode</th><th>Précision à dix</th></tr></thead>
    <tbody>{lignes}</tbody></table>
    <p>Pour chaque origine, on compte combien des dix valeurs prédites les plus basses
    figurent parmi les dix valeurs observées les plus basses. Chaque origine a le même poids.</p>
    </section><aside class="carte alerte">
    <small>Correction ARN face à la fréquence seule</small>
    <h3>{nombre(100 * delta)} point</h3>
    <p>La fréquence compte les apparitions parmi les dix premières places
    dans les groupes d’apprentissage. Elle donne un ordre commun au groupe évalué.</p>
    <p>En tenant compte des réponses manquantes, l’écart sur le panel complet
    peut aller de {nombre(100 * bornes[0])} à {nombre(100 * bornes[1])} points.
    Ces bornes concernent uniquement la correction ARN face à la fréquence.</p>
    <p>Ce classement expérimental ne démontre aucun bénéfice thérapeutique.</p></aside></div>
    """


def resultats(rapports):
    reserve, comparaison, ordre, robustesse, precision = rapports
    if (reserve.get("statut") != "données insuffisantes"
            or reserve.get("motif") != "origine sans cible"
            or set(reserve) != {"statut", "motif", "couverture"}):
        raise ValueError("Reçu DP8 inattendu.")
    couverture = reserve["couverture"]
    presentes = 265 - couverture["sans_cible"]
    taux = 100 * (1 - couverture["absents"] / (265 * 4139))
    bilan = comparaison["bilan"]
    accords = ordre["accords"]
    lignes = "".join(
        f'<tr><th scope="row">{titre}</th><td>{nombre(bilan[b]["mae"], 5)}</td>'
        f'<td>{nombre(100 * accords[b])} %</td></tr>' for b, titre in BRAS.items())
    gain = 100 * (1 - bilan["forte"]["mae"] / bilan["mediane"]["mae"])
    delta = 100 * (accords["forte"] - accords["mediane"])
    borne = robustesse["bornes"]
    absents = format(borne['absents'], ',').replace(',', ' ')
    return f"""
    <section class="carte reserve">
    <small>Validation sur le lot réservé DP8</small>
    <h3>Comparaison non mesurable</h3>
    <p>Sur 265 origines, {presentes} ont au moins une réponse exploitable.
    La couverture totale est de {nombre(taux, 2)} %. Le protocole exigeait une réponse
    pour chaque origine. Le passage unique s’est arrêté avant le calcul des erreurs.</p>
    </section>
    <h2>Développement interne sur DP7</h2>
    <p class="meta">284 origines de lignées · 4 139 sorties expérimentales · 12 groupes de mesure</p>
    <section class="indicateurs">
      <div><small>Réduction de l’erreur</small><strong>{nombre(gain, 2)} %</strong>
        <span>face à la médiane</span></div>
      <div><small>Accord sur l’ordre</small><strong>+{nombre(delta)} pt</strong>
        <span>face à la médiane</span></div>
      <div><small>Groupes améliorés</small><strong>{ordre['groupes_ameliores']} / 12</strong>
        <span>sur l’ordre des réponses</span></div>
    </section>
    <div class="grille"><section class="carte">
    <h3>Comparaison des quatre méthodes</h3>
    <table><thead><tr><th>Méthode</th><th>Erreur ↓</th><th>Accord ↑</th></tr></thead>
    <tbody>{lignes}</tbody></table>
    <p>Pour chaque origine, l’erreur est la moyenne des écarts absolus en log2.
    L’accord mesure la part des paires bien ordonnées. Une égalité prédite vaut
    un demi-point. Chaque origine a le même poids.</p></section>
    <aside class="carte alerte"><small>Limite de la mesure</small>
    <h3>Le gain pourrait s’inverser</h3>
    <p>{absents} réponses sur 1 175 476 sont absentes. Avec les prédictions
    fixées, l’écart d’erreur sur le panel complet peut aller de
    {nombre(borne['inferieure'], 6)} à +{nombre(borne['superieure'], 6)} log2.
    Cet intervalle contient zéro.</p>
    <p>Ces bornes ne donnent pas la probabilité d’une inversion.
    Les résultats concernent les sorties observables.</p></aside></div>
    {liste_courte(precision)}
    """


def scenario(mode):
    cas = executer(mode)
    if cas["m1"]["statut"] != "piste de recherche":
        return ('<small>01 · Génotype absent</small><h3>données insuffisantes</h3>'
                '<p>Le VCF fictif ne contient aucun génotype exploitable. '
                'Les moteurs 2, 3 et 4 ne sont pas exécutés.</p>')
    classement = cas["m2"]

    def ordre(noms):
        return "<ol>" + "".join(
            f'<li class="{"cible" if n == "DEMO:C" else ""}">Hypothèse {n[-1]}</li>'
            for n in noms) + "</ol>"

    rang = classement["ordre"].index("DEMO:C") + 1
    explication = ("La source cite déjà C. La règle retrouve une association documentée."
                   if classement["citee"] == "DEMO:C" else
                   "La source ne cite que A. La règle ne peut pas faire progresser C.")
    reponse = cas["m3"]
    if reponse["statut"] == "exploratoire":
        reference = dict(reponse["reference"])
        scores = "".join(
            f'<tr><th scope="row">Candidat {cle[-1]}</th><td>{nombre(reference[cle], 2)}</td>'
            f'<td>{nombre(valeur, 2)}</td></tr>' for cle, valeur in reponse["par_origine"]["r"])
        simulation = f"""<table><caption>Indices de similarité pondérés</caption>
        <thead><tr><th>Candidat</th><th>Sans profil</th><th>Avec profil</th></tr></thead>
        <tbody>{scores}</tbody></table>
        <p>Chaque hypothèse correspond à un candidat fictif. Le modèle compare les profils
        et les candidats séparément. Ces scores ne sont pas des probabilités cliniques.</p>"""
    else:
        simulation = '<p><b>données insuffisantes</b> · Profil absent. Aucun score calculé.</p>'
    appel = ("Un seul appel fictif est documenté." if cas["m4"]["statut"] == "appel documenté"
             else "<b>données insuffisantes</b> · Aucun appel et aucun motif fourni.")
    return f"""<small>01 · Comprendre</small><h3>Variant fictif détecté</h3>
    <p>Le génotype est présent. La source fictive cite {classement["citee"][-1]}.</p>
    <section class="etape"><small>02 · Classer les hypothèses</small>
    <div class="rangs"><div><b>Référence fictive</b>{ordre(classement["reference"])}</div>
    <div><b>Après combinaison</b>{ordre(classement["ordre"])}</div></div>
    <p><b>Rang de C après combinaison&nbsp;: {rang} sur 3.</b> {explication}</p></section>
    <section class="etape"><small>03 · Simuler la réponse</small>{simulation}</section>
    <section class="etape"><small>04 · Vérifier l’appel pharmacogénomique</small>
    <p>{appel} Le lecteur vérifie une sortie synthétique au format PharmCAT.
    PharmCAT lui-même n’est pas exécuté.</p></section>
    <p class="synthese">État du parcours · {cas["statut"]}</p>"""


def page(rapports=None):
    modele = Template((ROOT / "src" / "portail.html").read_text(encoding="utf8"))
    bilan = resultats(rapports) if rapports is not None else (
        '<p class="carte">données insuffisantes — les rapports agrégés ne sont pas inclus.</p>')
    return modele.substitute(bilan=bilan, **{k: scenario(k) for k in CAS}).encode("utf8")


def construire(avec_resultats=False):
    rapports = lire_agregats(ROOT / "data" / "controle-depmap") if avec_resultats else None
    contenu = page(rapports)
    licence = (ROOT / "LICENSE").read_bytes()
    manifeste = {"version": 2, "index_sha256": empreinte(contenu),
                 "rapports_sha256": RAPPORTS if avec_resultats else {},
                 "licence_sha256": empreinte(licence),
                 "code_sha256": revision_du_code()}
    flux = io.BytesIO()
    with zipfile.ZipFile(flux, "w") as archive:
        for nom, brut in (("index.html", contenu),
                          ("LICENSE.txt", licence),
                          ("manifest.json", json.dumps(manifeste, sort_keys=True, indent=2).encode())):
            archive.writestr(zipfile.ZipInfo(nom), brut, compress_type=zipfile.ZIP_DEFLATED)
    return flux.getvalue()


def attendus(brut):
    """Les quatre éléments d'une version : le ZIP et ses trois fichiers."""
    elements = {"precision-health-ai.zip": brut}
    with zipfile.ZipFile(io.BytesIO(brut)) as archive:
        elements.update({nom: archive.read(nom) for nom in archive.namelist()})
    return elements


def ecarts(dossier, elements):
    """Compare un dossier aux éléments attendus, sans rien écrire ni supprimer."""
    presents = {chemin.name for chemin in dossier.iterdir()}
    communs = presents & set(elements)
    return {
        "manquants": sorted(set(elements) - presents),
        "alteres": sorted(nom for nom in communs
                          if not (dossier / nom).is_file()
                          or (dossier / nom).read_bytes() != elements[nom]),
        "supplementaires": sorted(presents - set(elements)),
    }


def _identite(digest, dossier):
    return {"dossier": str(dossier.relative_to(ROOT)), "sha256_zip": digest}


def verifier(avec_resultats=False):
    """Contrôle la version publiée correspondant aux sources, sans rien écrire."""
    brut = construire(avec_resultats)
    digest = empreinte(brut)
    dossier = DOSSIER / digest[:16]
    if not dossier.is_dir():
        return {**_identite(digest, dossier), "statut": "absente"}
    trouve = ecarts(dossier, attendus(brut))
    statut = "non conforme" if any(trouve.values()) else "conforme"
    return {**_identite(digest, dossier), "statut": statut, **trouve}


def _refuser_si_non_conforme(dossier, elements):
    trouve = ecarts(dossier, elements)
    if any(trouve.values()):
        detail = "; ".join(f"{cle} : {', '.join(noms)}" for cle, noms in trouve.items() if noms)
        raise ValueError(f"Livraison existante non conforme ({detail}).")


def livrer(avec_resultats=False):
    """Publie une version d'un seul bloc, ou confirme une version déjà conforme.

    Aucun fichier d'une version existante n'est recréé, remplacé ni supprimé.
    """
    brut = construire(avec_resultats)
    digest = empreinte(brut)
    dossier = DOSSIER / digest[:16]
    elements = attendus(brut)
    if dossier.exists():
        _refuser_si_non_conforme(dossier, elements)
        return _identite(digest, dossier)
    DOSSIER.mkdir(parents=True, exist_ok=True)
    temporaire = Path(tempfile.mkdtemp(prefix=f".{digest[:16]}-", dir=DOSSIER))
    try:
        for nom, contenu in elements.items():
            with (temporaire / nom).open("xb") as flux:
                flux.write(contenu)
        _refuser_si_non_conforme(temporaire, elements)
        try:
            temporaire.rename(dossier)
        except OSError:
            if not dossier.exists():
                raise
            # Une autre construction a publié la même version entre-temps.
            _refuser_si_non_conforme(dossier, elements)
    finally:
        if temporaire.exists():
            shutil.rmtree(temporaire)
    return _identite(digest, dossier)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--avec-resultats", action="store_true")
    parser.add_argument("--verifier", action="store_true",
                        help="Contrôler la version publiée sans rien écrire.")
    args = parser.parse_args()
    if args.verifier:
        bilan = verifier(args.avec_resultats)
        print(json.dumps(bilan, ensure_ascii=False))
        raise SystemExit(0 if bilan["statut"] == "conforme" else 1)
    print(json.dumps(livrer(args.avec_resultats)))
