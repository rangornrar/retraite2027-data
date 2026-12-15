"""Génère v1/fiscalite.json : loi actuelle 2026 + mesures fiscales des candidats de scenarios.json (22/11/2026)."""
import json, sys
MAJ = "2026-12-15"
PT = "https://presitracker2027.fr/themes/fis"
def src(label, url=None, date=None):
    d = {"label": label}
    if url: d["url"] = url
    if date: d["date"] = date
    return d
def v(val, s): return {"value": val, "source": s}
def m(theme, text, modelled, s): return {"theme": theme, "text": text, "modelled": modelled, "source": s}
def pt(label, date=None): return src(f"{label}, recensé par PresiTracker2027", PT, date)

T = lambda *l: [{"upTo": a, "rate": b} if a is not None else {"rate": b} for a, b in l]
IR = T((11600, 0), (29579, .11), (84577, .30), (181917, .41), (None, .45))
SUCC = T((8072, .05), (12109, .10), (15932, .15), (552324, .20), (902838, .30), (1805677, .40), (None, .45))
IFI = {"totalBase": False, "threshold": 1300000,
       "brackets": T((800000, 0), (1300000, .005), (2570000, .007), (5000000, .01), (10000000, .0125), (None, .015)),
       "residenceAllowance": .30, "decoteUntil": 1400000, "decoteFlat": 17500, "decoteRate": .0125}
SP_IR = src("Barème 2026 des revenus 2025 (loi de finances 2026, art. 4)", "https://www.service-public.gouv.fr/particuliers/actualites/A14660", "2026-04-07")
SP_AM = src("Brochure pratique 2026, aide-mémoire (DGFiP)", "https://www.impots.gouv.fr/www2/fichiers/documentation/brochure/ir_2026/pdf_som/aide_memoire.pdf", "2026-04-01")
BOFIP_QF = src("Plafonnement du quotient familial : 1 807 € par demi-part (BOFiP)", "https://bofip.impots.gouv.fr/node/377293", "2026-04-07")
DECOTE = src("Décote 2026 : 897 € (seul) ou 1 483 € (couple) − 45,25 % de l'impôt brut", "https://www.toutsurmesfinances.com/impots/?p=56674", "2026-02-19")
CSS = src("CSG 9,2 % dont 6,8 % déductible, CRDS 0,5 %, sur 98,25 % du salaire (code de la sécurité sociale, art. L136-1-2 et L136-8)")
CGI_IFI = src("IFI : seuil 1,3 M€, barème de 0,5 % à 1,5 %, abattement de 30 % sur la résidence principale (CGI, art. 964 à 983)")
CGI_SUCC = src("Droits de succession en ligne directe : abattement de 100 000 € par enfant, barème de 5 % à 45 % (CGI, art. 777 et 779)")
CGI_IS = src("IS 25 % ; 15 % jusqu'à 42 500 € de bénéfice pour les PME de moins de 10 M€ de CA (CGI, art. 219)")
CGI_CSB = src("Contribution sociale de 3,3 % sur l'IS au-delà de 763 000 €, CA d'au moins 7,63 M€ (CGI, art. 235 ter ZC)")
BERCY_CE = src("Contribution exceptionnelle 2026 : 20,6 % de l'IS (CA de 1,5 à 3 Md€), 41,2 % au-delà (loi de finances 2026)", "https://www.economie.gouv.fr/node/3239369", "2026-02-19")
SP_CVAE = src("CVAE 2026 : 0 % sous 500 000 € de CA, jusqu'à 0,28 % au-delà de 50 M€ ; valeur ajoutée plafonnée à 80 % ou 85 % du CA", "https://entreprendre.service-public.gouv.fr/vosdroits/F23546", "2026-03-30")
BERCY_TA = src("Taxe additionnelle à la CVAE : 9,23 % en 2026", "https://www.economie.gouv.fr/node/37027", "2026-01-01")
C3S = src("C3S : 0,16 % du CA au-delà de 19 M€ (code de la sécurité sociale, art. L137-30 et suivants)", "https://www.institutmontaigne.org/presidentielle-2022/valerie-pecresse/supprimer-la-contribution-sociale-de-solidarite-des-entreprises")
LOI = src("Loi actuelle")

reference = {"id": "loi-actuelle", "params": {
    "csgSalary": v({"rate": .092, "deductible": .068, "crds": .005, "base": .9825}, CSS),
    "irBrackets": v(IR, SP_IR),
    "irDecote": v({"single": 897, "couple": 1483, "rate": .4525}, DECOTE),
    "workExpenses": v({"rate": .10, "min": 509, "max": 14555}, SP_AM),
    "qfCap": v({"cap": 1807}, BOFIP_QF),
    "qfFullShareSecondChild": v(False, src("Demi-part pour chacun des deux premiers enfants, une part à partir du troisième (CGI, art. 194)")),
    "irExemptUnderAge": v({"age": None}, LOI),
    "youngChildReduction": v(0, LOI),
    "wealthTax": v(IFI, CGI_IFI),
    "topFortunes": v([], LOI),
    "inheritance": v({"childAllowance": 100000, "brackets": SUCC}, CGI_SUCC),
    "corporateTax": v({"rate": .25, "reducedRate": .15, "reducedCeiling": 42500, "reducedMaxTurnover": 10000000}, CGI_IS),
    "csb": v({"rate": .033, "allowance": 763000, "minTurnover": 7630000}, CGI_CSB),
    "exceptionalContribution": v([{"threshold": 1.5e9, "rate": .206}, {"threshold": 3e9, "rate": .412}], BERCY_CE),
    "reinvestedCoefficient": v(1, LOI),
    "youngFounderExemptionYears": v(0, LOI),
    "newCompanyMoratoriumYears": v(0, LOI),
    "cvae": v({"points": [{"turnover": 500000, "rate": 0}, {"turnover": 3e6, "rate": .00094},
                          {"turnover": 1e7, "rate": .00263}, {"turnover": 5e7, "rate": .00282}],
               "maxRate": .0028, "additionalTax": .0923, "cap85Above": 7600000}, SP_CVAE),
    "c3s": v({"threshold": 1.9e7, "rate": .0016}, C3S),
    "cfeCoefficient": v(1, src("CFE : impôt local, montant saisi par l'utilisateur")),
    "cfeIndustrialExempt": v(False, LOI),
    "dividendTax": v([], LOI),
}, "measures": [
    m("REVENU", "Projet de loi de finances 2027 en discussion : barème revalorisé de 2,1 %, contribution exceptionnelle des grandes entreprises reconduite. L'app applique la loi votée pour 2026.", False,
      src("Toutsurmesfinances, barème 2027", "https://www.toutsurmesfinances.com/impots/bareme-de-l-impot-sur-le-revenu.html")),
    m("PRODUCTION", "CVAE : suppression progressive jusqu'en 2030 (0,19 % en 2028, 0,09 % en 2029)", False, BERCY_TA),
]}

C = {}
def cand(id_, params=None, nc=None, mesures=()):
    C[id_] = {"id": id_, "params": params or {}, "notComputable": nc or {}, "measures": list(mesures)}

S_LO_BRO = src("Lutte ouvrière, brochure « Présidentielle 2027 »", "https://www.lutte-ouvriere.org/medias/document/fichiers/2026/06/brochure-ete-2026.pdf", "2026-06-26")
S_LO_DEP = src("Lutte ouvrière, dépliant « Le camp des travailleurs »", "https://www.lutte-ouvriere.org/medias/document/fichiers/2026/11/Depliant-NA-3nov.pdf", "2026-11-04")
cand("arthaud", mesures=[
    m("SOCIETES", "Réquisition des profits des secteurs pétrolier et de l'armement", False, pt("Meeting LO", "2026-09-26")),
    m("SOCIETES", "Levée du secret commercial des entreprises", False, pt("Meeting LO", "2026-09-26")),
    m("SOCIETES", "Imposer les profits des grandes entreprises, sans taux publié", False, S_LO_BRO),
    m("PATRIMOINE", "Faire payer les plus riches en rendant publiques les fortunes privées, sans impôt ni taux précisés", False, S_LO_DEP)])
S_ATTAL = src("Débat TF1-LCI du 16/11/2026 (Toutsurmesfinances)", "https://www.toutsurmesfinances.com/actualites/?p=2982", "2026-11-16")
S_ATTAL_EM = src("Economie Matin, « ce que recouvrent les 270 euros », 17/11/2026", "https://www.economiematin.fr/?p=242146", "2026-11-17")
# Gain annoncé « jusqu'à 270 € net par mois » : CSG supprimée sur la tranche de salaire qui donne ce gain,
# soit 270 × 12 / (9,2 % × 98,25 %) = 35 845 € brut par an.
S_ATTAL_FIS = src("Site de campagne, « Une loi de stabilité fiscale » (annonce à la REF, 27/08/2026)", "https://attalpresident.fr/programme/mesures/loi-de-stabilite-fiscale", "2026-08-27")
S_ATTAL_DP = src("Campagne Attal, dossier de presse « Prenons un temps d'avance : les 20 mesures principales »", "https://freedom.fr/wp-content/uploads/2026/12/Conference-de-presse-2-decembre.pdf", "2026-12-02")
S_ATTAL_SO = src("attalpresident.fr, entretien à Sud Ouest", "https://attalpresident.fr/actualites/gabriel-attal-sud-ouest-tous-proprietaires-banque-investissement-logement", "2026-11-11")
cand("attal", {"csgSalary": v({"rate": .092, "deductible": .068, "crds": .005, "base": .9825, "exemptUpTo": 35845}, S_ATTAL),
               "cvae": v(None, S_ATTAL_FIS)}, mesures=[
    m("REVENU", "Supprimer la ligne CSG de la fiche de paie, pour un gain annoncé « jusqu'à 270 € net par mois » ; modalités et calendrier non précisés. "
      "L'app supprime la CSG jusqu'à ce gain (première tranche de 35 845 € brut par an, environ 1,6 Smic) ; au-dessus, elle reste due. La CRDS reste. "
      "Sans CSG déductible, le revenu imposable augmente un peu", True, S_ATTAL),
    m("REVENU", "Les 270 € ne sont pas une somme versée à chaque salarié : le gain dépend du salaire et des modalités de la réforme", False, S_ATTAL_EM),
    m("REVENU", "Baisse des cotisations salariales, non chiffrée ; aucune hausse d'impôts", False, pt("Acteurs publics ; programme « travail et salaires »", "2026-07-03")),
    m("PATRIMOINE", "Pas de hausse de la fiscalité de l'assurance-vie ni des successions ; donations facilitées aux petits-enfants", False, pt("Assises AFER, meeting de Lyon", "2026-10-10")),
    m("PRODUCTION", "« Mener enfin à terme la suppression de la CVAE » ; l'impôt sur les sociétés reste à 25 %", True, S_ATTAL_FIS),
    m("REVENU", "Baisse des cotisations salariales (« droit au brut ») : +250 € net par mois annoncés pour le salaire médian dès le début du mandat", False,
      src("attalpresident.fr, entretien au Télégramme", "https://attalpresident.fr/actualites/dans-le-telegramme-gabriel-attal-veut-un-choc-de-salaires-et-instaurer-le-droit-au-brut", "2026-07-22")),
    m("REVENU", "Pensions alimentaires reçues pour les enfants exclues du revenu imposable du parent qui les perçoit", False,
      src("attalpresident.fr, mesures pour les familles monoparentales", "https://attalpresident.fr/actualites/gabriel-attal-annonce-ses-premieres-mesures-pour-les-familles-monoparentales-a-la-premiere-universite-d-ete", "2026-08-28")),
    m("PATRIMOINE", "Exonération totale de plus-value pendant deux ans sur toute vente de logement (et non plus seulement les résidences secondaires) ; statut fiscal du bailleur privé avec amortissement élargi contre un engagement de location", False, S_ATTAL_DP),
    m("PATRIMOINE", "Donations des grands-parents aux petits-enfants exonérées jusqu'à 100 000 €, comme celles des parents aux enfants", False, S_ATTAL_DP),
    m("PATRIMOINE", "Pacte Dutreil sanctuarisé ; cadre fiscal des dons aux associations maintenu ; incitations fiscales pour les cédants agricoles", False,
      src("attalpresident.fr, Attal face aux petits patrons (LCI)", "https://attalpresident.fr/actualites/gabriel-attal-petits-patrons-professionnels-liberaux-lci", "2026-11-12")),
    m("SOCIETES", "Loi de programmation économique, fiscale et énergétique sur dix ans votée dès 2027, garantissant le crédit d'impôt recherche et le pacte Dutreil", False, S_ATTAL_FIS),
    m("SOCIETES", "Revenir sur les hausses de fiscalité votées depuis la dissolution de 2024, dont celle de la taxe sur les billets d'avion (liste complète non publiée)", False,
      src("attalpresident.fr, Grand oral du tourisme", "https://attalpresident.fr/actualites/gabriel-attal-grand-oral-tourisme", "2026-12-14")),
    m("SOCIETES", "Crédit d'impôt productivité pour l'adoption de l'intelligence artificielle par les PME et ETI, sans taux", False,
      src("attalpresident.fr, Rencontres de l'avenir de Saint-Raphaël", "https://attalpresident.fr/actualites/gabriel-attal-rencontres-avenir-saint-raphael-france-premiere-puissance-europe-dix-ans", "2026-11-08")),
    m("SOCIETES", "Prélèvement de 2 % des revenus réalisés en France par les réseaux sociaux, affecté à la santé mentale des jeunes", False,
      src("attalpresident.fr, harcèlement scolaire", "https://attalpresident.fr/actualites/harcelement-scolaire-gabriel-attal-parole-huit-jeunes-victimes-engagement", "2026-11-05")),
    m("CONSOMMATION", "Pas de baisse générale des taxes sur les carburants : aides directes ciblées aux travailleurs dépendant de leur voiture", False,
      src("attalpresident.fr, mesure « aides directes plutôt que baisses de taxes »", "https://attalpresident.fr/programme/mesures/aides-directes-plutot-que-baisses-de-taxes", "2026-06-15"))])
S_UPR_CL = src("Programme de l'UPR (2022), volet climat, cité par votons-2027.fr", "https://votons-2027.fr/candidats/asselineau/programme/climat")
S_UPR = src("Programme de l'UPR (upr.fr/notre-programme), cité par votons-2027.fr", "https://votons-2027.fr/candidats/asselineau/programme/economie")
cand("asselineau", nc={"IMPOT_REVENU": "Deux tranches supplémentaires au-delà de 250 000 € et 500 000 € de revenus annuels, sans taux publiés",
                       "SUCCESSION": "Droits baissés de 5 points sous 300 000 € par héritier, sans barème complet",
                       "PATRIMOINE": "Impôt exceptionnel de solidarité sur quelques dizaines de très grandes fortunes, sans seuil ni taux"}, mesures=[
    m("REVENU", "Deux tranches d'impôt sur le revenu ajoutées pour les revenus supérieurs à 250 000 € et 500 000 € par an (taux non publiés) ; annulation de la dernière hausse de la CSG", False, S_UPR),
    m("PATRIMOINE", "Droits de succession baissés de 5 points sous 300 000 € par héritier", False, S_UPR),
    m("CONSOMMATION", "TVA baissée sur des produits courants et relevée sur le très grand luxe, sans taux", False, S_UPR),
    m("SOCIETES", "Charges patronales des PME réduites de 50 % ; fin du CICE pour les très grandes entreprises", False, S_UPR),
    m("REVENU", "Baisse progressive de l'impôt sur le revenu des tranches moyennes, non chiffrée ; contribution symbolique de chaque ménage à l'impôt sur le revenu", False, S_UPR),
    m("PATRIMOINE", "Impôt exceptionnel de solidarité sur quelques dizaines de très grandes fortunes, sans seuil ni taux", False, S_UPR),
    m("CONSOMMATION", "Suppression de la TVA appliquée à la TICPE sur les carburants", False, S_UPR),
    m("CONSOMMATION", "TVA à 0 % sur les denrées vendues en circuit court ou coopératif et sur les produits français bio ou issus de la permaculture", False, S_UPR_CL),
    m("PRODUCTION", "Abattement supplémentaire de 5 % des cotisations pour les entreprises respectant l'égalité salariale entre femmes et hommes ; soutien fiscal aux productions locales", False, S_UPR),
    m("SOCIETES", "Imposition des GAFAM sur les bénéfices réalisés en France, sans taux", False, S_UPR)])
cand("batho", mesures=[m("CONSOMMATION", "Soutien à une TVA à taux réduit sur tous les travaux de rénovation, demandée par la CAPEB (taux non précisé)", False,
    src("delphinebatho.fr, « Les artisans du bâtiment veulent du travail ! »", "https://www.delphinebatho.fr/les-artisans-du-batiment-veulent-du-travail/", "2026-09-29"))])
def S_BECHT(n): return src(f"Olivier Becht, « Le Projet France – Refonder ou périr », partie {n}", f"https://becht2027.fr/chapitre/partie-{n}/", "2026-09-24")
cand("becht", mesures=[
    m("REVENU", "Taux des impôts maintenus, sans hausse ni baisse, pendant le redressement des comptes publics", False, S_BECHT(10)),
    m("REVENU", "« Bouclier travail » : le salarié garde 60 % en net de toute hausse de revenu (40 % aujourd'hui selon le candidat)", False, S_BECHT(4)),
    m("REVENU", "Primes de partage de la valeur fusionnées, avec un avantage fiscal et social relevé jusqu'à plusieurs milliers d'euros par an", False, S_BECHT(4)),
    m("REVENU", "Avantages fiscaux pour les familles recomposées ; dons aux cultes déductibles sous plafond (non chiffrés)", False, S_BECHT(5)),
    m("PATRIMOINE", "Exonération de droits de succession des sommes placées dans un « Fonds Marianne » si le capital reste placé 7 ans", False, S_BECHT(4)),
    m("CONSOMMATION", "Baisse éventuelle de la TICPE face à la hausse des prix de l'énergie, plutôt qu'une baisse de TVA sur les carburants", False,
      src("becht2027.fr, « COP31 : Antalya a échoué, la France peut agir »", "https://becht2027.fr/actualites/cop31-antalya-a-echoue-la-france-elle-peut-agir/", "2026-11-24")),
    m("PRODUCTION", "Impôt de production harmonisé au niveau européen pour taxer les géants du numérique", False, S_BECHT(9)),
    m("SOCIETES", "« Taxe data » sur les acteurs étrangers utilisant des données européennes, pour financer un budget de Confédération européenne", False, S_BECHT(9))])
S_BER = src("« Présidentielle 2027 : Xavier Bertrand, un non candidat en campagne » (L'Opinion, repris sur nousfrance.fr)", "https://www.nousfrance.fr/2026/08/presidentielle-2027-xavier-bertrand-un-non-candidat-en-campagne-lopinion/", "2026-08-19")
cand("bertrand", mesures=[
    m("CONSOMMATION", "Pas de taxation des voitures électriques", False, S_BER),
    m("REVENU", "Exonérer d'impôt et de cotisations sociales les heures travaillées au-delà de 35 heures, sans plafond publié", False,
      src("Nous France, page « Vision » (non datée, consultée le 03/12/2026, relevé votons-2027.fr)", "https://www.nousfrance.fr/vision/", "2026-12-03"))])
S_BRANCO = pt("« Le Projet 2027 » (Les Ruches)")
S_BRA_E = src("« Le Projet 2027 » (Les Ruches), relevé votons-2027.fr – Économie (consulté le 03/12/2026)", "https://votons-2027.fr/candidats/branco/programme/economie", "2026-12-03")
S_BRA_C = src("« Le Projet 2027 » (Les Ruches), relevé votons-2027.fr – Écologie (consulté le 03/12/2026)", "https://votons-2027.fr/candidats/branco/programme/climat", "2026-12-03")
cand("branco", {"newCompanyMoratoriumYears": v(3, S_BRANCO)},
     {"PATRIMOINE": "ISF rétabli sans barème publié", "SUCCESSION": "Seuils annoncés sans barème des droits"}, [
    m("PATRIMOINE", "Droits de mutation supprimés pour 90 % des foyers ; taxation « confiscatoire » au-delà de 100 M€ (10 M€ hors ligne directe) ; ISF rétabli", False, S_BRANCO),
    m("SOCIETES", "Moratoire fiscal de trois ans pour les nouvelles entreprises ; suppression de 267 petites taxes", True, S_BRANCO),
    m("CONSOMMATION", "TVA relevée de 10 points sur le luxe et les aliments ultra-transformés ; TVA sociale sur les biens non essentiels", False, S_BRANCO),
    m("PATRIMOINE", "Seuils des droits de succession relevés au-delà de 40 M€ ; exonération de la transmission d'une entreprise familiale sous condition de gouvernance et de présence de l'État au conseil d'administration", False, S_BRA_E),
    m("PATRIMOINE", "ISF conçu comme un précompte sur les droits de succession, sans taux ni seuil publiés", False, S_BRA_E),
    m("PATRIMOINE", "Valeurs cadastrales des taxes foncières actualisées tous les trois ans pour suivre le marché", False, S_BRA_E),
    m("PATRIMOINE", "Surtaxe sur les 3 % de multipropriétaires, hors résidences principale et secondaire, sans taux publié", False, S_BRA_C),
    m("REVENU", "Baisse des prélèvements obligatoires pour tous sauf le dernier décile, dont l'imposition effective serait renforcée ; sans barème publié", False, S_BRA_E),
    m("REVENU", "Publication annuelle des revenus fiscaux de chaque citoyen, sur le modèle finlandais", False, S_BRA_E),
    m("REVENU", "Suppression des avantages fiscaux des tickets restaurant, chèques vacances et chèques cadeaux, et de la prime de partage de la valeur", False, S_BRA_E),
    m("CONSOMMATION", "Surtaxe sur les aliments ultra-transformés, sans taux publié", False, S_BRA_C),
    m("CONSOMMATION", "TVA à 0 % sur les produits agricoles vendus en circuit court répondant à des critères environnementaux et sociaux", False, S_BRA_C),
    m("CONSOMMATION", "Fin de l'exonération de taxe sur le carburant (TICPE) des vols intérieurs", False, S_BRA_C),
    m("PRODUCTION", "Parmi les 267 taxes supprimées : 117 à rendement inconnu, 37 de moins de 10 M€ par an, 99 de 10 à 50 M€ ; 44 taxes de 50 à 175 M€ (environ 5 Md€) évaluées sous six mois", False, S_BRA_E),
    m("SOCIETES", "Suppression du crédit d'impôt recherche, pour financer une hausse de 30 % de la R&D publique et le doublement du budget du CNRS", False, S_BRA_E),
    m("SOCIETES", "Taux d'imposition réduit pour les SCOP, sans taux publié", False, S_BRA_E),
    m("SOCIETES", "Taxe sur les transactions financières, sans taux publié", False, S_BRA_E)])
S_CAZ = src("Lettre de Bernard Cazeneuve aux Français, « Tenir la promesse de la France » (La Convention)", "https://assets.nationbuilder.com/laconvention/pages/2515/attachments/original/1784151599/Auxfrancaisversionfinale1507.pdf", "2026-07-15")
cand("cazeneuve", nc={"PATRIMOINE": "Contribution des très grandes fortunes non chiffrée", "PRODUCTION": "Baisse des impôts de production non chiffrée"}, mesures=[
    m("PATRIMOINE", "Faire payer effectivement l'impôt aux très grandes fortunes, sans taux ni seuil publiés", False, S_CAZ),
    m("REVENU", "Accroître la contribution des plus hauts revenus du capital et des rentes ; rééquilibrer la taxation entre travail et capital (sans taux publié)", False, S_CAZ),
    m("PRODUCTION", "Baisse des impôts de production au bénéfice des ETI, PME et TPE, financée par une réduction des aides fiscales ; impôts visés non précisés", False, S_CAZ),
    m("REVENU", "Réduire les dérogations et niches fiscales pour simplifier l'impôt", False, S_CAZ),
    m("SOCIETES", "Cibler les incitations fiscales sur la recherche et l'investissement productif", False, S_CAZ)])
S_DUB = src("« Ce qui change pour vous », dubuisson2027.fr (non daté, consulté le 03/12/2026)", "https://www.dubuisson2027.fr/ce-qui-change-pour-vous", "2026-12-03")
cand("dubuisson", mesures=[
    m("PATRIMOINE", "Opposé à une taxe de 2 % sur les patrimoines de plus de 100 M€ (20 Md€ de rendement, 15,6 Md€ de pertes et 46 400 emplois exposés selon lui) ; souhaite une contribution des grandes fortunes, sans mécanisme", False, src("Dossier 9 « Fiscalité et budget », dubuisson2027.fr", "https://www.dubuisson2027.fr/dossiers/9-fiscalite-budget", "2026-10-19")),
    m("REVENU", "Verser au salarié 70 % des cotisations salariales et patronales réaffectables, les 30 % restants baissant le coût employeur (cas de 2 500 € brut : +1 052,70 €/mois, coût employeur −13,13 %)", False, src("Plaquette de campagne Dubuisson 2027 du 11/09/2026, recensée par Poligraph (consulté le 09/12/2026)", "https://poligraph.fr/elections/presidentielle-2027/candidats/emmanuel-dubuisson", "2026-09-11")),
    m("REVENU", "Impôt de 15 % sur le salaire reçu après la capitalisation retraite de 10 % (cas de référence) ; remplacement ou non de l'impôt sur le revenu non précisé", False, S_DUB),
    m("CONSOMMATION", "Supprimer la TVA supportée par les communes sur leurs achats éligibles", False, S_DUB),
    m("CONSOMMATION", "Baisser la fiscalité des carburants, du fioul et de l'électricité (simulation : gazole de 2,26 à 1,68 €/L) ; taxes visées non précisées", False, S_DUB),
    m("PRODUCTION", "Alléger les charges fiscales et sociales des entreprises en contrepartie de la suppression des aides publiques, sans taux publié", False,
      src("« Qui suis-je ? », dubuisson2027.fr (consulté le 03/12/2026)", "https://www.dubuisson2027.fr/qui-suis-je", "2026-12-03")),
    m("REVENU", "Simplifier, stabiliser et alléger la fiscalité, en s'appuyant sur la hausse des revenus du travail et une participation élargie ; sans taux publié", False, src("Plaquette de campagne Dubuisson 2027 du 11/09/2026, recensée par Poligraph (consulté le 09/12/2026)", "https://poligraph.fr/elections/presidentielle-2027/candidats/emmanuel-dubuisson", "2026-09-11"))])
S_NDA_L = pt("Programme, page logement", "2026-09-30")
S_NDA_E = pt("Projet économie et travail", "2026-10-10")
ifi_nda = dict(IFI); ifi_nda["residenceAllowance"] = 1.0
cand("dupont-aignan", {
    "wealthTax": v(ifi_nda, S_NDA_L),
    "inheritance": v({"childAllowance": 100000, "brackets": SUCC, "residenceExcluded": True}, S_NDA_L),
    "reinvestedCoefficient": v(.5, S_NDA_E),
    "qfCap": v({"cap": 3000}, pt("Projet famille, « porter le quotient familial à 3 000 € par demi-part »", "2026-06-09"))}, mesures=[
    m("REVENU", "Plafond du quotient familial porté à 3 000 € par demi-part (1 807 € aujourd'hui)", True, pt("Projet famille", "2026-06-09")),
    m("PATRIMOINE", "Résidence principale exclue de l'IFI et des droits de succession", True, S_NDA_L),
    m("SOCIETES", "Impôt sur les sociétés divisé par deux sur les bénéfices réinvestis", True, S_NDA_E),
    m("REVENU", "Défiscaliser et exonérer de cotisations salariales jusqu'à 300 heures supplémentaires par an au-delà de 1 607 heures", False, src("Debout la France, projet « Économie et finances »", "https://www.debout-la-france.fr/projet/economie-travail/", "2026-11-18")),
    m("REVENU", "Financer la hausse du Smic à 1 600 € net par une baisse dégressive des cotisations salariales", False, src("Debout la France, projet « Économie et finances »", "https://www.debout-la-france.fr/projet/economie-travail/", "2026-11-18")),
    m("REVENU", "Ramener le quotient familial et les prestations familiales à leur niveau de 2012 ; allègements pour les ménages de 9 Md€ puis 12,5 Md€ en fin de mandat", False, src("Debout la France, « Programme et plan de financement économique » (PDF, mis en ligne en novembre 2026, date exacte non indiquée)", "https://www.debout-la-france.fr/wp-content/uploads/2026/11/Programme-et-plan-de-financement-economique.pdf", "2026-12-03")),
    m("REVENU", "Accorder une part fiscale entière aux foyers ayant un enfant handicapé dès le premier enfant", False, src("Debout la France, projet « Famille »", "https://www.debout-la-france.fr/projet/famille/", "2026-12-02")),
    m("REVENU", "Rétablir la demi-part fiscale des veuves", False, src("Debout la France, projet « Retraites »", "https://www.debout-la-france.fr/projet/retraites/", "2024-02-05")),
    m("REVENU", "Rétablir l'exonération d'impôt sur le revenu de la majoration de pension pour trois enfants ou plus", False, src("Debout la France, projet « Famille »", "https://www.debout-la-france.fr/projet/famille/", "2026-12-02")),
    m("REVENU", "Exonérer de cotisations sociales les jobs étudiants", False, src("Debout la France, projet « Enseignement supérieur »", "https://www.debout-la-france.fr/projet/enseignement-superieur/", "2024-02-05")),
    m("REVENU", "Supprimer la CSG et la CRDS sur les revenus de source française des Français résidant hors de l'UE", False, src("Debout la France, projet « Français de l'étranger »", "https://www.debout-la-france.fr/projet/francais-de-l-etranger/", "2026-11-26")),
    m("PATRIMOINE", "Supprimer les droits de succession sur la résidence principale et sur les 100 premiers hectares de terres agricoles", False, src("Debout la France, projet « Économie et finances »", "https://www.debout-la-france.fr/projet/economie-travail/", "2026-11-18")),
    m("PATRIMOINE", "Relever de 100 000 € l'abattement sur les donations par enfant ou petit-enfant et ramener le délai de rappel de 15 à 10 ans", False, src("Debout la France, projet « Logement »", "https://www.debout-la-france.fr/projet/logement/", "2026-09-30")),
    m("PATRIMOINE", "Doubler les plafonds d'exonération des donations ; donations grands-parents-petits-enfants exonérées jusqu'à 62 000 € (31 000 €)", False, src("Debout la France, projet « Économie et finances »", "https://www.debout-la-france.fr/projet/economie-travail/", "2026-11-18")),
    m("PATRIMOINE", "Porter l'exonération des titres d'entreprise transmis (pacte Dutreil) de 75 % à 90 %", False, src("Debout la France, projet « Économie et finances »", "https://www.debout-la-france.fr/projet/economie-travail/", "2026-11-18")),
    m("PATRIMOINE", "Revaloriser l'abattement en ligne directe (100 000 € par enfant) et l'indexer sur l'inflation ; rétablir la réduction pour les héritiers de familles nombreuses", False, src("Debout la France, projet « Famille »", "https://www.debout-la-france.fr/projet/famille/", "2026-12-02")),
    m("PATRIMOINE", "Exonérer les plus-values immobilières (IR et prélèvements sociaux) après 10 ans de détention (22 ans aujourd'hui pour l'IR)", False, src("Debout la France, projet « Logement »", "https://www.debout-la-france.fr/projet/logement/", "2026-09-30")),
    m("PATRIMOINE", "Supprimer les droits de mutation pour les primo-accédants (coût estimé 3 Md€ par an)", False, src("Debout la France, « Programme et plan de financement économique » (PDF, mis en ligne en novembre 2026, date exacte non indiquée)", "https://www.debout-la-france.fr/wp-content/uploads/2026/11/Programme-et-plan-de-financement-economique.pdf", "2026-12-03")),
    m("PATRIMOINE", "Rétablir un dispositif fiscal de type Pinel pour le logement neuf", False, src("Debout la France, projet « Logement »", "https://www.debout-la-france.fr/projet/logement/", "2026-09-30")),
    m("PATRIMOINE", "Permettre de passer à tout moment du micro-foncier au régime réel ; aligner l'abattement des meublés de tourisme sur la location classique", False, src("Debout la France, projet « Logement »", "https://www.debout-la-france.fr/projet/logement/", "2026-09-30")),
    m("PATRIMOINE", "Exonérer temporairement de taxe foncière, avec compensation de l'État, les familles nombreuses après l'achat de leur résidence principale", False, src("Debout la France, projet « Famille »", "https://www.debout-la-france.fr/projet/famille/", "2026-12-02")),
    m("PATRIMOINE", "Créer une déduction fiscale de 66 % plafonnée à 7 500 € pour les dons aux communes de moins de 1 000 habitants pour leur patrimoine", False, src("Debout la France, projet « Culture et patrimoine »", "https://www.debout-la-france.fr/projet/culture-patrimoine/", "2026-11-13")),
    m("PATRIMOINE", "Pérenniser le dispositif Malraux et supprimer son plafond de déduction", False, src("Debout la France, projet « Culture et patrimoine »", "https://www.debout-la-france.fr/projet/culture-patrimoine/", "2026-11-13")),
    m("PATRIMOINE", "Rétablir un impôt sur la fortune excluant la résidence principale, avec déduction de 100 % des investissements dans l'ESS et les PME innovantes (pages non actualisées depuis 2024)", False, src("Debout la France, projet « Sport et Associations »", "https://www.debout-la-france.fr/projet/sport-associations/", "2024-02-05")),
    m("PATRIMOINE", "Supprimer la surtaxe de taxe d'habitation (1,5 %) et la majoration en zone tendue sur le logement en France des Français de l'étranger", False, src("Debout la France, projet « Français de l'étranger »", "https://www.debout-la-france.fr/projet/francais-de-l-etranger/", "2026-11-26")),
    m("CONSOMMATION", "Appliquer une TVA à 0 % sur 50 produits de première nécessité (coût estimé 3,5 Md€ par an)", False, src("Debout la France, projet « Économie et finances »", "https://www.debout-la-france.fr/projet/economie-travail/", "2026-11-18")),
    m("CONSOMMATION", "Baisser le carburant de 40 centimes par litre : suppression des CEE (17 c), de la TVA sur l'accise (13 c) et plafonnement des marges de raffinage (10 c)", False, src("Debout la France, projet « Produire en France »", "https://www.debout-la-france.fr/projet/produire-en-france/", "2026-11-16")),
    m("CONSOMMATION", "Baisser la TVA sur les travaux d'adaptation des logements des personnes âgées", False, src("Debout la France, projet « Logement »", "https://www.debout-la-france.fr/projet/logement/", "2026-09-30")),
    m("CONSOMMATION", "Supprimer la TVA sur les frais vétérinaires", False, src("Debout la France, projet « Bien-être animal »", "https://www.debout-la-france.fr/projet/bien-etre-animal/", "2024-02-05")),
    m("CONSOMMATION", "Maintenir les avantages fiscaux du gazole non routier pour les agriculteurs", False, src("Debout la France, projet « Agriculture »", "https://www.debout-la-france.fr/projet/agriculture/", "2026-11-26")),
    m("CONSOMMATION", "Étendre la TICPE au transport maritime", False, src("Debout la France, projet « Environnement et Énergie »", "https://www.debout-la-france.fr/projet/environnement-energie/", "2025-10-29")),
    m("CONSOMMATION", "Réformer l'octroi de mer en le remplaçant par la TVA sur les importations non concurrentes, reversée aux collectivités", False, src("Debout la France, projet « Outre-mer »", "https://www.debout-la-france.fr/projet/outre-mer/", "2026-11-02")),
    m("SOCIETES", "Taxer les bénéfices des multinationales au prorata de leur chiffre d'affaires en France (10 Md€), créer une taxe sur les données personnelles (5 Md€/an) et une taxe anti-dumping (5 Md€)", False, src("Debout la France, projet « Économie et finances »", "https://www.debout-la-france.fr/projet/economie-travail/", "2026-11-18")),
    m("SOCIETES", "Baisser le taux d'IS de 1 point par tranche de 5 % d'actionnariat salarié supplémentaire, dans la limite de 10 points", False, src("Debout la France, projet « Économie et finances »", "https://www.debout-la-france.fr/projet/economie-travail/", "2026-11-18")),
    m("SOCIETES", "Exonérer de forfait social les sommes versées au titre de la participation (coût 1 Md€)", False, src("Debout la France, projet « Économie et finances »", "https://www.debout-la-france.fr/projet/economie-travail/", "2026-11-18")),
    m("SOCIETES", "Accorder un crédit d'impôt production aux entreprises qui réinvestissent leurs bénéfices en France", False, src("Debout la France, projet « Produire en France »", "https://www.debout-la-france.fr/projet/produire-en-france/", "2026-11-16")),
    m("SOCIETES", "Exonérer de cotisations patronales un premier CDI de moins de 26 ans (3 mois) et l'embauche de chômeurs de longue durée (2 ans)", False, src("Debout la France, projet « Économie et finances »", "https://www.debout-la-france.fr/projet/economie-travail/", "2026-11-18")),
    m("SOCIETES", "Exonérer de cotisations patronales pendant deux ans l'embauche d'une personne avec un taux d'incapacité supérieur à 50 %", False, src("Debout la France, projet « Handicap »", "https://www.debout-la-france.fr/projet/handicap/", "2026-10-08")),
    m("SOCIETES", "Supprimer les cotisations sociales agricoles, compensées par une taxe sur la grande distribution", False, src("Debout la France, projet « Agriculture »", "https://www.debout-la-france.fr/projet/agriculture/", "2026-11-26")),
    m("SOCIETES", "Augmenter la TASCOM et affecter son produit à un fonds d'aide aux commerces de proximité en zone rurale", False, src("Debout la France, projet « Équilibre du territoire »", "https://www.debout-la-france.fr/projet/equilibre-territoire-monde-rural/", "2026-12-04")),
    m("SOCIETES", "Imposer la domiciliation fiscale et la facturation en France aux géants du numérique", False, src("Debout la France, projet « Intelligence artificielle »", "https://www.debout-la-france.fr/projet/intelligence-artificielle/", "2026-11-25")),
    m("SOCIETES", "Supprimer la taxe sur les véhicules de société produits en France", False, src("Debout la France, projet « Automobilistes et Motards »", "https://www.debout-la-france.fr/projet/transport-automobilistes/", "2026-10-15")),
    m("SOCIETES", "Réduire les cotisations patronales des entreprises labellisées « F-H » respectant l'égalité salariale", False, src("Debout la France, projet « Combat pour les femmes »", "https://www.debout-la-france.fr/projet/combat-pour-les-femmes/", "2026-02-16")),
    m("SOCIETES", "Supprimer les cotisations patronales sur les emplois à domicile", False, src("Debout la France, projet « Sport et Associations »", "https://www.debout-la-france.fr/projet/sport-associations/", "2024-02-05")),
    m("SOCIETES", "Porter la réduction d'impôt pour mécénat en faveur de l'AEFE à 80 % du don, plafonnée à 1 % du chiffre d'affaires", False, src("Debout la France, projet « Français de l'étranger »", "https://www.debout-la-france.fr/projet/francais-de-l-etranger/", "2026-11-26")),
    m("SOCIETES", "Réduire les cotisations Urssaf des médecins s'installant dans les déserts médicaux", False, src("Debout la France, projet « Santé »", "https://www.debout-la-france.fr/projet/sante/", "2024-02-05")),
    m("PRODUCTION", "Baisser les impôts de production (3,2 % du PIB), pour environ 5 Md€ par an", False, src("Debout la France, « Programme et plan de financement économique » (PDF, mis en ligne en novembre 2026, date exacte non indiquée)", "https://www.debout-la-france.fr/wp-content/uploads/2026/11/Programme-et-plan-de-financement-economique.pdf", "2026-12-03")),
    m("CONSOMMATION", "Arrêter la hausse de la CSPE et réaffecter 4 Md€ : 3 Md€ à l'isolation des logements, 1 Md€ au nucléaire et aux déchets", False, src("Debout la France, projet « Environnement et Énergie »", "https://www.debout-la-france.fr/projet/environnement-energie/", "2025-10-29")),
    m("CONSOMMATION", "Financer les associations de protection animale par une taxe sur les importations d'animaux", False, src("Debout la France, projet « Environnement et Énergie »", "https://www.debout-la-france.fr/projet/environnement-energie/", "2025-10-29")),
    m("SOCIETES", "Créer un bonus fiscal pour l'écoconception", False, src("Debout la France, projet « Environnement et Énergie »", "https://www.debout-la-france.fr/projet/environnement-energie/", "2025-10-29")),
    m("PATRIMOINE", "Créer un bonus fiscal pour construire sur des sols déjà artificialisés ou réhabiliter l'existant", False, src("Debout la France, projet « Environnement et Énergie »", "https://www.debout-la-france.fr/projet/environnement-energie/", "2025-10-29")),
    m("SOCIETES", "Alléger les charges des entreprises qui proposent des horaires compatibles avec la vie familiale", False, src("Debout la France, projet « Famille »", "https://www.debout-la-france.fr/projet/famille/", "2026-12-04")),
    m("PATRIMOINE", "Accorder un avantage fiscal aux bailleurs louant à des familles avec enfants des logements vacants transformés en logements familiaux", False, src("Debout la France, projet « Famille »", "https://www.debout-la-france.fr/projet/famille/", "2026-12-04")),
    m("SOCIETES", "Recentrer la défiscalisation outre-mer sur le logement, le numérique, le tourisme, les énergies renouvelables, la pêche et la R&D marine", False, src("Debout la France, projet « Outre-mer »", "https://www.debout-la-france.fr/projet/outre-mer/", "2026-11-02"))])
TOUT = {k: "Suppression de la fiscalité annoncée sans détail" for k in ["SALAIRE", "IMPOT_REVENU", "PATRIMOINE", "SUCCESSION", "IMPOT_SOCIETES", "PRODUCTION"]}
cand("durif", nc=TOUT, mesures=[m("REVENU", "« Fiscalité supprimée », sans impôts précisés ni remplacement", False, pt("Programme « Zéro Défaut »", "2026-09-15"))])
cand("egger")
S_GLU = pt("AFP via Public Sénat", "2026-11-09")
cand("glucksmann", {"topFortunes": v([{"threshold": 1e8, "rate": .05}], S_GLU)},
     {"SALAIRE": "Baisse de la CSG sur les salaires annoncée sans taux", "SUCCESSION": "Taux marginal relevé de 45 % à 50 % au-delà de 2 M€ selon la presse, sans barème complet publié"}, [
    m("REVENU", "Rendre la CSG progressive pour les salariés jusqu'à 4 000 € net par mois : gain de 85 à 150 € net par mois selon le salaire, au 1er septembre 2027, financé par la taxation des gros héritages", False, src("Echos Plus, « Raphaël Glucksmann promet de baisser la CSG sur les salaires » (meeting de Paris du 06/12/2026)", "https://echosplus.com/2026/12/07/presidentielle-2027-raphael-glucksmann-promet-de-baisser-la-csg-sur-les-salaires/", "2026-12-07")),
    m("REVENU", "Rendre la CSG progressive, sur le modèle du contre-budget socialiste, pour rapprocher le net du brut", False, src("Public Sénat, « Présidentielle : que proposent les candidats pour augmenter les salaires ? »", "https://www.publicsenat.fr/actualites/economie/presidentielle-que-proposent-les-candidats-pour-augmenter-les-salaires", "2026-10-30")),
    m("PATRIMOINE", "Hausser les droits de succession sur le 1 % des plus gros héritages (au-delà de 2 M€) pour 15 Md€ affectés aux salaires nets", False, src("Upside, chiffres de l'équipe de campagne : « Glucksmann veut lever 15 milliards sur les gros héritages »", "https://www.upside24.com/articles/glucksmann-veut-lever-15-milliards-sur-les-gros-heritages-pour-baisser-la-csg-de-370207", "2026-10-12")),
    m("PATRIMOINE", "Porter le taux marginal des droits de succession de 45 % à 50 %", False, src("Le JDD, « Présidentielle : la bataille de l'héritage est relancée »", "https://www.lejdd.fr/economie/presidentielle-la-bataille-de-lheritage-est-relancee-184131", "2026-09-22")),
    m("PATRIMOINE", "Taxer au décès les plus-values latentes sur les actions jamais cédées", False, src("Upside, chiffres de l'équipe de campagne : « Glucksmann veut lever 15 milliards sur les gros héritages »", "https://www.upside24.com/articles/glucksmann-veut-lever-15-milliards-sur-les-gros-heritages-pour-baisser-la-csg-de-370207", "2026-10-12")),
    m("PATRIMOINE", "Réformer le pacte Dutreil pour cibler les transmissions effectives d'entreprises, hors PME de moins de 60 M€ de CA", False, src("Upside, chiffres de l'équipe de campagne : « Glucksmann veut lever 15 milliards sur les gros héritages »", "https://www.upside24.com/articles/glucksmann-veut-lever-15-milliards-sur-les-gros-heritages-pour-baisser-la-csg-de-370207", "2026-10-12")),
    m("PATRIMOINE", "Contribution exceptionnelle climat de 5 % sur les patrimoines de plus de 100 M€, une seule année (50 Md€ attendus), versée à un fonds climat", True, src("Public Sénat, « Raphaël Glucksmann met 200 milliards sur la table… »", "https://www.publicsenat.fr/actualites/politique/presidentielle-2027-raphael-glucksmann-met-200-milliards-sur-la-table-et-invite-le-senat-a-voter-en-faveur-dune-future-republique-ecologique", "2026-11-09")),
    m("PATRIMOINE", "Effort fiscal ciblant les très hauts patrimoines ; rééquilibrer la taxation du travail, du capital, de l'héritage et des retraites", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème economie", "https://votons-2027.fr/candidats/glucksmann/programme/economie", "2026-12-03")),
    m("PATRIMOINE", "Fiscalité progressive sur la vacance longue des logements", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème economie", "https://votons-2027.fr/candidats/glucksmann/programme/economie", "2026-12-03")),
    m("SOCIETES", "Défendre une taxe européenne sur les superprofits pétroliers et gaziers", False, src("Livret de campagne « Révolution pour sortir des énergies fossiles : les premiers 100 jours » (glucks2027.fr)", "https://glucks2027.fr/wp-content/uploads/2026/11/livret_progr_revolution_ecologique_2027.pdf", "2026-11-09")),
    m("SOCIETES", "Mécanisme automatique de taxation des superprofits des multinationales et des profiteurs de guerre", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème economie", "https://votons-2027.fr/candidats/glucksmann/programme/economie", "2026-12-03")),
    m("SOCIETES", "Supprimer les niches et avantages fiscaux inefficaces, notamment ceux des grandes entreprises et des ultra-riches", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème economie", "https://votons-2027.fr/candidats/glucksmann/programme/economie", "2026-12-03")),
    m("SOCIETES", "Plafonner le crédit d'impôt recherche des grands groupes et le recentrer sur PME, ETI industrielles et jeunes entreprises innovantes", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème education", "https://votons-2027.fr/candidats/glucksmann/programme/education", "2026-12-03")),
    m("SOCIETES", "Augmenter la taxe sur les géants du numérique (taxe GAFAM)", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème institutions", "https://votons-2027.fr/candidats/glucksmann/programme/institutions", "2026-12-03")),
    m("SOCIETES", "Créer une « taxe Amazon » sur les grandes plateformes de commerce en ligne", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème economie", "https://votons-2027.fr/candidats/glucksmann/programme/economie", "2026-12-03")),
    m("SOCIETES", "Contribution solidaire sur les transferts sportifs au-delà d'un seuil européen", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème institutions", "https://votons-2027.fr/candidats/glucksmann/programme/institutions", "2026-12-03")),
    m("PRODUCTION", "Exonérer de charges le premier contrat dans le sport féminin et le parasport", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème institutions", "https://votons-2027.fr/candidats/glucksmann/programme/institutions", "2026-12-03")),
    m("CONSOMMATION", "Supprimer l'exonération de taxe sur le carburant des vols intérieurs et hausser la taxe sur les billets d'avion dans les 100 jours", False, src("Livret de campagne « Révolution pour sortir des énergies fossiles : les premiers 100 jours » (glucks2027.fr)", "https://glucks2027.fr/wp-content/uploads/2026/11/livret_progr_revolution_ecologique_2027.pdf", "2026-11-09")),
    m("CONSOMMATION", "Supprimer les exonérations de TVA et de taxe sur le kérosène", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème climat", "https://votons-2027.fr/candidats/glucksmann/programme/climat", "2026-12-03")),
    m("CONSOMMATION", "Taxer la consommation ostentatoire : jets privés, yachts et SUV", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème climat", "https://votons-2027.fr/candidats/glucksmann/programme/climat", "2026-12-03")),
    m("CONSOMMATION", "Taxer les camions étrangers circulant en France", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème climat", "https://votons-2027.fr/candidats/glucksmann/programme/climat", "2026-12-03")),
    m("CONSOMMATION", "Moratoire sur les hausses de taxes sur l'électricité ; annuler la hausse de 2024", False, src("Livret de campagne « Révolution pour sortir des énergies fossiles : les premiers 100 jours » (glucks2027.fr)", "https://glucks2027.fr/wp-content/uploads/2026/11/livret_progr_revolution_ecologique_2027.pdf", "2026-11-09")),
    m("CONSOMMATION", "Renforcer la taxation des boissons trop sucrées", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème sante", "https://votons-2027.fr/candidats/glucksmann/programme/sante", "2026-12-03")),
    m("CONSOMMATION", "Supprimer les niches fiscales polluantes", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème climat", "https://votons-2027.fr/candidats/glucksmann/programme/climat", "2026-12-03")),
    m("CONSOMMATION", "Outre-mer : affecter une part de l'octroi de mer à l'investissement local, avec un seuil minimum", False, src("Projet de Place publique « L'Acte I », via votons-2027.fr (agrégateur ; PDF original non lisible), thème economie", "https://votons-2027.fr/candidats/glucksmann/programme/economie", "2026-12-03"))])
cand("kazib")
cand("labib", nc={"PATRIMOINE": "Prélèvements sur les actionnaires et les milliardaires non chiffrés"}, mesures=[
    m("REVENU", "Refuser la baisse ou la suppression des cotisations sociales et augmenter le brut et le super-brut avec les salaires", False, src("NPA-R, « Intervention de Selma Labib à la fête de l'Humanité 2026 » (discours du 12/09/2026)", "https://npa-revolutionnaires.org/articles/intervention-de-selma-labib-a-la-fete-de-lhumanite-2026", "2026-09-15")),
    m("PATRIMOINE", "Faire payer en premier les actionnaires et les milliardaires pour financer les mesures sociales ; taxe Zucman de 2 % jugée insuffisante", False, src("NPA-R, « Intervention de Selma Labib au meeting du 28 novembre » (texte et vidéo)", "https://npa-revolutionnaires.org/articles/meeting-de-lancement-de-campagne-de-selma-labib-conductrice-de-bus-et-candidate-du-npa-r", "2026-11-30")),
    m("SOCIETES", "Refuser la suppression de la contribution sur les bénéfices des grands groupes", False, src("NPA-R, « Intervention de Selma Labib à la fête de l'Humanité 2026 » (discours du 12/09/2026)", "https://npa-revolutionnaires.org/articles/intervention-de-selma-labib-a-la-fete-de-lhumanite-2026", "2026-09-15"))])
cand("lalanne", mesures=[
    m("CONSOMMATION", "Baisser fortement les taxes sur les carburants", False, src("Le Projet 2027, site de campagne Dieudo Lalanne 2027 (non daté)", "https://dieudolalanne2027.com/programme", "2026-12-03")),
    m("REVENU", "Baisser fortement les impôts (impôts visés non précisés)", False, src("Le Projet 2027, site de campagne Dieudo Lalanne 2027 (non daté)", "https://dieudolalanne2027.com/programme", "2026-12-03")),
    m("PRODUCTION", "Baisser fortement les charges des TPE/PME et des artisans", False, src("Le Projet 2027, site de campagne Dieudo Lalanne 2027 (non daté)", "https://dieudolalanne2027.com/programme", "2026-12-03"))])
S_LP_L = pt("Livret « La France entreprend »")
S_LP_B = pt("Contre-budget RN 2026")
S_LP_JF = src("LCP, mesures jeunes et familles du contre-budget RN 2027, 06/10/2026", "https://lcp.fr/actualites/permis-de-conduire-gratuit-exoneration-d-impot-jusqu-a-30-ans-co", "2026-10-06")
S_LP_LCI = src("Politique Matin, entretien LCI du 25/11/2026", "https://www.politiquematin.fr/marine-le-pen-lci-salaires-cotisations-petits-patrons-25-novembre-2026", "2026-11-25")
cand("le-pen", {
    "irExemptUnderAge": v({"age": 30}, S_LP_L),
    "qfFullShareSecondChild": v(True, S_LP_JF),
    "youngFounderExemptionYears": v(5, S_LP_L)},
    {"PATRIMOINE": "IFI remplacé par un impôt sur la fortune financière sans barème publié",
     "PRODUCTION": "Baisse de 16,2 Md€ répartie entre CFE, CVAE et C3S, sans taux par impôt",
     "IMPOT_SOCIETES": "Impôt sur les sociétés à cinq tranches, sans taux ni seuils publiés"}, [
    m("SOCIETES", "Impôt sur les sociétés progressif à cinq tranches, à recettes constantes : baisse pour les PME, hausse pour les ETI et grandes entreprises ; surtaxe des grands groupes supprimée ; taux et seuils non publiés", False,
      src("Légifiscal, proposition RN d'IS à cinq tranches (débat LCI), 27/11/2026", "https://www.legifiscal.fr/actualites-fiscales/4748-proposition-rn-bareme-progressif-is-5-t", "2026-11-27")),
    m("REVENU", "Exonération d'impôt sur le revenu pour les moins de 30 ans, jusqu'à quatre fois le Smic (2 Md€ par an) ; l'app l'applique au salaire du déclarant, sans le plafond", True, S_LP_JF),
    m("REVENU", "Part fiscale pleine dès le deuxième enfant (3,5 Md€ en 2027) ; barème de l'impôt et CSG indexés sur l'inflation", True, S_LP_JF),
    m("PATRIMOINE", "Impôt sur la fortune financière remplaçant l'IFI (résidence principale, biens professionnels exclus)", False, S_LP_B),
    m("PATRIMOINE", "Transmission d'entreprise exonérée contre une détention de 10 ans", False, S_LP_L),
    m("SOCIETES", "Exonération d'IS pendant cinq ans pour les entreprises créées par un moins de 30 ans", True, S_LP_L),
    m("PRODUCTION", "Baisse des impôts de production de 16,2 Md€ (CFE 8,8 ; CVAE 2,6 ; C3S 4,8)", False, S_LP_B),
    m("SOCIETES", "Taxation à 33 % des profits exceptionnels en période de crise ; taxe sur les rachats d'actions", False, S_LP_L),
    m("CONSOMMATION", "TVA ramenée de 20 % à 5,5 % sur l'électricité, le gaz, le fioul et les carburants ; TVA à 0 % sur cent produits de première nécessité", False, S_LP_LCI),
    m("PRODUCTION", "Supprimer la cotisation foncière des entreprises (gain estimé à 3 Md€ pour les petites entreprises) ; périmètre exact non précisé, l'app ne la modélise pas encore", False, S_LP_LCI),
    m("REVENU", "Rétablir entièrement l'abattement de 10 % sur les pensions de retraite (plafond actuel 4 439 €), par un amendement au projet de loi de finances 2027", False,
      src("LCP, « Budget 2027 : après le recours au 49.3, Marine Le Pen met la pression… »", "https://lcp.fr/actualites/budget-2027-apres-le-recours-au-493-marine-le-pen-met-la-pression-sur-le-gouvernement-au", "2026-12-08")),
    m("PATRIMOINE", "Ramener de 30 à 15 ans le délai d'exonération totale des plus-values immobilières", False, src("Journal de l'Agence, « Congrès de la FNAIM : les candidats à la présidentielle dévoilent leurs propositions logement » ; position du RN présentée par J.-P. Tanguy", "https://www.journaldelagence.com/1415225-congres-de-la-fnaim-les-candidats-a-la-presidentielle-devoilent-leurs-propositions-logement", "2026-12-08")),
    m("PATRIMOINE", "Relever de 100 000 € à 150 000 € l'abattement sur les donations", False, src("Journal de l'Agence, « Congrès de la FNAIM : les candidats à la présidentielle dévoilent leurs propositions logement » ; position du RN présentée par J.-P. Tanguy", "https://www.journaldelagence.com/1415225-congres-de-la-fnaim-les-candidats-a-la-presidentielle-devoilent-leurs-propositions-logement", "2026-12-08")),
    m("REVENU", "Geler pendant cinq ans les cotisations sur les hausses de salaire de 10 % décidées par l'employeur, jusqu'à trois Smic", False, src("Économie Matin, « Hausse de salaire de 10 % sur LCI : en quoi consiste le gel de cotisations proposé par Marine Le Pen ? »", "https://www.economiematin.fr/?p=244478", "2026-11-25")),
    m("REVENU", "Généraliser la demi-part fiscale pour les veuves et veufs (1 Md€)", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01")),
    m("REVENU", "Ramener le prélèvement forfaitaire unique à 30 % en annulant la hausse de 1,4 point (1,5 Md€)", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01")),
    m("PATRIMOINE", "Exonérer de droits de succession l'immobilier transmis jusqu'à 300 000 € (1,2 Md€)", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01")),
    m("PATRIMOINE", "Aligner les donations des grands-parents sur celles des parents : 100 000 € par enfant tous les dix ans (0,5 Md€)", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01")),
    m("PATRIMOINE", "Supprimer les droits de succession sur la transmission des exploitations agricoles", False, src("Terre-net, « Cinq visions politiques de l'agriculture présentées au congrès des JA » (RN représenté par J.-P. Tanguy)", "https://www.terre-net.fr/jeunes-agriculteurs/article/899501/cinq-visions-politiques-de-l-agriculture-presentees-au-congres-des-ja", "2026-06-05")),
    m("CONSOMMATION", "Ramener la TICPE sur les carburants à son niveau de 2017 (3,9 Md€)", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01")),
    m("CONSOMMATION", "Taxer à 14 % les transferts d'argent vers les pays tiers (1,92 Md€ de recettes estimées)", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01")),
    m("CONSOMMATION", "Réformer le malus automobile en le calculant sur l'ensemble de la chaîne de fabrication du véhicule", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01")),
    m("CONSOMMATION", "Recentrer l'octroi de mer sur les produits concurrents de la production locale, avec compensation des collectivités (1,8 Md€)", False, src("Outremers360, « Présidentielle 2027 : Marine Le Pen présente son projet pour les Outre-mer… » (conférence du 27/11/2026)", "https://outremers360.com/bassin-atlantique-appli/presidentielle-2027-marine-le-pen-presente-son-projet-pour-les-outre-mer-structure-autour-de-la-vie-chere-de-la-securite-et-de-la-souverainete-maritime", "2026-11-27")),
    m("CONSOMMATION", "Créer un timbre sur les visas touristiques (0,1 Md€)", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01")),
    m("SOCIETES", "Instaurer une taxe de 1 000 € par an pour l'embauche d'un salarié extra-européen (1 Md€ de recettes estimées)", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01")),
    m("SOCIETES", "Créer un mécanisme de correction de l'IS assis sur le chiffre d'affaires (3,75 Md€) et une taxe sur les superdividendes (0,75 Md€)", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01")),
    m("SOCIETES", "Faire contribuer les grands acteurs du numérique au financement des réseaux (0,3 Md€)", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01")),
    m("SOCIETES", "Créer un suramortissement pour l'investissement industriel et agricole (2,1 Md€)", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01")),
    m("SOCIETES", "Rétablir en outre-mer des dispositifs ciblés de défiscalisation de l'investissement (lois Pons, Girardin)", False, src("Outremers360, « Présidentielle 2027 : Marine Le Pen présente son projet pour les Outre-mer… » (conférence du 27/11/2026)", "https://outremers360.com/bassin-atlantique-appli/presidentielle-2027-marine-le-pen-presente-son-projet-pour-les-outre-mer-structure-autour-de-la-vie-chere-de-la-securite-et-de-la-souverainete-maritime", "2026-11-27")),
    m("PRODUCTION", "Supprimer l'exonération de taxe foncière des éoliennes et relever la taxe sur l'éolien en mer (0,2 Md€)", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01")),
    m("PRODUCTION", "Créer une redevance d'accès au marché historique de l'électricité et du gaz (0,8 Md€)", False, src("Groupe RN à l'Assemblée nationale, dossier « Contre-budget 2027 » (PDF)", "https://back.deputes-rn.fr/wp-content/uploads/2026/10/GRN-CONTRE-BUDGET-2027-DOSSIER.pdf", "2026-10-01"))])
S_LIS = src("Programme de David Lisnard (L'Hémicycle)", "https://lhemicycle.com/candidat/david-lisnard/", "2026-11-21")
S_LIS_IS = src("Nouvelle Énergie, FAQ « Quel candidat veut baisser les impôts ? » (cite une tribune au JDD du 9/11/2024)", "https://www.unenouvelleenergie.fr/questions/quel-candidat-veut-baisser-les-impots/", "2026-11-27")
S_LIS_PROG = src("Programme Nouvelle Énergie, axe « Réussir une nouvelle ambition française » (non daté)", "https://www.unenouvelleenergie.fr/notre-programme/reussir-une-nouvelle-ambition-francaise/", "2026-12-03")
S_LIS_M = pt("Meeting de Paris", "2026-01-21")
S_LIS_NE = src("Nouvelle Énergie, « Quel candidat à la présidentielle 2027 veut supprimer les droits de succession ? » (reprend un message de David Lisnard du 10/11/2026), mis à jour le 27/11/2026",
               "https://www.unenouvelleenergie.fr/questions/quel-candidat-veut-supprimer-les-droits-de-succession/", "2026-11-27")
cand("lisnard", {
    "qfCap": v({"cap": None}, S_LIS_PROG),
    "corporateTax": v({"rate": .20, "reducedRate": .15, "reducedCeiling": 42500, "reducedMaxTurnover": 10000000}, S_LIS_IS),
    "c3s": v(None, S_LIS_M), "cvae": v(None, S_LIS),
    "wealthTax": v(None, S_LIS_NE), "inheritance": v({"abolished": True, "childAllowance": 100000, "brackets": SUCC}, S_LIS_NE)},
    {"SALAIRE": "Alignement de la CSG des actifs sur celle des retraités sans taux arrêté"}, [
    m("REVENU", "Déplafonnement du quotient familial", True, S_LIS_PROG),
    m("REVENU", "Baisser la CSG des actifs au niveau de celle des retraités (taux cités : 9,2 % et 6,6 %)", False, src("Nouvelle Énergie, FAQ « Quel candidat veut que le travail paie plus que l'assistanat ? »", "https://www.unenouvelleenergie.fr/questions/quel-candidat-veut-que-le-travail-paie-plus-que-l-assistanat/", "2026-10-16")),
    m("SOCIETES", "Abaisser l'impôt sur les sociétés de 25 % à 20 %, avec une part de 0 à 5 points modulable par les collectivités" + " ; l'app applique 20 %", True, S_LIS_IS),
    m("PRODUCTION", "Impôts de production divisés par deux ; suppression de la C3S et de la CVAE (« le cas échéant » pour la CVAE en janvier)", True, S_LIS_M),
    m("PATRIMOINE", "Transmission des entreprises libérée des droits de succession", False, pt("Benfeld", "2026-09-25")),
    m("PATRIMOINE", "« Supprimer les droits de mutation, l'IFI et les droits de succession en ligne directe » : l'app supprime l'IFI et les droits de succession des enfants", True, S_LIS_NE),
    m("PATRIMOINE", "Suppression des droits de mutation (« frais de notaire ») : non modélisée par l'app", False, S_LIS_NE),
    m("REVENU", "Baisser les cotisations patronales et salariales de 120 Md€ (60 % des économies), soit environ 250 € net par mois pour un revenu médian de 2 500 €", False, src("Nouvelle Énergie, FAQ « Que propose David Lisnard pour le pouvoir d'achat ? » (meetings Saint-Raphaël 3/07, Benfeld 25/09/2026)", "https://www.unenouvelleenergie.fr/questions/que-propose-david-lisnard-pour-le-pouvoir-d-achat/", "2026-11-27")),
    m("REVENU", "Plafonner à 22 % la taxation des revenus du capital, avec engagement de stabilité", False, src("Nouvelle Énergie, « Pépites françaises, carcans français : David Lisnard veut libérer l'innovation »", "https://www.unenouvelleenergie.fr/pepites-francaises-carcans-francais-david-lisnard-veut-liberer-linnovation/", "2026-05-29")),
    m("REVENU", "Instaurer une flat tax de 25 % sur les revenus du capital, loyers compris, avec option pour le barème", False, src("SeLoger Edito, « Présidentielles : focus sur les propositions de David Lisnard pour le logement » (reprend un entretien au Figaro)", "https://edito.seloger.com/actualites/presidentielles/presidentielles-focus-propositions-de-david-lisnard-logement-article", "2026-11-19")),
    m("REVENU", "Exonérer de cotisations patronales les particuliers employeurs au niveau du Smic", False, src("Programme Nouvelle Énergie, axe « Réussir une nouvelle ambition française » (non daté)", "https://www.unenouvelleenergie.fr/notre-programme/reussir-une-nouvelle-ambition-francaise/", "2026-12-03")),
    m("REVENU", "Instaurer des charges patronales négatives pour l'embauche d'allocataires du RSA depuis plus de 2 ans", False, src("Programme Nouvelle Énergie, axe « Réussir une nouvelle ambition française » (non daté)", "https://www.unenouvelleenergie.fr/notre-programme/reussir-une-nouvelle-ambition-francaise/", "2026-12-03")),
    m("REVENU", "Exonérer d'impôt les heures supplémentaires des soignants et réduire les prélèvements sociaux des médecins libéraux leurs 5 premières années", False, src("Nouvelle Énergie, Livret Santé (PDF, 2026, non daté précisément)", "https://nouvelle-energie-media-prod.s3.fr-par.scw.cloud/media/legacy/2026/05/Livret-Sante-Nouvelle-Energie.pdf", "2026-12-03")),
    m("REVENU", "Relever de 3,91 € à 50 € d'intérêts le seuil de déclaration IFU", False, src("votons-2027.fr, thème Économie (agrégateur citant le Livre noir de la bureaucratie de Nouvelle Énergie, non daté)", "https://votons-2027.fr/candidats/lisnard/programme/economie", "2026-12-03")),
    m("REVENU", "Élargir l'amortissement fiscal des bailleurs et leur ouvrir une option pour la TVA", False, src("SeLoger Edito, « Présidentielles : focus sur les propositions de David Lisnard pour le logement » (reprend un entretien au Figaro)", "https://edito.seloger.com/actualites/presidentielles/presidentielles-focus-propositions-de-david-lisnard-logement-article", "2026-11-19")),
    m("PATRIMOINE", "Supprimer l'IFI et le remplacer par une taxe foncière fondée sur des valeurs de marché actualisées", False, src("votons-2027.fr, thème Économie (agrégateur citant le Livre noir de la bureaucratie de Nouvelle Énergie, non daté)", "https://votons-2027.fr/candidats/lisnard/programme/economie", "2026-12-03")),
    m("PATRIMOINE", "Imposer l'usufruitier sur la valeur de l'usufruit", False, src("votons-2027.fr, thème Économie (agrégateur citant le Livre noir de la bureaucratie de Nouvelle Énergie, non daté)", "https://votons-2027.fr/candidats/lisnard/programme/economie", "2026-12-03")),
    m("PATRIMOINE", "Exonérer automatiquement de taxe sur les logements vacants pendant des travaux autorisés", False, src("votons-2027.fr, thème Économie (agrégateur citant le Livre noir de la bureaucratie de Nouvelle Énergie, non daté)", "https://votons-2027.fr/candidats/lisnard/programme/economie", "2026-12-03")),
    m("PATRIMOINE", "Exonérer de plus-values la cession de patientèle en zone sous-dense", False, src("Nouvelle Énergie, Livret Santé (PDF, 2026, non daté précisément)", "https://nouvelle-energie-media-prod.s3.fr-par.scw.cloud/media/legacy/2026/05/Livret-Sante-Nouvelle-Energie.pdf", "2026-12-03")),
    m("SOCIETES", "Exonérer les entreprises nouvelles de CFE et de cotisations Urssaf 12 mois, puis cotisations sur revenus réels sans assiette minimale avant la 3e année", False, src("votons-2027.fr, thème Économie (agrégateur citant le Livre noir de la bureaucratie de Nouvelle Énergie, non daté)", "https://votons-2027.fr/candidats/lisnard/programme/economie", "2026-12-03")),
    m("SOCIETES", "Exonérer de plus-values les cessions à des structures de reprise par les salariés", False, src("votons-2027.fr, thème Économie (agrégateur citant le Livre noir de la bureaucratie de Nouvelle Énergie, non daté)", "https://votons-2027.fr/candidats/lisnard/programme/economie", "2026-12-03")),
    m("SOCIETES", "Transférer vers la valeur ajoutée les charges fiscales et sociales non contributives des exploitations agricoles", False, src("Nouvelle Énergie, Les Carnets 2026 : Agriculture (PDF, non daté précisément)", "https://nouvelle-energie-media-prod.s3.fr-par.scw.cloud/media/legacy/2026/06/AGRICULTURE.pdf", "2026-12-03")),
    m("PRODUCTION", "Baisser les impôts de production de 40 Md€, en commençant par la C3S", False, src("Nouvelle Énergie, FAQ « Que ferait David Lisnard des 200 milliards d'économies ? »", "https://www.unenouvelleenergie.fr/questions/que-ferait-david-lisnard-des-200-milliards-d-economies/", "2026-11-27")),
    m("PRODUCTION", "Supprimer les impôts de production agricoles", False, src("Nouvelle Énergie, Les Carnets 2026 : Agriculture (PDF, non daté précisément)", "https://nouvelle-energie-media-prod.s3.fr-par.scw.cloud/media/legacy/2026/06/AGRICULTURE.pdf", "2026-12-03")),
    m("PRODUCTION", "Exonérer de CFE les médecins libéraux installés en zone sous-dense", False, src("Nouvelle Énergie, Livret Santé (PDF, 2026, non daté précisément)", "https://nouvelle-energie-media-prod.s3.fr-par.scw.cloud/media/legacy/2026/05/Livret-Sante-Nouvelle-Energie.pdf", "2026-12-03")),
    m("PRODUCTION", "Étudier un partage local/national de l'IS dans le cadre de la réforme de la fiscalité locale", False, src("Programme Nouvelle Énergie, axe « Réussir une nouvelle ambition française » (non daté)", "https://www.unenouvelleenergie.fr/notre-programme/reussir-une-nouvelle-ambition-francaise/", "2026-12-03")),
    m("CONSOMMATION", "Baisser de façon ciblée et temporaire les surtaxes sur les carburants (secteurs exposés)", False, src("Nouvelle Énergie, FAQ « Quel candidat veut faire baisser le prix du carburant ? »", "https://www.unenouvelleenergie.fr/questions/quel-candidat-veut-faire-baisser-le-prix-du-carburant/", "2026-10-16")),
    m("CONSOMMATION", "Créer une taxe forfaitaire par livraison à domicile du e-commerce, finançant un abattement de fiscalité locale des commerces", False, src("Nouvelle Énergie, FAQ « Quel candidat défend les commerçants et les artisans ? »", "https://www.unenouvelleenergie.fr/questions/quel-candidat-defend-les-commercants-et-les-artisans/", "2026-10-16")),
    m("CONSOMMATION", "Taxer la pollution selon le principe pollueur-payeur à prélèvement total constant, avec redistribution", False, src("Programme Nouvelle Énergie, axe « Générer un renouveau civique » (non daté)", "https://www.unenouvelleenergie.fr/notre-programme/generer-un-renouveau-civique/", "2026-12-03")),
    m("CONSOMMATION", "Étudier une TVA « compétitivité/relocalisation » compensée par une baisse des charges (question ouverte)", False, src("Programme Nouvelle Énergie, axe « Réussir une nouvelle ambition française » (non daté)", "https://www.unenouvelleenergie.fr/notre-programme/reussir-une-nouvelle-ambition-francaise/", "2026-12-03")),
    m("PRODUCTION", "Réformer la fiscalité locale pour donner aux collectivités un intérêt financier à accueillir des usines", False, src("Nouvelle Énergie, « Face à France Industrie, David Lisnard présente ses propositions pour refaire de la France une grande puissance industrielle »", "https://www.unenouvelleenergie.fr/face-a-france-industrie-david-lisnard-presente-ses-propositions-pour-refaire-de-la-france-une-grande-puissance-industrielle/", "2026-12-04")),
    m("PATRIMOINE", "Reprendre la piste d'une contribution territoriale universelle (AMF) rapprochant les contributions des habitants des dépenses communales, à prélèvement global constant ; assiette et taux non définis", False, src("Économie Matin, « Fiscalité locale : David Lisnard veut rapprocher les habitants des dépenses des communes »", "https://www.economiematin.fr/?p=244114", "2026-11-23"))])
cand("markovic", mesures=[
    m("CONSOMMATION", "Moduler la TVA selon l'origine des produits : 0 % sur les produits végétaux, 20 % sur les produits alimentaires d'origine animale, 30 % sur les produits animaux non alimentaires", False, src("Programme national du Parti animaliste « Sauver les animaux et nous sauver nous-mêmes » (rédigé en 2022, présenté sur le site comme « Notre programme national » ; pas un programme présidentiel 2027)", "https://parti-animaliste.fr/programme-legislatives", "2026-09-04")),
    m("CONSOMMATION", "Appliquer une TVA majorée aux produits d'origine animale à fort impact écologique et aux produits hors UE", False, src("Programme national du Parti animaliste « Sauver les animaux et nous sauver nous-mêmes » (rédigé en 2022, présenté sur le site comme « Notre programme national » ; pas un programme présidentiel 2027)", "https://parti-animaliste.fr/programme-legislatives", "2026-09-04")),
    m("CONSOMMATION", "Instaurer une TVA à 0 % sur les produits 100 % recyclés et fabriqués en France", False, src("Programme national du Parti animaliste « Sauver les animaux et nous sauver nous-mêmes » (rédigé en 2022, présenté sur le site comme « Notre programme national » ; pas un programme présidentiel 2027)", "https://parti-animaliste.fr/programme-legislatives", "2026-09-04")),
    m("CONSOMMATION", "Taxer les produits importés issus de l'élevage intensif ou industriel à un taux intégrant leurs externalités négatives", False, src("Programme national du Parti animaliste « Sauver les animaux et nous sauver nous-mêmes » (rédigé en 2022, présenté sur le site comme « Notre programme national » ; pas un programme présidentiel 2027)", "https://parti-animaliste.fr/programme-legislatives", "2026-09-04")),
    m("SOCIETES", "Exonérer de charges pendant 2 ans les entreprises innovantes dans les alternatives végétales", False, src("Programme national du Parti animaliste « Sauver les animaux et nous sauver nous-mêmes » (rédigé en 2022, présenté sur le site comme « Notre programme national » ; pas un programme présidentiel 2027)", "https://parti-animaliste.fr/programme-legislatives", "2026-09-04")),
    m("REVENU", "Prendre en compte les animaux identifiés dans le quotient familial, avec un plafond par foyer", False, src("Programme national du Parti animaliste « Sauver les animaux et nous sauver nous-mêmes » (rédigé en 2022, présenté sur le site comme « Notre programme national » ; pas un programme présidentiel 2027)", "https://parti-animaliste.fr/programme-legislatives", "2026-09-04")),
    m("REVENU", "Créer un crédit d'impôt pour le bénévolat associatif en protection animale", False, src("Programme national du Parti animaliste « Sauver les animaux et nous sauver nous-mêmes » (rédigé en 2022, présenté sur le site comme « Notre programme national » ; pas un programme présidentiel 2027)", "https://parti-animaliste.fr/programme-legislatives", "2026-09-04")),
    m("REVENU", "Créer un crédit d'impôt pour l'adaptation des clôtures au passage de la faune", False, src("Programme national du Parti animaliste « Sauver les animaux et nous sauver nous-mêmes » (rédigé en 2022, présenté sur le site comme « Notre programme national » ; pas un programme présidentiel 2027)", "https://parti-animaliste.fr/programme-legislatives", "2026-09-04")),
    m("PATRIMOINE", "Exonérer de droits de mutation les legs aux associations de protection animale", False, src("Programme national du Parti animaliste « Sauver les animaux et nous sauver nous-mêmes » (rédigé en 2022, présenté sur le site comme « Notre programme national » ; pas un programme présidentiel 2027)", "https://parti-animaliste.fr/programme-legislatives", "2026-09-04"))])
cand("mathieu")
S_LFI = pt("Budget LFI du 14/10/2026 et « L'Avenir en commun »", "2026-10-14")
cand("melenchon", nc={
    "SALAIRE": "CSG progressive à 14 tranches sans barème publié",
    "IMPOT_REVENU": "Barème à 14 tranches annoncé sans seuils ni taux publiés",
    "PATRIMOINE": "ISF rétabli sans barème publié",
    "SUCCESSION": "Hausse des droits sur les plus hauts patrimoines sans barème publié",
    "IMPOT_SOCIETES": "IS progressif sans taux publiés",
    "PRODUCTION": "CVAE rétablie pour les plus grandes entreprises sans taux"}, mesures=[
    m("REVENU", "Impôt sur le revenu à 14 tranches ; CSG progressive ; fin du quotient conjugal, crédit d'impôt par enfant ; fin de la flat tax", False, S_LFI),
    m("PATRIMOINE", "ISF rétabli avec un volet climatique ; taxe de 2 % sur les patrimoines de plus de 100 M€ ; taxe foncière progressive", False, S_LFI),
    m("PATRIMOINE", "Héritage maximal de 12 M€ ; droits relevés sur les plus hauts patrimoines ; cinq logements transmissibles au plus", False, S_LFI),
    m("PATRIMOINE", "Héritages inférieurs à 150 000 € exonérés ; rendements annoncés : ISF 10 Md€, fin de la flat tax 9 Md€, IS progressif 3 Md€ ; CVAE remplacée par un impôt progressif selon le chiffre d'affaires et l'empreinte écologique", False,
      src("L'Avenir en commun, « Faire la révolution fiscale » (édition 2027)", "https://www.lavenirencommun.org/programme/une-economie-au-service-des-besoins/faire-la-revolution-fiscale/")),
    m("SOCIETES", "IS progressif selon les bénéfices et leur usage ; taxe sur les superprofits ; taxe sur les multinationales ; fin des exonérations de cotisations au-dessus de 2 Smic", False, S_LFI),
    m("CONSOMMATION", "TVA réduite sur les produits de première nécessité, « TVA grand luxe »", False, S_LFI),
    m("SOCIETES", "Porter la taxe sur les services numériques (« taxe GAFAM ») à 15 %", False, src("Public Sénat, « Présidentielle 2027 : Jean-Luc Mélenchon table sur 106 milliards de recettes supplémentaires et 82 milliards de dépenses nouvelles », 14/10/2026", "https://www.publicsenat.fr/actualites/politique/presidentielle-2027-jean-luc-melenchon-table-sur-106-milliards-de-recettes-supplementaires-et-82-milliards-de-depenses-nouvelles-pour-2027", "2026-10-14")),
    m("SOCIETES", "Relever la taxe sur les transactions financières et la taxation des rachats d'actions", False, src("LFI, « Comment nous allons remettre de l'ordre dans les comptes publics » (contre-budget 2027, présenté le 14/10/2026)", "https://melenchon2027.fr/wp-content/uploads/2026/10/Comment-nous-allons-remettre-de-l-ordre-dans-les-comptes-publics.pdf", "2026-10-14")),
    m("PATRIMOINE", "Taxer les crypto-actifs", False, src("LFI, « Comment nous allons remettre de l'ordre dans les comptes publics » (contre-budget 2027, présenté le 14/10/2026)", "https://melenchon2027.fr/wp-content/uploads/2026/10/Comment-nous-allons-remettre-de-l-ordre-dans-les-comptes-publics.pdf", "2026-10-14")),
    m("REVENU", "Raboter ou supprimer les niches fiscales et sociales jugées injustes ou inefficaces, dont le pacte Dutreil et le crédit d'impôt recherche", False, src("Public Sénat, « Présidentielle 2027 : Jean-Luc Mélenchon table sur 106 milliards de recettes supplémentaires et 82 milliards de dépenses nouvelles », 14/10/2026", "https://www.publicsenat.fr/actualites/politique/presidentielle-2027-jean-luc-melenchon-table-sur-106-milliards-de-recettes-supplementaires-et-82-milliards-de-depenses-nouvelles-pour-2027", "2026-10-14")),
    m("SOCIETES", "Supprimer le crédit d'impôt recherche au profit de dotations récurrentes à la recherche publique", False, src("L'Avenir en commun (éd. 2027), partie 4, ch. 2 « Élever le niveau d'éducation et de savoirs »", "https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/chapitre2", "2026-11-07")),
    m("REVENU", "Transformer les réductions d'impôt restantes en crédits d'impôt", False, src("L'Avenir en commun (éd. 2027), partie 2, ch. 2 « Partager les richesses »", "https://melenchon2027.fr/programme/livre/une-economie-au-service-des-besoins/chapitre2", "2026-11-07")),
    m("PATRIMOINE", "Rendements annoncés : taxe Zucman 15 Md€, réforme des successions 20 Md€ la 1re année, taxe multinationales 5 Md€, superprofits 5 Md€, lutte contre la fraude 2 Md€", False, src("LFI, « Comment nous allons remettre de l'ordre dans les comptes publics » (contre-budget 2027, présenté le 14/10/2026)", "https://melenchon2027.fr/wp-content/uploads/2026/10/Comment-nous-allons-remettre-de-l-ordre-dans-les-comptes-publics.pdf", "2026-10-14")),
    m("REVENU", "Instaurer un impôt universel lié à la nationalité pour les personnes et fondé sur l'activité réelle en France pour les entreprises", False, src("L'Avenir en commun (éd. 2027), partie 2, ch. 2 « Partager les richesses »", "https://melenchon2027.fr/programme/livre/une-economie-au-service-des-besoins/chapitre2", "2026-11-07")),
    m("REVENU", "Fusionner cotisations sociales et CSG dans une cotisation sociale universelle avec une part progressive", False, src("L'Avenir en commun (éd. 2027), partie 3, ch. 1 « À chacun selon ses besoins »", "https://melenchon2027.fr/programme/livre/mettre-en-securite-sociale/chapitre1", "2026-11-07")),
    m("SOCIETES", "Supprimer la CJIP pour la fraude fiscale, le « verrou de Bercy » et les montages d'arbitrage de dividendes ; augmenter fortement les effectifs du contrôle fiscal", False, src("L'Avenir en commun (éd. 2027), partie 2, ch. 2 « Partager les richesses »", "https://melenchon2027.fr/programme/livre/une-economie-au-service-des-besoins/chapitre2", "2026-11-07")),
    m("SOCIETES", "Supprimer les avantages fiscaux des rachats par endettement (LBO)", False, src("L'Avenir en commun (éd. 2027), partie 2, ch. 3 « Un pacte productif pour répondre aux besoins »", "https://melenchon2027.fr/programme/livre/une-economie-au-service-des-besoins/chapitre3", "2026-11-07")),
    m("REVENU", "Défiscaliser les pensions alimentaires, jusqu'aux 25 ans de l'enfant en études", False, src("Plan thématique LFI « Comment nous allons garantir les droits des enfants »", "https://melenchon2027.fr/plans-thematiques/enfance/", "2026-11-19")),
    m("PATRIMOINE", "Rétablir une taxe d'habitation progressive selon les revenus et la valeur du logement, dont 80 % des ménages seraient exonérés", False, src("L'Avenir en commun (éd. 2027), partie 5, ch. 3 « Une France sans déserts de droits »", "https://melenchon2027.fr/programme/livre/fonder-la-6e-republique/chapitre3", "2026-11-07")),
    m("PATRIMOINE", "Instaurer une taxe unique sur les logements vacants, progressive selon le nombre de logements vacants détenus", False, src("L'Avenir en commun (éd. 2027), partie 5, ch. 3 « Une France sans déserts de droits »", "https://melenchon2027.fr/programme/livre/fonder-la-6e-republique/chapitre3", "2026-11-07")),
    m("REVENU", "Supprimer la niche fiscale des meublés de tourisme", False, src("L'Avenir en commun (éd. 2027), partie 5, ch. 3 « Une France sans déserts de droits »", "https://melenchon2027.fr/programme/livre/fonder-la-6e-republique/chapitre3", "2026-11-07")),
    m("PATRIMOINE", "Renforcer l'exit tax en complément de la garantie d'impôt de 2 % sur le patrimoine des centimillionnaires (« taxe Zucman »)", False, src("L'Avenir en commun 2027, partie 2, chap. 2 « Partager les richesses »", "https://melenchon2027.fr/programme/livre/une-economie-au-service-des-besoins/chapitre2", "2026-11-07")),
    m("PATRIMOINE", "Intégrer dans les droits de succession l'ensemble des dons et héritages reçus au cours de la vie", False, src("L'Avenir en commun 2027, partie 2, chap. 2 « Partager les richesses »", "https://melenchon2027.fr/programme/livre/une-economie-au-service-des-besoins/chapitre2", "2026-11-07")),
    m("PATRIMOINE", "Supprimer les avantages fiscaux sur l'épargne investie à l'étranger, notamment l'assurance-vie", False, src("L'Avenir en commun 2027, partie 1, chap. 2 « Produire nous-mêmes pour répondre aux besoins »", "https://melenchon2027.fr/programme/livre/pour-une-bifurcation-ecologique-et-sociale/chapitre2", "2026-11-07")),
    m("SOCIETES", "Supprimer les privilèges fiscaux liés au mécénat culturel", False, src("L'Avenir en commun 2027, partie 4, chap. 3 « Humaniser par la culture et le sport »", "https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/chapitre3", "2026-11-07")),
    m("SOCIETES", "Augmenter la taxation des retransmissions sportives et créer une taxe sur les transferts de joueurs", False, src("L'Avenir en commun 2027, partie 4, chap. 3 « Humaniser par la culture et le sport »", "https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/chapitre3", "2026-11-07")),
    m("SOCIETES", "Réformer la taxation des armateurs, y compris la taxe au tonnage", False, src("L'Avenir en commun 2027, partie 4, chap. 5 « Entrer en mer sans saccage »", "https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/chapitre5", "2026-11-07")),
    m("CONSOMMATION", "Supprimer les niches fiscales sur le kérosène", False, src("L'Avenir en commun 2027, partie 1, chap. 2 « Produire nous-mêmes pour répondre aux besoins »", "https://melenchon2027.fr/programme/livre/pour-une-bifurcation-ecologique-et-sociale/chapitre2", "2026-11-07")),
    m("CONSOMMATION", "Financer l'audiovisuel public par une contribution dédiée, universelle et progressive", False, src("L'Avenir en commun 2027, partie 5, chap. 1 « Le pouvoir au peuple »", "https://melenchon2027.fr/programme/livre/fonder-la-6e-republique/chapitre1", "2026-11-07")),
    m("PRODUCTION", "Financer les droits sociaux des artistes-auteurs par une hausse de cotisation des diffuseurs", False, src("L'Avenir en commun 2027, partie 4, chap. 3 « Humaniser par la culture et le sport »", "https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/chapitre3", "2026-11-07"))])
def S_PHI_SW(page): return src(f"Programme d'Édouard Philippe, page « {page} » (version du 30/11/2026, edouardphilippe.fr/programme), relevé par Swipe Your President (consulté le 11/12/2026)", "https://swipeyourpresident.com/programmes/edouard-philippe", "2026-11-30")
S_PHI_ECO = src("Programme d'Édouard Philippe, thème Économie, relevé par votons-2027.fr (non daté, consulté le 04/12/2026)", "https://votons-2027.fr/candidats/philippe/programme/economie", "2026-12-04")
S_PHI_LOG = src("La Gazette France, « Édouard Philippe veut mettre en pause l'interdiction de location des passoires thermiques », 19/11/2026", "https://www.lagazettefrance.fr/article/edouard-philippe-veut-mettre-en-pause-l-interdiction-de-location-des-passoires-thermiques", "2026-11-19")
cand("philippe", {"youngChildReduction": v(3000, src("Programme « Pour une France plus attentive à ses enfants » ; Public Sénat, 18/11/2026, recensé par PresiTracker2027", PT, "2026-11-18"))},
     {"PRODUCTION": "Baisse de 50 Md€ par an des impôts de production sans répartition par impôt"}, [
    m("REVENU", "Pas d'impôt sur le revenu pendant les trois premières années d'un enfant pour les classes moyennes (4e au 7e décile), réduction de 3 000 €/an au-delà. L'app retient une réduction plafonnée à 3 000 €", True,
      pt("Public Sénat", "2026-11-18")),
    m("REVENU", "Aucun nouvel impôt ni nouvelle norme pendant le quinquennat", False, pt("« Pour une France plus prospère »")),
    m("PRODUCTION", "Impôts de production baissés de 50 Md€ par an, compensés par 50 Md€ d'aides en moins", False, pt("Public Sénat", "2026-11-18")),
    m("PATRIMOINE", "Pacte Dutreil maintenu ; plafonds de donation aux enfants et petits-enfants doublés pendant les trois premières années du quinquennat", False, S_PHI_SW("Famille et natalité")),
    m("PATRIMOINE", "Suppression des droits de mutation (« frais de notaire ») pour le premier achat de résidence principale des moins de 35 ans, sans plafond publié", False,
      src("Programme d'Édouard Philippe, page logement (mise à jour du 20/11/2026)", "https://www.edouardphilippe.fr/programme", "2026-11-20")),
    m("REVENU", "Exonérer de cotisations sociales et d'impôt sur le revenu les heures supplémentaires décidées par l'entreprise (gain d'environ 1 000 € par an au Smic pour 2 h par semaine selon le candidat)", False, S_PHI_ECO),
    m("SOCIETES", "Supprimer les cotisations patronales au-delà de la 37e heure, le temps de travail étant fixé par l'entreprise", False, S_PHI_ECO),
    m("REVENU", "Élargir le financement de la protection sociale au-delà du travail pour augmenter le salaire net, sans assiette ni taux publiés", False, S_PHI_ECO),
    m("SOCIETES", "Garantir aux entreprises un pacte de stabilité fiscale et réglementaire de cinq ans", False,
      src("Public Sénat, « Entreprises : un deal à 250 milliards d'euros sur un quinquennat », 06/11/2025", "https://www.publicsenat.fr/actualites/economie/entreprises-un-deal-a-250-milliards-deuros-sur-un-quinquennat-que-represente-la-proposition-dedouard-philippe", "2025-11-06")),
    m("PATRIMOINE", "Imposer les revenus locatifs à un taux forfaitaire de 30 %, comme les revenus des placements financiers", False, S_PHI_LOG),
    m("PATRIMOINE", "Exonérer d'IFI les logements loués en location longue durée (durée non précisée)", False, S_PHI_LOG)])
S_FP = src("« Projet pour la France 2026-2027 » (Les Patriotes), relevé par votons-2027.fr – Économie (non daté, consulté le 04/12/2026)", "https://votons-2027.fr/candidats/philippot/programme/economie", "2026-12-04")
cand("philippot", nc={"SUCCESSION": "Baisse des droits sur les petits héritages sans seuil"}, mesures=[
    m("PATRIMOINE", "Moindre taxation des petits héritages", False, pt("Projet pour la France 2026-2027", "2026-09-15")),
    m("SOCIETES", "Allègement fiscal pour les indépendants, artisans et TPE, non chiffré", False, pt("Projet pour la France 2026-2027", "2026-09-15")),
    m("SOCIETES", "Lutter contre l'optimisation et la fraude fiscales des grands groupes et contre la fraude sociale, pour 20 Md€ et 5 Md€ de recettes par an", False,
      src("« Projet pour la France 2026-2027 » (Les Patriotes, PDF), relevé par PresiTracker2027", "https://les-patriotes.fr/wp-content/uploads/2026/09/projet-pour-la-france-2026.pdf", "2026-09-15")),
    m("REVENU", "Rétablir la justice fiscale pour les classes moyennes, sans hausse du niveau global d'imposition ni barème publié", False, S_FP),
    m("CONSOMMATION", "Revoir la fiscalité propre à l'outre-mer pour alléger les charges des ménages et des entreprises locales", False, S_FP)])
cand("platret")
cand("polony", mesures=[m("SOCIETES", "Taxe sur les superprofits des groupes pétroliers, sans mécanisme détaillé", False, pt("Sud Radio", "2026-09-15")),
    m("REVENU", "Basculer une partie des cotisations salariales et patronales vers une CSG élargie pour augmenter les salaires nets de 250 € par mois jusqu'à 4 500 € brut ; taux non publiés", False, src("npolony.fr, « 15 mesures » (décembre 2026), reprises par Le JDD le 10/12/2026", "https://www.npolony.fr/projet/mesures", "2026-12-10")),
    m("CONSOMMATION", "Instaurer une « taxe flottante » sur les carburants, dont le niveau baisse quand les prix montent", False, src("Chaîne de Natacha Polony – Taxe flottante sur les carburants (vidéo)", "https://www.npolony.fr/videos?v=wmRDCxnwNQs", "2026-09-17")),
    m("REVENU", "Porter le crédit d'impôt pour services à la personne à 70 % pour les services essentiels et 30 % pour les services d'agrément", False, src("RMC/BFM – émission sur les services à la personne (vidéo)", "https://www.youtube.com/watch?v=TbV4YmuRMjY&t=730s", "2026-11-04"))])
S_RET = pt("Projet industrie et entreprises (LR)", "2026-10-19")
cand("retailleau", {"c3s": v(None, S_RET), "cvae": v(None, S_RET), "cfeIndustrialExempt": v(True, S_RET)},
     {"IMPOT_REVENU": "Baisse de 21 Md€ des impôts des ménages sans détail"}, [
    m("PRODUCTION", "Suppression de la C3S et de la CVAE, exonération de la part industrielle de la CFE", True, S_RET),
    m("SOCIETES", "Baisse de 30 Md€ des impôts des entreprises, dont plus de 25 Md€ sur le coût du travail", False, pt("Public Sénat", "2026-10-12")),
    m("REVENU", "Baisse de 21 Md€ des impôts des ménages", False, pt("Public Sénat", "2026-10-12")),
    m("PATRIMOINE", "Dons familiaux exonérés jusqu'à 150 000 € pour les moins de 30 ans pendant trois ans", False, pt("Projet logement")),
    m("REVENU", "Intérêts d'emprunt immobilier déductibles à 50 % au premier enfant, 75 % au deuxième, 100 % au troisième ; donations exonérées jusqu'à 100 000 € pour les moins de 40 ans", False,
      src("Yahoo Finance, « Trois enfants, zéro intérêt sur votre crédit immobilier », 03/11/2026", "https://fr.finance.yahoo.com/actualites/trois-enfants-z%C3%A9ro-int%C3%A9r%C3%AAt-cr%C3%A9dit-082625050.html", "2026-11-03")),
    m("REVENU", "Revenu familial de 240 € par mois et par enfant dès le premier, doublé pour le troisième enfant mineur (480 €, soit 960 € par mois pour trois enfants), remplaçant douze dispositifs dont le quotient familial (non modélisé : l'app garde le quotient familial)", False,
      src("Programme officiel (avecretailleau.fr/projet), relayé par Votons 2027 – économie", "https://votons-2027.fr/candidats/retailleau/programme/economie", "2026-12-06")),
    m("REVENU", "Exonérer de cotisations salariales et patronales (hors CSG-CRDS) les heures au-delà d'un seuil « zéro cotisation » de 1 623 heures par an, avec annualisation", False, src("Programme officiel (avecretailleau.fr/projet), relayé par Votons 2027 – économie", "https://votons-2027.fr/candidats/retailleau/programme/economie", "2026-12-06")),
    m("SOCIETES", "Supprimer le forfait social sur l'intéressement et l'épargne retraite, maintenu à 20 % sur la participation obligatoire", False, src("Les Républicains, livret « Produire plus : nos propositions pour la France »", "https://republicains.fr/wp-content/uploads/2026/02/LR_Produire_Plus_LIVRET.pdf", "2026-02-01")),
    m("SOCIETES", "Instaurer un suramortissement fiscal des investissements industriels productifs", False, src("Les Républicains, livret « Produire plus : nos propositions pour la France »", "https://republicains.fr/wp-content/uploads/2026/02/LR_Produire_Plus_LIVRET.pdf", "2026-02-01")),
    m("SOCIETES", "Instaurer un suramortissement de 100 % sur trois ans des investissements productifs dans l'IA et la robotique", False, src("Programme officiel (avecretailleau.fr/projet), relayé par Votons 2027 – économie", "https://votons-2027.fr/candidats/retailleau/programme/economie", "2026-12-06")),
    m("SOCIETES", "Créer un crédit d'impôt de 30 % pour la dépollution des friches et un malus pour les terrains laissés en l'état", False, src("Programme officiel (avecretailleau.fr/projet), relayé par Votons 2027 – économie", "https://votons-2027.fr/candidats/retailleau/programme/economie", "2026-12-06")),
    m("PATRIMOINE", "Différer le paiement des droits de donation et de succession sur les entreprises productives jusqu'à leur cession", False, src("Les Républicains, livret « Produire plus : nos propositions pour la France »", "https://republicains.fr/wp-content/uploads/2026/02/LR_Produire_Plus_LIVRET.pdf", "2026-02-01")),
    m("PATRIMOINE", "Créer un différé automatique des droits de transmission des exploitations agricoles jusqu'à la cession ou la liquidation, à côté du Dutreil", False, src("Programme officiel (avecretailleau.fr/projet), relayé par Votons 2027 – économie", "https://votons-2027.fr/candidats/retailleau/programme/economie", "2026-12-06")),
    m("REVENU", "Créer un statut unique du bailleur privé avec amortissement du bâti de 4 % par an et option au prélèvement forfaitaire de 30 % pour les biens amortis", False, src("Programme officiel (avecretailleau.fr/projet), relayé par Votons 2027 – économie", "https://votons-2027.fr/candidats/retailleau/programme/economie", "2026-12-06")),
    m("SOCIETES", "Supprimer sur cinq ans l'exonération d'impôt sur les sociétés des bailleurs sociaux, le produit étant reversé au Fonds national des aides à la pierre", False, src("Programme officiel (avecretailleau.fr/projet), relayé par Votons 2027 – économie", "https://votons-2027.fr/candidats/retailleau/programme/economie", "2026-12-06")),
    m("REVENU", "Exonérer d'impôt sur le revenu pendant cinq ans les talents tech expatriés qui reviennent en France", False, src("Programme officiel (avecretailleau.fr/projet), relayé par Votons 2027 – économie", "https://votons-2027.fr/candidats/retailleau/programme/economie", "2026-12-06")),
    m("SOCIETES", "Supprimer la contribution patronale sur l'actionnariat salarié, le gain étant imposé en plus-value si le salarié prend un risque réel", False, src("Programme officiel (avecretailleau.fr/projet), relayé par Votons 2027 – économie", "https://votons-2027.fr/candidats/retailleau/programme/economie", "2026-12-06")),
    m("SOCIETES", "Supprimer le plafond de 500 000 € du crédit d'impôt famille et relever le plafond d'exonération de l'aide à la garde d'enfant de 2 421 à 7 000 € par salarié", False, src("Programme officiel (avecretailleau.fr/projet), relayé par Votons 2027 – économie", "https://votons-2027.fr/candidats/retailleau/programme/economie", "2026-12-06")),
    m("REVENU", "Porter le plafond de déduction des versements PER à 50 000 € par an, avec crédit d'impôt de 30 % pour les non-imposables et rente défiscalisée à 25 %", False, src("Programme officiel (avecretailleau.fr/projet), relayé par Votons 2027 – économie", "https://votons-2027.fr/candidats/retailleau/programme/economie", "2026-12-06")),
    m("SOCIETES", "Réduire les cotisations patronales non contributives et garantir la stabilité des prélèvements sur les entreprises pendant au moins cinq ans", False, src("Les Républicains, livret « Produire plus : nos propositions pour la France »", "https://republicains.fr/wp-content/uploads/2026/02/LR_Produire_Plus_LIVRET.pdf", "2026-02-01"))])
S_RIN = src("LCP, 10/11/2026", "https://lcp.fr/actualites/retraites-salaires-securite-que-propose-teddy-riner-pour-la-presidentielle-444935", "2026-11-10")
cand("riner", mesures=[m("REVENU", "Augmenter le salaire net par des allègements de charges (réduire l'écart entre brut et net), sans chiffrage", False, S_RIN),
                       m("PRODUCTION", "Alléger les taxes et prélèvements pesant sur les entreprises, sans chiffrage", False, S_RIN)])
S_MEI = src("Le programme du MEI (Mouvement écologiste indépendant), 30/10/2026", "https://les-ecologistes-mei.org/programme-du-mei/", "2026-10-30")
cand("rohou", mesures=[
    m("CONSOMMATION", "Taxer la consommation d'énergie au-delà d'un seuil par personne, sans seuil ni taux publiés", False, S_MEI),
    m("REVENU", "Amplifier les déductions fiscales pour l'isolation et les énergies renouvelables dans l'habitat ancien", False, S_MEI),
    m("CONSOMMATION", "Accorder un avantage fiscal aux matériaux de construction économes (bois, argile, pierre) par rapport au béton et à l'aluminium", False, S_MEI),
    m("CONSOMMATION", "Supprimer tout taux de TVA avantageux pour les produits phytosanitaires, y compris à usage strictement agricole", False, src("MEI, « La position du MEI sur les pesticides », 20/11/2026", "https://www.les-ecologistes-mei.org/post/la-position-du-mei-sur-les-pesticides", "2026-11-20"))])
S_ROU = pt("Fête de l'Humanité", "2026-09-15")
cand("roussel", {"inheritance": v({"childAllowance": 100000, "brackets": SUCC, "exemptBelow": 200000}, S_ROU)},
     {"PATRIMOINE": "ISF rétabli sans barème publié"}, [
    m("PATRIMOINE", "Héritages de moins de 200 000 € exonérés", True, S_ROU),
    m("PATRIMOINE", "Rétablissement de l'ISF", False, S_ROU),
    m("CONSOMMATION", "Abaisser de 20 % à 5,5 % la TVA sur le gaz et l'électricité", False, src("PolitiqueMatin – Fabien Roussel sur BFMTV, 7 décembre 2026", "https://www.politiquematin.fr/fabien-roussel-bfmtv-aide-10000-euros-voiture-electrique-fabriquee-france-7-decembre-2026", "2026-12-07")),
    m("CONSOMMATION", "Appliquer le taux réduit de TVA de 5,5 % à la construction et à la rénovation du parc HLM", False, src("PCF – Les cahiers thématiques des Jours heureux : Logement", "https://assets.nationbuilder.com/pcf/pages/36197/attachments/original/1766073372/document_-_cahier_logement_ppp.pdf", "2025-09-09")),
    m("PATRIMOINE", "Instaurer une fiscalité dissuasive sur les logements vacants et les résidences secondaires et alourdir celle des meublés touristiques", False, src("PCF – Les cahiers thématiques des Jours heureux : Logement", "https://assets.nationbuilder.com/pcf/pages/36197/attachments/original/1766073372/document_-_cahier_logement_ppp.pdf", "2025-09-09")),
    m("PRODUCTION", "Porter la participation des employeurs à l'effort de construction de 0,45 % à 2 % de la masse salariale, sans seuil d'effectif", False, src("PCF – Les cahiers thématiques des Jours heureux : Logement", "https://assets.nationbuilder.com/pcf/pages/36197/attachments/original/1766073372/document_-_cahier_logement_ppp.pdf", "2025-09-09")),
    m("SOCIETES", "Établir l'égalité fiscale entre grandes entreprises et petits commerçants, restaurateurs et hôteliers", False, src("L'Écho touristique – Grand oral du tourisme, 1er décembre 2026", "https://www.lechotouristique.com/france/tourisme-ce-que-promettent-7-candidats-a-la-presidentielle-de-lisnard-a-philippe", "2026-12-01"))])
S_TON = pt("« Pour une prospérité écologique »", "2026-07-13")
cand("tondelier", {"topFortunes": v([{"threshold": 1e8, "rate": .02}], S_TON)},
     {"PATRIMOINE": "ISF climatique sans barème publié",
      "IMPOT_REVENU": "Tranche à 60 % au-delà de 250 000 € (par part ou par foyer non précisé) et baisse non chiffrée des premières tranches : pas de barème complet",
      "SUCCESSION": "Contribution de 10 % au-delà de 4 M€ et 10 % de plus au-delà de 13 M€, sans articulation publiée avec le barème actuel (marginale ou non, par héritier ou non)"}, [
    m("PATRIMOINE", "Taxe Zucman de 2 % au-delà de 100 M€ ; ISF climatique ; barème des successions unifié, plafonnement du pacte Dutreil", False, S_TON),
    m("REVENU", "Tranche d'impôt sur le revenu à 60 % au-delà de 250 000 € ; impôt des premières tranches diminué ; niches plafonnées par foyer ; abattement de 10 % des retraités supprimé ; flat tax relevée de trois points", False,
      src("Kohen Avocats, citant « Pour une prospérité écologique » (chap. 17), 29/11/2026", "https://kohenavocats.com/impot-sur-le-revenu-exoneration-moins-30-ans-14-tranches-quotient-familial-presidentielle-2027-candidats-constitution/", "2026-11-29")),
    m("CONSOMMATION", "TVA « verte » modulée selon l'impact environnemental ; TVA réduite sur l'abonnement électrique", False, S_TON),
    m("PATRIMOINE", "Héritages : contribution de 10 % au-delà de 4 M€ et de 10 % supplémentaires au-delà de 13 M€ ; pacte Dutreil ramené de 75 % à 50 % d'exonération ; fin des avantages du démembrement (15 Md€ par an annoncés)", False,
      src("L'Info Durable, conférence de presse des Écologistes, 27/08/2026", "https://www.linfodurable.fr/politique/les-ecologistes-veulent-taxer-davantage-les-heritages-des-plus-fortunes-58714", "2026-08-27")),
    m("PATRIMOINE", "Alourdir la taxation des résidences secondaires (taux non précisé)", False, src("Journal de l'Agence, « Congrès de la FNAIM : les candidats à la présidentielle dévoilent leurs propositions logement »", "https://www.journaldelagence.com/1415225-congres-de-la-fnaim-les-candidats-a-la-presidentielle-devoilent-leurs-propositions-logement", "2026-12-08")),
    m("SOCIETES", "Augmenter la fiscalité des grandes entreprises et instaurer un impôt minimal sur les grandes entreprises", False, src("La Campagne 2027, fiche Marine Tondelier (d'après le programme officiel)", "https://lacampagne2027.com/candidats/marine-tondelier", "2026-12-11")),
    m("SOCIETES", "Instaurer une taxe exceptionnelle sur les superprofits des secteurs pétrolier et du transport maritime", False, src("MonVote2027, fiche Marine Tondelier (citant « Pour une prospérité écologique », p. 66)", "https://monvote2027.fr/candidat/tondelier", "2026-12-11")),
    m("SOCIETES", "Supprimer les exonérations de cotisations au-delà de 1,6 Smic et conditionner les autres à des hausses des salaires sous 2 000 € net", False, src("MonVote2027, fiche Marine Tondelier (citant « Pour une prospérité écologique », p. 67)", "https://monvote2027.fr/candidat/tondelier", "2026-12-11")),
    m("SOCIETES", "Créer une taxe sur les médicaments sous brevet pour financer un pôle public européen de recherche pharmaceutique (taux non précisé)", False, src("Le Moniteur des pharmacies, « Présidentielle 2027 : quelle place pour les pharmaciens dans le programme de Marine Tondelier ? »", "https://www.lemoniteurdespharmacies.fr/profession/socio-professionnel/presidentielle-2027-quelle-place-pour-les-pharmaciens-dans-le-programme-de-marine-tondelier", "2026-11-12")),
    m("SOCIETES", "Taxer à 3 % les recettes publicitaires des plateformes pour financer l'audiovisuel public", False, src("MonVote2027, fiche Marine Tondelier (citant « Pour une prospérité écologique », p. 175, et interview 2026)", "https://monvote2027.fr/candidat/tondelier", "2026-12-11")),
    m("CONSOMMATION", "Supprimer progressivement les niches fiscales favorables aux énergies fossiles", False, src("MonVote2027, fiche Marine Tondelier (citant « Pour une prospérité écologique », p. 16)", "https://monvote2027.fr/candidat/tondelier", "2026-12-11")),
    m("CONSOMMATION", "Relever la taxe de solidarité sur les billets d'avion (TSBA) et la TVA sur les billets d'avion", False, src("MonVote2027, fiche Marine Tondelier (citant « Pour une prospérité écologique », p. 25)", "https://monvote2027.fr/candidat/tondelier", "2026-12-11")),
    m("CONSOMMATION", "Taxer la fast fashion avec un seuil de 5 000 modèles et un malus environnemental", False, src("MonVote2027, fiche Marine Tondelier (citant « Pour une prospérité écologique », p. 75)", "https://monvote2027.fr/candidat/tondelier", "2026-12-11")),
    m("CONSOMMATION", "Baisser les taux de TVA sur les produits de première nécessité, dans le cadre de la TVA verte", False, src("MonVote2027, fiche Marine Tondelier (citant « Pour une prospérité écologique », p. 67)", "https://monvote2027.fr/candidat/tondelier", "2026-12-11")),
    m("CONSOMMATION", "Baisser la TVA sur la construction de logements HLM", False, src("La Campagne 2027, fiche Marine Tondelier (d'après le programme officiel)", "https://lacampagne2027.com/candidats/marine-tondelier", "2026-12-11")),
    m("PATRIMOINE", "Taxer au barème actuel les plus-values latentes transmises lors des héritages supérieurs à 4 M€", False, src("Cabinet Devorsine, Observatoire 2027 – Marine Tondelier (dossier de presse du 26/08/2026)", "https://www.devorsine.com/publications/observatoire-2027/marine-tondelier.html", "2026-08-31"))])
S_VIL_LCP = src("LCP, « Conversation française » avec Dominique de Villepin, 01/12/2026", "https://lcp.fr/actualites/presidentielle-2027-pour-dominique-de-villepin-david-lisnard-n-a-aucune-chance-d-arriver", "2026-12-01")
S_VIL = pt("« Big Bang : la règle républicaine » (La France humaniste)", "2026-08-28")
S_VIL_E = pt("La France humaniste, « 20 propositions »")
def S_VIL_P(n): return src(f"La France humaniste, programme « Réussir à nouveau », chapitre {n}", f"https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-{n}.html", "2026-11-20")
S_VIL_SUCC = src("Capital (via Yahoo Finance), « Héritage : zéro impôt jusqu'à 1 million d'euros mais 60 % au-delà de 5 millions », France 2 / franceinfo du 23/11/2026", "https://fr.finance.yahoo.com/actualites/h%C3%A9ritage-z%C3%A9ro-imp%C3%B4t-jusqu%C3%A0-1-225911601.html", "2026-11-23")
cand("villepin", {
    "inheritance": v({"childAllowance": 0, "brackets": T((1000000, 0), (5000000, .50), (None, .60))}, S_VIL_SUCC),
    "cvae": v(None, S_VIL_P(23)), "c3s": v(None, S_VIL_P(23)), "cfeCoefficient": v(0, S_VIL_P(23))},
    {"PATRIMOINE": "Impôt unique sur la fortune dès 2,2 M€, barème « proche de celui de 2016 » non publié"}, [
    m("PATRIMOINE", "Successions en ligne directe en trois tranches : 0 % jusqu'à 1 M€, 50 % de 1 à 5 M€, 60 % au-delà. L'app les applique comme taux marginaux par héritier (non précisé)", True, S_VIL_SUCC),
    m("PATRIMOINE", "Impôt unique sur la fortune, toutes sources de patrimoine, à partir de 2,2 M€, ciblant le 1 % le plus riche, barème « proche de celui de 2016 », biens professionnels exonérés", False, S_VIL_SUCC),
    m("REVENU", "Bascule sur dix ans de plus de 200 Md€ de cotisations non contributives vers la CSG : environ 200 € nets par mois en moyenne, plus de 100 € au Smic ; taux de CSG non publié", False, S_VIL_P(12)),
    m("REVENU", "Suppression en cinq ans de toutes les niches fiscales et sociales, par paliers d'environ 35 Md€ par an ; plus de 400 taxes remplacées par neuf impôts", False, S_VIL_P(5)),
    m("PRODUCTION", "Suppression des impôts de production, intégrés à l'impôt sur les sociétés ; le programme ne nomme pas les impôts visés, l'app retire CVAE, C3S et CFE", True, S_VIL_P(23)),
    m("PATRIMOINE", "Part d'héritage pour ceux qui n'en ont pas : surcroît de droits de succession versé à parts égales sur des comptes bloqués ouverts à chaque naissance ; montant non chiffré", False, S_VIL_P(1)),
    m("REVENU", "Rendre l'impôt plus progressif et plus redistributif, sans barème publié", False, S_VIL_LCP)])
S_ZEM = src("« Objectif Élysée 2027 » (CNews/Europe 1), annonces fiscales du 26/11/2026", "https://www.europe1.fr/politique/objectif-elysee-2027-suppression-de-la-csg-hausse-de-10-des-revenus-les-annonces-fiscales-deric-zemmour-1245685", "2026-11-26")
cand("zemmour", {"inheritance": v({"abolished": True, "childAllowance": 100000, "brackets": SUCC}, pt("Entretien TV Agri, rapporté par Agra", "2026-10-07")),
                 "csgSalary": v({"rate": 0, "deductible": 0, "crds": .005, "base": .9825}, S_ZEM),
                 "wealthTax": v(None, S_ZEM),
                 "cvae": v(None, S_ZEM), "c3s": v(None, S_ZEM), "cfeCoefficient": v(0, S_ZEM)}, mesures=[
    m("PATRIMOINE", "Suppression des droits de succession, notamment pour la transmission des fermes ; le 26/11/2026, suppression annoncée des droits sur les transmissions en ligne directe (8 Md€)", True, pt("Entretien TV Agri, rapporté par Agra", "2026-10-07")),
    m("REVENU", "Suppression de la CSG sur les revenus d'activité (salariés, indépendants, fonctionnaires), présentée comme une hausse de 10 % des revenus (coût annoncé : environ 90 Md€). L'app retire la CSG du salaire et garde la CRDS (non évoquée)", True, S_ZEM),
    m("PATRIMOINE", "Abrogation de l'impôt sur la fortune immobilière", True, S_ZEM),
    m("PRODUCTION", "Suppression des impôts de production (16 Md€) ; l'app retire CVAE, C3S et CFE", True, S_ZEM),
    m("CONSOMMATION", "Taxes sur les carburants baissées d'un tiers, environ 40 centimes par litre (12 Md€ par an)", False, S_ZEM)])

# Mesures ajoutées le 05/12/2026 (revue de Roussel, Tondelier, Zemmour, Le Pen, Villepin ; veille)
C['roussel']["measures"] += [
    m('CONSOMMATION', "Baisser la TVA sur les carburants de 20 % à 5,5 %, soit environ 30 centimes de moins par litre d'essence selon le candidat", False, src("AFP via Connaissance des énergies – « Prix de l'énergie : Roussel (PCF) appelle à se mobiliser sur les ronds-points », 11/09/2026", 'https://www.connaissancedesenergies.org/afp/prix-de-lenergie-roussel-pcf-appelle-a-se-mobiliser-sur-les-ronds-points-260911', '2026-09-11')),
    m('CONSOMMATION', "Baisser la TVA sur l'énergie (gaz et électricité), taux non précisé sur le site de campagne", False, src("fabienroussel2027.fr – « Diminution de 30 % des prix du gaz et de l'électricité » (non daté, consulté le 05/12/2026)", 'https://www.fabienroussel2027.fr/pages/6xDKxBBXCBTEznQxPJm2CE/diminution-de-30-des-prix-du-gaz-et-de-l-electricite', '2026-12-05')),
    m('CONSOMMATION', "Taxer le kérosène et instaurer une taxation progressive des billets d'avion selon le nombre de voyages, plus une taxe sur l'aviation d'affaires", False, src('PCF – cahier programmatique « Mobilité » (non daté, consulté le 05/12/2026)', 'https://assets.nationbuilder.com/pcf/pages/36198/attachments/original/1766073432/document_-_cahier_mobilite_ppp.pdf', '2026-12-05')),
    m('CONSOMMATION', 'Renforcer le malus écologique sur les très gros véhicules et modifier le barème de la taxe sur la masse en ordre de marche', False, src('PCF – cahier programmatique « Mobilité » (non daté, consulté le 05/12/2026)', 'https://assets.nationbuilder.com/pcf/pages/36198/attachments/original/1766073432/document_-_cahier_mobilite_ppp.pdf', '2026-12-05')),
    m('PATRIMOINE', 'Taxer davantage les transmissions de patrimoines importants (seuil et taux non précisés)', False, src('FranceTransactions – « Présidentielle 2027 : impôt sur le revenu, droits de succession… Que proposent les candidats ? », 26/11/2026', 'https://www.francetransactions.com/actus/actualites-socio-economiques/presidentielle-2027-impot-fiscalite.html', '2026-11-26')),
    m('REVENU', 'Supprimer progressivement la CSG au profit des cotisations sociales', False, src('PCF – cahier programmatique « Sécurité sociale » (non daté, consulté le 05/12/2026)', 'https://assets.nationbuilder.com/pcf/pages/33060/attachments/original/1758719782/document_-_cahier_se%CC%81cu_v2.pdf', '2026-12-05')),
    m('REVENU', "Supprimer progressivement les exonérations de cotisations patronales (80 Md€ en 2024) et les conditionner à des créations d'emplois", False, src('PCF – cahier programmatique « Sécurité sociale » (non daté, consulté le 05/12/2026)', 'https://assets.nationbuilder.com/pcf/pages/33060/attachments/original/1758719782/document_-_cahier_se%CC%81cu_v2.pdf', '2026-12-05')),
    m('REVENU', "Moduler les taux de cotisations patronales selon le rapport masse salariale / valeur ajoutée de l'entreprise", False, src('PCF – cahier programmatique « Sécurité sociale » (non daté, consulté le 05/12/2026)', 'https://assets.nationbuilder.com/pcf/pages/33060/attachments/original/1758719782/document_-_cahier_se%CC%81cu_v2.pdf', '2026-12-05')),
    m('SOCIETES', 'Créer une contribution sur les revenus financiers des entreprises (base de 592 Md€ ; un taux de 10 % rapporterait 59 Md€ la première année)', False, src('PCF – cahier programmatique « Sécurité sociale » (non daté, consulté le 05/12/2026)', 'https://assets.nationbuilder.com/pcf/pages/33060/attachments/original/1758719782/document_-_cahier_se%CC%81cu_v2.pdf', '2026-12-05')),
    m('SOCIETES', "Majorer la taxation des sociétés concessionnaires d'autoroutes pour financer le permis gratuit des moins de 25 ans", False, src('PCF – cahier programmatique « Mobilité » (non daté, consulté le 05/12/2026)', 'https://assets.nationbuilder.com/pcf/pages/36198/attachments/original/1766073432/document_-_cahier_mobilite_ppp.pdf', '2026-12-05')),
    m('PRODUCTION', 'Doubler la taxe sur les bureaux en zone premium pour financer les transports', False, src('PCF – cahier programmatique « Mobilité » (non daté, consulté le 05/12/2026)', 'https://assets.nationbuilder.com/pcf/pages/36198/attachments/original/1766073432/document_-_cahier_mobilite_ppp.pdf', '2026-12-05')),
]
C['tondelier']["measures"] += [
    m('SOCIETES', "Créer un impôt minimal sur les bénéfices des sociétés de plus de 1 Md€ de chiffre d'affaires et porter la taxe sur les services numériques de 3 % à 5 %", False, src('programmes-2027.fr, fiche Marine Tondelier recensant « Pour une prospérité écologique » (données au 04/12/2026)', 'https://programmes-2027.fr/candidats/tondelier/', '2026-12-04')),
    m('SOCIETES', 'Porter la taxe sur les transactions financières de 0,4 % à 0,7 %', False, src("Vert, « Ce que contient le programme de Marine Tondelier sur l'écologie », 18/11/2026", 'https://vert.eco/politique/conge-climatique-interdiction-des-pesticides-sortie-du-nucleaire-ce-que-contient-le-programme-de-marine-tondelier-sur-lecologie/', '2026-11-18')),
    m('SOCIETES', 'Instaurer une taxe exceptionnelle sur les superprofits pétroliers, gaziers et du transport maritime', False, src("Vert, « Ce que contient le programme de Marine Tondelier sur l'écologie », 18/11/2026", 'https://vert.eco/politique/conge-climatique-interdiction-des-pesticides-sortie-du-nucleaire-ce-que-contient-le-programme-de-marine-tondelier-sur-lecologie/', '2026-11-18')),
    m('SOCIETES', "Taxer à 3 % les recettes publicitaires des plateformes pour financer l'audiovisuel public", False, src('MonVote2027, fiche Marine Tondelier citant « Pour une prospérité écologique » avec pagination (non daté, consulté le 05/12/2026)', 'https://monvote2027.fr/candidat/tondelier', '2026-12-05')),
    m('SOCIETES', 'Étendre aux plateformes de streaming la taxe finançant le CNC', False, src('programmes-2027.fr, fiche Marine Tondelier recensant « Pour une prospérité écologique » (données au 04/12/2026)', 'https://programmes-2027.fr/candidats/tondelier/', '2026-12-04')),
    m('SOCIETES', "Financer la recherche en santé environnementale par une taxe sur le chiffre d'affaires des industries les plus polluantes", False, src('Observatoire 2027 du cabinet Devorsine, fiche Marine Tondelier (non daté, consulté le 05/12/2026)', 'https://www.devorsine.com/publications/observatoire-2027/marine-tondelier.html', '2026-12-05')),
    m('REVENU', 'Relever de 3 points la CSG sur les revenus du capital', False, src('programmes-2027.fr, fiche Marine Tondelier recensant « Pour une prospérité écologique » (données au 04/12/2026)', 'https://programmes-2027.fr/candidats/tondelier/', '2026-12-04')),
    m('REVENU', 'Rationaliser et désindexer les exonérations de cotisations sociales et supprimer celles au-delà de 1,6 Smic', False, src('MonVote2027, fiche Marine Tondelier citant « Pour une prospérité écologique » avec pagination (non daté, consulté le 05/12/2026)', 'https://monvote2027.fr/candidat/tondelier', '2026-12-05')),
    m('REVENU', 'Créer une cotisation patronale additionnelle de 0,1 %, modulable selon la prévention, pour financer le congé climatique', False, src('Économie Matin, congé climatique défendu par M. Tondelier sur franceinfo le 02/12/2026 (non daté, consulté le 05/12/2026)', 'https://www.economiematin.fr/conge-climatique-canicule-cinq-jours-cotisation-patronale-decembre-2026', '2026-12-05')),
    m('PATRIMOINE', "Rétablir l'impôt sur la fortune avec une composante climatique et étendre l'exit tax", False, src('programmes-2027.fr, fiche Marine Tondelier recensant « Pour une prospérité écologique » (données au 04/12/2026)', 'https://programmes-2027.fr/candidats/tondelier/', '2026-12-04')),
    m('PATRIMOINE', 'Taxer au barème les plus-values latentes lors des héritages supérieurs à 4 M€', False, src('Observatoire 2027 du cabinet Devorsine, fiche Marine Tondelier (non daté, consulté le 05/12/2026)', 'https://www.devorsine.com/publications/observatoire-2027/marine-tondelier.html', '2026-12-05')),
    m('PATRIMOINE', 'Instaurer une surtaxe sur les logements vacants modulée selon le nombre de logements détenus', False, src('programmes-2027.fr, fiche Marine Tondelier recensant « Pour une prospérité écologique » (données au 04/12/2026)', 'https://programmes-2027.fr/candidats/tondelier/', '2026-12-04')),
    m('CONSOMMATION', "Relever la taxe sur les billets d'avion et le taux de TVA applicable au transport aérien, et taxer davantage les jets privés", False, src("Vert, « Ce que contient le programme de Marine Tondelier sur l'écologie », 18/11/2026", 'https://vert.eco/politique/conge-climatique-interdiction-des-pesticides-sortie-du-nucleaire-ce-que-contient-le-programme-de-marine-tondelier-sur-lecologie/', '2026-11-18')),
    m('CONSOMMATION', 'Réduire les niches fiscales favorables aux énergies fossiles', False, src("Vert, « Ce que contient le programme de Marine Tondelier sur l'écologie », 18/11/2026", 'https://vert.eco/politique/conge-climatique-interdiction-des-pesticides-sortie-du-nucleaire-ce-que-contient-le-programme-de-marine-tondelier-sur-lecologie/', '2026-11-18')),
    m('CONSOMMATION', 'Instaurer un malus sur la mode jetable (fast fashion)', False, src('MonVote2027, fiche Marine Tondelier citant « Pour une prospérité écologique » avec pagination (non daté, consulté le 05/12/2026)', 'https://monvote2027.fr/candidat/tondelier', '2026-12-05')),
]
C['zemmour']["measures"] += [
    m('REVENU', "Exonérer d'impôt sur le revenu les revenus d'activité des médecins retraités qui reprennent une activité", False, src('Public Sénat, « Présidentielle 2027 : santé, justice, éducation, culture… que retenir du grand oral des candidats sur les services publics », 12/11/2026', 'https://www.publicsenat.fr/actualites/politique/presidentielle-2027-sante-justice-education-cultureque-retenir-du-grand-oral-des-candidats-sur-les-services-publics', '2026-11-12')),
]
C['le-pen']["measures"] += [
    m('REVENU', "Exonérer pendant cinq ans des cotisations afférentes les hausses de salaire de 10 % décidées par l'employeur, jusqu'à 3 Smic", False, src('Économie Matin, entretien LCI du 25/11/2026', 'https://www.economiematin.fr/?p=244478', '2026-11-25')),
    m('REVENU', 'Supprimer la contribution de vie étudiante et de campus (CVEC, 105 €)', False, src('LCP, mesures jeunes et familles du contre-budget RN, 06/10/2026', 'https://lcp.fr/actualites/permis-de-conduire-gratuit-exoneration-d-impot-jusqu-a-30-ans-comment-le-rn-veut', '2026-10-06')),
    m('PATRIMOINE', "Relever le plafond d'exonération des dons familiaux en argent (montant non précisé)", False, src('LCP, mesures jeunes et familles du contre-budget RN, 06/10/2026', 'https://lcp.fr/actualites/permis-de-conduire-gratuit-exoneration-d-impot-jusqu-a-30-ans-comment-le-rn-veut', '2026-10-06')),
    m('PATRIMOINE', 'Instaurer une taxe sur les bureaux vacants (taux non précisé)', False, src('SeLoger, programme logement de M. Le Pen, 28/09/2026', 'https://edito.seloger.com/actualites/france/hlm-dpe-bureaux-vides-programme-de-marine-pen-logement-article-23716.html', '2026-09-28')),
    m('CONSOMMATION', 'Réformer le malus automobile pour pénaliser les véhicules produits dans des conditions polluantes et favoriser ceux fabriqués en France', False, src('Vert, contre-budget RN 2027 (énergie, agences), 07/10/2026', 'https://vert.eco/chaleurs-actuelles/marine-le-pen-presente-le-contre-budget-du-rn-pour-2027-une-attaque-contre-les-renouvelables-et-les-agences-environnementales/', '2026-10-07')),
    m('CONSOMMATION', "Réformer l'octroi de mer dans les outre-mer (modalités non précisées)", False, src('LCP, propositions pour les outre-mer, 27/11/2026', 'https://lcp.fr/actualites/pouvoir-d-achat-securite-aller-retour-dans-l-hexagone-ce-que-promet-marine-le-pen-aux', '2026-11-27')),
    m('CONSOMMATION', "Pour les carburants, combiner un taux de TVA intermédiaire et une baisse d'accise, le droit européen excluant un taux réduit", False, src('Les Énergies renouvelables (ECOinfos), programme énergie RN, 19/10/2026', 'https://www.les-energies-renouvelables.eu/article/actualites/energies/baisse-de-la-tva-arret-du-photovoltaique-ce-que-le-programme-energie-du-rn-changerait-pour-les-menages-2302/', '2026-10-19')),
    m('PRODUCTION', 'Supprimer plus de 120 taxes jugées complexes, peu rentables ou inutiles', False, src('France Transactions, contre-budget RN 2027, 06/10/2026', 'https://www.francetransactions.com/actus/actualites-socio-economiques/proposition-rn-budget-2027.html', '2026-10-06')),
    m('PRODUCTION', 'Surtaxer les parcs éoliens terrestres et en mer (amendements RN)', False, src('Vert, contre-budget RN 2027 (énergie, agences), 07/10/2026', 'https://vert.eco/chaleurs-actuelles/marine-le-pen-presente-le-contre-budget-du-rn-pour-2027-une-attaque-contre-les-renouvelables-et-les-agences-environnementales/', '2026-10-07')),
    m('PRODUCTION', "Supprimer la redevance versée à l'État par les exploitants de gisements de pétrole et de gaz (amendement RN)", False, src('Vert, contre-budget RN 2027 (énergie, agences), 07/10/2026', 'https://vert.eco/chaleurs-actuelles/marine-le-pen-presente-le-contre-budget-du-rn-pour-2027-une-attaque-contre-les-renouvelables-et-les-agences-environnementales/', '2026-10-07')),
    m('SOCIETES', 'Créer une taxe sur les transactions financières intrajournalières (3 Md€, contre-budget 2026)', False, src('DetteDeLaFrance.fr, annexe du contre-budget RN 2026 (non daté, consulté le 05/12/2026)', 'https://dettedelafrance.fr/presidentielle-2027/rassemblement-national', '2026-12-05')),
]
C['villepin']["measures"] += [
    m('REVENU', "Instaurer une CSG à taux unique pour tous, assiette élargie aux dépenses d'intelligence artificielle ; taux non publié", False, src('LCP, « Dominique Villepin veut une "nouvelle abolition des privilèges" et un "big bang" fiscal », 28/08/2026', 'https://lcp.fr/actualites/presidentielle-2027-dominique-villepin-veut-une-nouvelle-abolition-des-privileges-et-un', '2026-08-28')),
    m('REVENU', 'Créer un chèque fiscal associatif de 30 € par contribuable déclarant, à verser à des associations ou à un fonds citoyen', False, src('La France humaniste, programme « Réussir à nouveau », chapitre 17, proposition 168 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-17.html', '2026-11-20')),
    m('REVENU', "Accorder aux retraités titulaires de la carte du citoyen engagé un abattement de 10 % de l'impôt sur le revenu", False, src('La France humaniste, programme « Réussir à nouveau », chapitre 17, proposition 165 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-17.html', '2026-11-20')),
    m('REVENU', 'Redéployer une partie des exonérations de cotisations patronales supprimées pour financer 150 000 emplois associatifs', False, src('La France humaniste, programme « Réussir à nouveau », chapitre 17, proposition 170 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-17.html', '2026-11-20')),
    m('PATRIMOINE', 'Remplacer la taxe foncière par une taxe sur le foncier nu (non bâti), affectée aux collectivités qui en modulent le taux, avec péréquation entre communes', False, src('La France humaniste, programme « Réussir à nouveau », chapitre 12, proposition 109 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-12.html', '2026-11-20')),
    m('PATRIMOINE', "Exonérer jusqu'à 100 000 € par bénéficiaire les successions et donations à des personnes hors famille sans lien de subordination", False, src('La France humaniste, programme « Réussir à nouveau », chapitre 17, proposition 172 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-17.html', '2026-11-20')),
    m('PATRIMOINE', "Exonérer de droits de succession la transmission de son vivant du capital et de la direction d'une entreprise, sous conservation des titres (réforme du pacte Dutreil)", False, src('La France humaniste, programme « Réussir à nouveau », chapitre 23, proposition 235 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-23.html', '2026-11-20')),
    m('PATRIMOINE', "Défiscaliser intégralement les transmissions réalisées de son vivant, en contrepartie d'une imposition unique et renforcée des successions", False, src('LCP, « Dominique Villepin veut une "nouvelle abolition des privilèges" et un "big bang" fiscal », 28/08/2026', 'https://lcp.fr/actualites/presidentielle-2027-dominique-villepin-veut-une-nouvelle-abolition-des-privileges-et-un', '2026-08-28')),
    m('CONSOMMATION', "Moduler les accises pour maintenir le carburant entre 1,75 et 2,50 €/litre et encadrer le prix du gaz entre une et deux fois celui de l'électricité", False, src('La France humaniste, programme « Réussir à nouveau », chapitre 1, proposition 004 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-1.html', '2026-11-20')),
    m('CONSOMMATION', 'Créer une taxe environnementale intégrant une tarification carbone et une taxe de prévention regroupant les taxes comportementales et sanitaires', False, src('La France humaniste, programme « Réussir à nouveau », chapitre 5, proposition 048 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-5.html', '2026-11-20')),
    m('CONSOMMATION', "Réorienter la fiscalité gaz/électricité en faveur de l'électricité, supprimer les CEE sur l'électricité et la part abonnement de la CTA", False, src('La France humaniste, programme « Réussir à nouveau », chapitre 12, proposition 116 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-12.html', '2026-11-20')),
    m('CONSOMMATION', "Instaurer une taxe à l'acte sur les contenus culturels ou de divertissement générés par IA, finançant la création humaine", False, src('La France humaniste, programme « Réussir à nouveau », chapitre 24, proposition 245 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-24.html', '2026-11-20')),
    m('CONSOMMATION', "Taxer les billets d'entrée des grandes salles et festivals lucratifs pour financer les petites salles de spectacle", False, src('La France humaniste, programme « Réussir à nouveau », chapitre 24, proposition 248 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-24.html', '2026-11-20')),
    m('SOCIETES', "Assujettir à la CSG la consommation de tokens d'IA des entreprises pour financer la protection sociale", False, src('La France humaniste, programme « Réussir à nouveau », chapitre 16, proposition 159 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-16.html', '2026-11-20')),
    m('SOCIETES', "Scinder le crédit d'impôt recherche en deux options : taux majoré et contrôlé pour la deeptech, abattement semi-automatique plus faible pour les autres", False, src('La France humaniste, programme « Réussir à nouveau », chapitre 21, proposition 213 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-21.html', '2026-11-20')),
    m('SOCIETES', "Financer un fonds européen de la création par des prélèvements sur les profits des plateformes, maisons de vente et moteurs d'IA", False, src('La France humaniste, programme « Réussir à nouveau », chapitre 11, proposition 103 (présenté le 20/11/2026)', 'https://lafrancehumaniste.fr/programme/reussir-a-nouveau/chapitre-11.html', '2026-11-20')),
]
C['glucksmann']["measures"].append(m('SOCIETES', "Étendre l'assiette de financement du modèle social à l'IA, en prélevant là où l'IA crée de la valeur", False, src('Maddyness (débat IA du 4 décembre)', 'https://www.maddyness.com/2026/12/04/presidentielle-2027-ce-quil-faut-retenir-du-debat-sur-lia-avec-le-pen-retailleau-attal-philippe-et-glucksmann/', '2026-12-04')))

# Revue et veille du 08/12/2026
C['attal']["measures"] += [
    m("PRODUCTION", "Plafonnement des impôts de production à 3 % de la valeur ajoutée", False, src("FEDOM, lettre n°699 (audition France Industrie du 02/12/2026)", "https://fedom.org/2026/12/07/lettre-hebdomadaire-dinformation-de-la-fedom-n699-lundi-7-decembre-2026/", "2026-12-07")),
    m("PATRIMOINE", "Fiscalité adaptée au portage du foncier agricole (modalités non précisées)", False, src("attalpresident.fr – Mon programme (173 mesures, mis à jour le 27/11/2026)", "https://attalpresident.fr/programme", "2026-11-27")),
    m("PATRIMOINE", "Assurance-vie orientée vers le financement des PME (modalités non précisées)", False, src("attalpresident.fr – Mon programme (173 mesures, mis à jour le 27/11/2026)", "https://attalpresident.fr/programme", "2026-11-27")),
]
C['branco']["measures"] += [
    m("REVENU", "Suppression de l'abattement fiscal de 10 % sur les pensions de retraite", False, src("« La Voie » (Les Ruches, ruches.org/le-projet), relevé swipeyourpresident.com", "https://swipeyourpresident.com/programmes/juan-branco", "2026-12-04")),
    m("REVENU", "Baisse des cotisations sur les salaires financée par la TVA sociale, sans taux publié", False, src("« La Voie » (Les Ruches, ruches.org/le-projet), relevé swipeyourpresident.com", "https://swipeyourpresident.com/programmes/juan-branco", "2026-12-04")),
    m("REVENU", "Non-déclaration d'un compte à l'étranger érigée en délit ; récompense des signalements de fraude fiscale, toute fraude de plus de 50 000 € signalée au parquet", False, src("« La Voie » (Les Ruches, ruches.org/le-projet), relevé swipeyourpresident.com", "https://swipeyourpresident.com/programmes/juan-branco", "2026-12-04")),
    m("REVENU", "« Taxation universelle » sur le modèle américain, sans précision publiée", False, src("« La Voie » (Les Ruches, ruches.org/le-projet), relevé swipeyourpresident.com", "https://swipeyourpresident.com/programmes/juan-branco", "2026-12-04")),
    m("SOCIETES", "Suppression des allègements de cotisations hérités du CICE", False, src("« La Voie » (Les Ruches, ruches.org/le-projet), relevé swipeyourpresident.com", "https://swipeyourpresident.com/programmes/juan-branco", "2026-12-04")),
    m("SOCIETES", "Suppression des niches fiscales liées au mécénat", False, src("« La Voie » (Les Ruches, ruches.org/le-projet), relevé swipeyourpresident.com", "https://swipeyourpresident.com/programmes/juan-branco", "2026-12-04")),
    m("PRODUCTION", "Suppression de 30 cotisations et 20 petits impôts, dont les cotisations de formation professionnelle (15 Md€ selon le programme)", False, src("« La Voie » (Les Ruches, ruches.org/le-projet), relevé swipeyourpresident.com", "https://swipeyourpresident.com/programmes/juan-branco", "2026-12-04")),
    m("PRODUCTION", "Taxe sur les fournisseurs d'accès à internet pour financer les médias, répartie selon le choix des contribuables, sans taux publié", False, src("« La Voie » (Les Ruches, ruches.org/le-projet), relevé swipeyourpresident.com", "https://swipeyourpresident.com/programmes/juan-branco", "2026-12-04")),
    m("CONSOMMATION", "Collecte automatique de la TVA par les banques", False, src("« La Voie » (Les Ruches, ruches.org/le-projet), relevé swipeyourpresident.com", "https://swipeyourpresident.com/programmes/juan-branco", "2026-12-04")),
    m("PATRIMOINE", "Assurance-vie ramenée au droit commun des droits de succession", False, src("Programme de Juan Branco 2027 (Les Ruches, « La Voie »), relevé monpresident2027.fr", "https://monpresident2027.fr/programme-juan-branco-2027.html", "2026-12-04")),
    m("PATRIMOINE", "Taxe foncière modulée selon le nombre de biens détenus dans le monde, sans barème publié", False, src("« La Voie » (Les Ruches, ruches.org/le-projet), relevé swipeyourpresident.com", "https://swipeyourpresident.com/programmes/juan-branco", "2026-12-04")),
]
C['lisnard']["measures"] += [
    m("SOCIETES", "Instaurer un amortissement accéléré des investissements, notamment d'innovation et de robotique, éventuellement immédiat pour les robots", False, src("Nouvelle Énergie, « Face à France Industrie, David Lisnard présente ses propositions… » (rencontre du 02/12/2026)", "https://www.unenouvelleenergie.fr/face-a-france-industrie-david-lisnard-presente-ses-propositions-pour-refaire-de-la-france-une-grande-puissance-industrielle/", "2026-12-04")),
    m("CONSOMMATION", "Préserver la taxe de séjour comme taxe affectée au tourisme", False, src("Nouvelle Énergie, « Grand Oral du tourisme : David Lisnard veut libérer les entreprises… » (Grand Oral du 01/12/2026)", "https://www.unenouvelleenergie.fr/grand-oral-du-tourisme-david-lisnard-veut-liberer-les-entreprises-et-renforcer-lattractivite-de-la-france/", "2026-12-04")),
    m("SOCIETES", "Garantir la stabilité fiscale pendant cinq ans, sauf circonstances exceptionnelles", False, src("Nouvelle Énergie, « Grand Oral du tourisme : David Lisnard veut libérer les entreprises… » (Grand Oral du 01/12/2026)", "https://www.unenouvelleenergie.fr/grand-oral-du-tourisme-david-lisnard-veut-liberer-les-entreprises-et-renforcer-lattractivite-de-la-france/", "2026-12-04")),
]

# Revue et veille du 11/12/2026 (revue de Markovic, Mathieu, Philippe, Philippot, Platret ; veille)
S_PHI_PS = src("Public Sénat, premier meeting d'Édouard Philippe (Adidas Arena), 05/07/2026", "https://www.publicsenat.fr/actualites/politique/presidentielle-pour-son-premier-meeting-edouard-philippe-joue-la-carte-du-bon-pere-de-famille-qui-veut-preparer-lavenir-de-nos-enfants", "2026-07-05")
C['philippe']["measures"] += [
    m("CONSOMMATION", "Moderniser l'octroi de mer dans les outre-mer, sans le supprimer (modalités non précisées)", False, S_PHI_SW("Outre-mer et Mayotte")),
    m("PATRIMOINE", "Créer un « super Dutreil agricole » allégeant la fiscalité des transmissions d'exploitations agricoles", False, S_PHI_SW("Entreprises, industrie et agriculture")),
    m("PATRIMOINE", "Pérenniser l'exonération des donations aux enfants et petits-enfants destinées à l'achat d'un premier logement", False, S_PHI_SW("Logement")),
    m("REVENU", "Supprimer des niches fiscales, sans liste publiée", False, S_PHI_PS),
    m("REVENU", "Faire contribuer davantage les ménages les plus aisés, sans modalité publiée", False, S_PHI_PS),
]
S_FP_PR = src("Polradar, page candidat Florian Philippot (plan d'urgence énergétique des Patriotes du 20/03/2026, entretien Télématin du 09/05/2026)", "https://polradar.fr/en/candidates/philippot/", "2026-12-10")
C['philippot']["measures"] += [
    m("CONSOMMATION", "Baisser de 20 centimes par litre l'accise sur les carburants", False, S_FP_PR),
    m("CONSOMMATION", "Ramener la TVA sur les carburants de 20 % à 5,5 % après la sortie de l'Union européenne", False, S_FP_PR),
    m("PATRIMOINE", "Simplifier le mécénat en faveur du patrimoine", False, src("Polradar, page candidat Florian Philippot (relève le Projet pour la France 2026, v2)", "https://polradar.fr/candidats/philippot/", "2026-12-10")),
]
C['polony']["measures"] += [
    m("SOCIETES", "Taxer les gains de l'intelligence artificielle et de la robotisation reversés en dividendes, le produit finançant notamment les retraites ; taux non publié", False, src("npolony.fr, « 15 mesures » (décembre 2026)", "https://www.npolony.fr/projet/mesures", "2026-12-10")),
    m("PATRIMOINE", "Dégager 5 Md€ de recettes par la fiscalité des très hauts patrimoines et des héritages de plusieurs millions d'euros ; barème non publié", False, src("npolony.fr, « 15 mesures » (programme-mesures.pdf, v1.0, décembre 2026)", "https://www.npolony.fr/projet/mesures/programme-mesures.pdf", "2026-12-10")),
]
C['attal']["measures"] += [
    m("REVENU", "Précision du 10/12/2026 : CSG supprimée sur les salaires inférieurs à 3 000 € brut par mois à partir de l'été 2027, gain net allant jusqu'à 270 € par mois", False, src("attalpresident.fr, intelligence artificielle et salaires", "https://attalpresident.fr/actualites/intelligence-artificielle-gabriel-attal-salaires", "2026-12-10")),
    m("REVENU", "« Droit au brut » chiffré à environ 40 Md€, financés par un gel des dépenses de l'État, la fin des doublons administratifs, la réforme du chômage et un gel d'un an des prestations", False, src("attalpresident.fr, déplacement dans la Manche", "https://attalpresident.fr/actualites/gabriel-attal-manche-droit-au-brut", "2026-12-10")),
]
C['lisnard']["measures"].append(m("REVENU", "Maintenir l'abattement fiscal de 10 % des retraités et s'opposer à l'abaissement de son plafond à 1 000 € prévu par le gouvernement", False, src("La DH (AFP), « Présidentielle : Lisnard se pose en meilleur antidote contre les extrêmes », 10/12/2026", "https://www.dhnet.be/dernieres-depeches/2026/12/10/presidentielle-lisnard-se-pose-en-meilleur-antidote-contre-les-extremes-CWOOO44Z6VC3PLZAMNIKGGB6RY/", "2026-12-10")))

# Revue et veille du 14/12/2026 (revue d'Arthaud, Asselineau, Mélenchon, Villepin, Zemmour ; veille)
S_VIL_EM = src("Economie Matin, « Retraites : Villepin veut supprimer l'abattement fiscal de 10 % pour les plus aisés » (d'après franceinfo)", "https://www.economiematin.fr/retraites-abattement-fiscal-10-pour-cent-dominique-de-villepin", "2026-12-13")
S_VIL_BB = src("La France humaniste, chronique « Big Bang : la règle républicaine »", "https://lafrancehumaniste.fr/articles/big-bang-la-regle-republicaine.html", "2026-08-28")
S_VIL_ECO = src("La France humaniste, programme économique en 20 propositions (non daté, consulté le 14/12/2026)", "https://lafrancehumaniste.fr/programme/economie.html", "2026-12-14")
C['villepin']["measures"] += [
    m("REVENU", "Supprimer l'abattement fiscal de 10 % sur les pensions des retraités aisés (seuil cité « autour de 2 000 € », assiette non précisée), en le maintenant pour les retraités modestes", False, S_VIL_EM),
    m("REVENU", "Relever la CSG d'un peu plus d'un point par an sur deux quinquennats pour basculer plus de 200 Md€ de cotisations, plus un demi-point pour amorcer le Fonds France", False, S_VIL_BB),
    m("REVENU", "Maintenir le quotient familial", False, S_VIL_BB),
    m("CONSOMMATION", "Maintenir le taux réduit de TVA sur les produits de première nécessité", False, S_VIL_BB),
    m("PATRIMOINE", "Rendement annoncé de l'impôt unique sur la fortune : environ 8 Md€ de plus", False, S_VIL_BB),
    m("CONSOMMATION", "Taxe environnementale d'un rendement annoncé d'environ 9 Md€, avec un dividende climat reversé aux ménages", False, S_VIL_BB),
    m("REVENU", "Exiger dans la Constitution une majorité des 3/5 pour créer un impôt ou une niche ; code fiscal ramené à environ 40 pages", False, S_VIL_ECO),
    m("SOCIETES", "Réserver le crédit d'impôt recherche aux activités menées en France", False, S_VIL_ECO),
]
C['asselineau']["measures"].append(m("PATRIMOINE", "Rétablir une taxe d'habitation pour redonner des marges financières aux communes, sans taux ni assiette", False,
    src("UPR, F. Asselineau invité de C. Houdiakova sur Tocsin", "https://upr.fr/medias/francois-asselineau-invite-de-clemence-houdiakova-sur-tocsin-07-12-2026", "2026-12-07")))
S_LFI_SP = src("Plan thématique LFI « Défendre un sport populaire »", "https://melenchon2027.fr/programme/plans-thematiques/sport/", "2026-12-11")
C['melenchon']["measures"] += [
    m("REVENU", "Barème de l'impôt sur le revenu à 14 tranches, de 0 % à 70 % au-delà de 400 000 € par part, proposé par amendement des députés LFI au PLF 2027 (n° I-316, rejeté) ; non repris dans le livre-programme", False,
      src("Assemblée nationale, amendement n° I-316 au projet de loi de finances pour 2027 (É. Coquerel et autres)", "https://www.assemblee-nationale.fr/dyn/17/amendements/3210A/AN/316.pdf", "2026-10-07")),
    m("REVENU", "Rendement annoncé de la suppression des niches fiscales : 22 Md€ ; impôt universel : 5 Md€", False,
      src("L'Avenir en commun, « Faire la révolution fiscale » (édition 2027, consulté le 14/12/2026)", "https://www.lavenirencommun.org/programme/une-economie-au-service-des-besoins/faire-la-revolution-fiscale/", "2026-12-14")),
    m("CONSOMMATION", "Rétablir la TVA à 20 % pour les établissements lucratifs fondés sur des animaux captifs", False,
      src("Plan thématique LFI « Condition animale »", "https://melenchon2027.fr/programme/plans-thematiques/condition-animale/", "2026-12-08")),
    m("CONSOMMATION", "Créer une taxe sur la vente d'équipements sportifs", False, S_LFI_SP),
    m("SOCIETES", "Relever les prélèvements sur les paris sportifs et les jeux et déplafonner leur affectation au sport", False, S_LFI_SP),
    m("SOCIETES", "Étendre la taxe Buffet aux droits de diffusion internationaux, la rendre progressive et refuser les exonérations fiscales et sociales des instances sportives", False, S_LFI_SP),
    m("SOCIETES", "Conditionner la défiscalisation outre-mer à des objectifs sociaux et écologiques, dont le logement social", False,
      src("Plan thématique LFI « Faire des Outre-mer des avant-gardes »", "https://melenchon2027.fr/programme/plans-thematiques/outre-mer/", "2026-12-10")),
    m("REVENU", "Supprimer les avantages fiscaux accordés aux cultes non prévus par la loi de 1905", False,
      src("Plan thématique LFI « Laïcité »", "https://melenchon2027.fr/programme/plans-thematiques/laicite/", "2026-12-08")),
    m("PRODUCTION", "Faire financer la politique de l'eau par les pollueurs (industrie, agro-industrie), payée aujourd'hui à 53 % par les ménages selon le plan", False,
      src("Plan thématique LFI « Eau »", "https://melenchon2027.fr/programme/plans-thematiques/eau/", "2026-12-01")),
]
C['lisnard']["measures"].append(m("REVENU", "Baisser la CSG de 3 points pour chaque actif afin d'augmenter le salaire net (meeting de Lyon du 13/12/2026) ; répartition entre CSG déductible et non déductible non précisée", False,
    src("Boursorama (Reuters), « En meeting à Lyon, Lisnard entend libérer la France réelle »", "https://www.boursorama.com/actualite-economique/actualites/en-meeting-a-lyon-lisnard-entend-liberer-la-france-reelle-c55d0f71821de3619fe7d6e9a4b87e54", "2026-12-13")))
C['retailleau']["measures"].append(m("SOCIETES", "Le 13/12/2026, baisse annoncée de 40 Md€ des charges et impôts des entreprises (30 Md€ annoncés en octobre)", False,
    src("Le JDD, entretien avec Bruno Retailleau", "https://www.lejdd.fr/politique/bruno-retailleau-a-propos-de-david-lisnard-le-candidat-dont-je-me-sens-le-plus-proche-191220", "2026-12-13")))
C['polony']["measures"].append(m("REVENU", "Financer la hausse des salaires par la suppression de niches fiscales et d'aides aux entreprises et une taxation accrue des très hauts revenus, gros héritages, capital et retraités aisés", False,
    src("Politique Matin, passage de N. Polony sur franceinfo le 12/12/2026", "https://www.politiquematin.fr/natacha-polony-franceinfo-250-euros-salaires-csg-12-decembre-2026", "2026-12-12")))

# Revue et veille du 15/12/2026 (revue d'Attal, Batho, Becht, Polony, Retailleau ; veille)
S_POL_15 = src("npolony.fr, « 15 mesures » (programme-mesures.pdf, v1.0, décembre 2026)", "https://www.npolony.fr/projet/mesures/programme-mesures.pdf", "2026-12-10")
S_POL_OM = src("npolony.fr, livre « Outre-mer » (version du 29/11/2026)", "https://www.npolony.fr/projet/outre-mer", "2026-11-29")
C['polony']["measures"] += [
    m("REVENU", "Réaliser 30 Md€ d'économies sur les niches fiscales ; liste des niches non publiée", False, S_POL_15),
    m("PATRIMOINE", "Taxer plus fortement les multipropriétaires en zone tendue ; taux non publié", False, S_POL_15),
    m("CONSOMMATION", "Supprimer progressivement l'octroi de mer sur les produits importés sans équivalent local, le maintenir sur ceux concurrençant la production locale, avec compensation des communes", False, S_POL_OM),
    m("PRODUCTION", "Préserver les exonérations de cotisations LODEOM et exonérer de façon ciblée les heures supplémentaires au-delà d'un quota dans les petites entreprises ultramarines", False, S_POL_OM),
]
C['becht']["measures"].append(m("PATRIMOINE", "Ne plus alourdir l'impôt de ceux qui investissent (sans mesure chiffrée)", False, S_BECHT(4)))
S_ATTAL_AK = src("attalpresident.fr, présentation du programme économique (Aktionnaire)", "https://attalpresident.fr/actualites/gabriel-attal-aktionnaire-programme-economique", "2026-12-11")
C['attal']["measures"] += [
    m("PATRIMOINE", "Opposition à la taxe Zucman ; viser une taxation minimale internationale des grandes fortunes et un mécanisme pour les quelque 18 000 foyers très aisés sans impôt sur le revenu", False, S_ATTAL_AK),
    m("PATRIMOINE", "Exonération totale de plus-value pour une cession agricole à un jeune installé, abattement majoré pour un bail long consenti à un jeune, « pacte fiscal de transmission » (sans chiffres)", False,
      src("Réussir, propositions des candidats sur l'installation (débat Agridées, représentante de la campagne)", "https://www.reussir.fr/articles/presidentielle-2027-quelles-propositions-des-candidats-sur-linstallation-et-la-viabilite", "2026-12-02")),
]
C['retailleau']["measures"] += [
    m("PATRIMOINE", "Réformer les produits d'épargne : simplifier les supports et rendre la fiscalité plus incitative pour l'investissement productif de long terme, sans taux publié", False,
      src("Programme officiel (avecretailleau.fr/projet), relayé par Votons 2027 – économie", "https://votons-2027.fr/candidats/retailleau/programme/economie", "2026-12-06")),
    m("CONSOMMATION", "Conserver l'octroi de mer lorsqu'une différence de taux est économiquement justifiée, avec une évaluation systématique de son effet sur les prix", False,
      src("Outremers le mag, réponses de Bruno Retailleau", "https://www.outremerlemag.fr/politique/1057-presidentielle-2027-reponses-de-bruno-retailleau", "2026-09-10")),
]
C['lisnard']["measures"].append(m("CONSOMMATION", "Supprimer la part de l'État dans l'accise sur l'électricité", False,
    src("LCP, « Présidentielle 2027 : retraites, immigration, santé… que propose David Lisnard ? »", "https://lcp.fr/actualites/presidentielle-2027-retraites-immigration-sante-que-propose-david-lisnard-446793", "2026-12-14")))

ids_retraite = [s["id"] for s in json.load(open(sys.argv[2], encoding="utf-8"))["scenarios"] if s["type"] == "candidate"]
manquants = set(ids_retraite) - set(C); en_trop = set(C) - set(ids_retraite)
assert not manquants and not en_trop, (manquants, en_trop)
out = {"formatVersion": 1, "publishedAt": MAJ,
       "cotisations": {"pass": 48900, "oldAgeCapped": .069, "oldAgeUncapped": .004, "agircT1": .0401, "agircT2": .0972, "cet": .0014,
                       "source": "PASS 2027 : 48 900 € (arrêté du 18 novembre 2026, JO du 28 novembre 2026) ; taux salariés 2026 du secteur privé : vieillesse 6,90 % + 0,40 %, Agirc-Arrco et CEG 4,01 % / 9,72 %, CET 0,14 %"},
       "reference": reference, "candidates": [C[i] for i in ids_retraite]}
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=2)
open(sys.argv[1], "a").write("\n")
print(len(C), "candidats")
