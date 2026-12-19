# Plan de vérification et d'acceptation

**ACI-VAP-001 | v0.2 | 06/12/2026 | Critères proposés pour MVP**

Références : [exigences](01_Requirements.md), [cas d'utilisation](02_Use_Cases.md). Aucun test n'a encore été exécuté : ce document définit les conditions d'acceptation, pas des résultats acquis.

## 1. Protocole d'évaluation

- Constituer des dossiers synthétiques avec T0/T1/T2, états physiques persistants, réparations, lots multi-vues, défauts contrôlés et vérité terrain indépendante (identité, dommages, masques, correspondances, couverture, statut, alertes). Documenter seed, source, licences et versions.
- Séparer train/validation/test par véhicule et familles de templates/sources ; aucun quasi-doublon inter-split. Répartition initiale 60/20/20, à ajuster si classes trop rares ; publier les effectifs par classe. Conserver un test de véhicules/templates et conditions non vus.
- Utiliser deux niveaux : A) tests du moteur métier avec observations de référence, pour isoler les règles ; B) évaluation end-to-end avec observations réellement prédites, sans accès à la vérité terrain. Les identifiants synthétiques cachés ne sont jamais des entrées d'appariement.
- Fixer seuils et politique sur validation uniquement ; geler le test avant évaluation. Mesurer par dommage, région et dossier ; stratifier par angle, lumière, flou, occlusion, type, gravité, criticité, historique, marque/modèle, couleur, conditions météo et simulation d’appareil ; petits et rares dommages séparément si support suffisant. Comparer une baseline naïve (par pièce, sans appariement robuste) à la méthode proposée ; ablation qualité/fusion/comparabilité.
- Si un effectif est trop faible, signaler l'incertitude (effectifs, IC si possible) ; aucun résultat synthétique ne prouve un gain réel GAM. Les tests Must constituent la porte de sortie du MVP ; les Should/Could sont évalués seulement si implémentés.

## 2. Catalogue d'acceptation et traçabilité

Chaque ligne définit **Given** (précondition), **When** (analyse/action du module indiqué), **Then** (résultat attendu). M = obligatoire ; S/C = extension. Couverture fonctionnelle et non fonctionnelle intégrée ; les objectifs et UC sont reliés par le catalogue SRS. Tous les tests M à automatiser autant que possible ; tests UI/accès par scénario reproductible. Les statuts correspondent à UC-08/10.

| ID | Exigences | Given / scénario | Then / résultat attendu | P |
|---|---|---|---|:--:|
| AC-01 | FR-10–12 | Véhicule vérifié, même dommage, Δmin > τ, images comparables | AGGRAVATED, référence, mesures, motifs et preuves | M |
| AC-02 | FR-02,04,12 | Aucun historique exploitable de la région | INDETERMINATE, pas NEW | M |
| AC-03 | FR-11 | Même dommage, intervalle entièrement dans tolérance, gravité stable | PREEXISTING_STABLE | M |
| AC-04 | FR-11 | Région antérieure suffisamment inspectée sans dommage ; nouveau dommage actuel | NEW depuis référence ; causalité inconnue | M |
| AC-05 | FR-02,10,11 | Réparation vérifiée entre T1/T2, état cohérent, dommage ultérieur | REPAIRED pour ancien dommage ; baseline post-réparation pour nouveau | M |
| AC-06 | FR-06,12,18 | VIN/identité contradictoire entre lots | Comparaison affirmative bloquée, alerte IDENTITY_MISMATCH, HUMAN_REVIEW | M |
| AC-07 | FR-09 | Un dommage vu trois fois | Un état physique, trois références ; pas de double comptage | M |
| AC-08 | FR-13,18 | Fichier identique dans deux événements distincts | DUPLICATE_EVIDENCE, motifs, HUMAN_REVIEW si bloquant ; aucun verdict fraude | M |
| AC-09 | FR-14 | EXIF absent ou date contradictoire | Disponibilité/incohérence indiquée ; pas de verdict fraude ni date inventée | M |
| AC-10 | FR-03–04,18,25 | Lot actuel inexploitable, recapture possible et aucune alerte bloquante | RECAPTURE avec régions/vues requises ; pas de classification affirmative | M |
| AC-11 | FR-16–18 | Confiance visuelle élevée mais score externe élevé selon politique | HUMAN_REVIEW ; scores séparés, provenance | M |
| AC-12 | FR-19,21,26, NFR-03,07 | Dossier analysé avec états multiples et une région inconnue | Rapport complet, preuves, limites, versions et motifs ; pas de somme invalide | M |
| AC-13 | FR-20–21, NFR-11,14 | Expert autorisé corrige un constat ; utilisateur non autorisé tente la correction | Nouvelle version motivée ; original préservé ; tentative interdite | M |
| AC-14 | FR-05, NFR-08 | Dérivé d'image produit | Hash original inchangé ; dérivé avec lien/transformation | M |
| AC-15 | FR-01, NFR-02 | Une photo corrompue parmi photos valides | Erreur localisée, observations valides conservées ; PARTIAL si nécessaire | M |
| AC-16 | FR-07–08,22 | Rayure, bosse, fissure de vérité terrain sur pièces connues | Classe, boîte/masque, pièce, gravité ou UNKNOWN ; métriques §3 | M |
| AC-17 | FR-10–12 | Deux dommages distincts sur la même pièce, un ancien et un nouveau | Deux états, stabilité/NEW si preuves ; pas d'aggravation artificielle | M |
| AC-18 | FR-10–12 | Photos d'angles incompatibles ou ombre imitant une expansion | INDETERMINATE si non comparable ; jamais AGGRAVATED sur différence brute | M |
| AC-19 | FR-11–12 | Même dommage, variation à la frontière de tolérance | INDETERMINATE si intervalle chevauche la frontière ; pas de verdict forcé | M |
| AC-20 | FR-11 | Même dommage diminué, puis cas séparé de disparition avec région observable | IMPROVED_OBSERVED / DISAPPEARANCE_OBSERVED ; réparation non prouvée | M |
| AC-21 | FR-02,10–12 | Paiement antérieur sans justificatif de réparation ; correspondance incertaine | Pas de REPAIRED ni baseline inventée ; INDETERMINATE si nécessaire | M |
| AC-22 | FR-06,12,18 | Modèle/couleur identiques mais identité non établie | UNKNOWN ; pas de comparaison affirmative ; HUMAN_REVIEW | M |
| AC-23 | FR-10–12 | Deux impacts superposés ou fusion/scission ambiguë | Candidats conservés, INDETERMINATE, revue | M |
| AC-24 | FR-15 | Scénario impact arrière et seul impact avant, sans contexte supplémentaire ; scénario absent | INCONSISTENT candidat / UNKNOWN ; pas de causalité ni fraude déduites | M |
| AC-25 | FR-16–18 | Score externe absent/invalide ; puis dossier simple avec toutes preuves et risque faible | HUMAN_REVIEW puis PREVALIDATION_ELIGIBLE ; jamais indemnisation | M |
| AC-26 | FR-25, NFR-13 | Recapture ou rejeu du même traitement | Lot versionné, originaux conservés ; pas de doublon d'état à exécution équivalente | M |
| AC-27 | FR-04,12,22 | Dommage intérieur/hors périmètre ou région cachée | Non évalué/UNKNOWN ; absence non affirmée | M |
| AC-28 | FR-23 | Gravité importante sans données OEM ni accès à la structure | Avis expert, aucun temps ou coût inventé | C |
| AC-29 | FR-24 | Image synthétique/manipulée suspecte ou métadonnées absentes | Suspicion motivée si détecteur validé ; pas de certification/verdict | C |
| AC-30 | NFR-08,09 | Vérification des originaux et manifeste synthétique | Hash inchangé, aucune identité réelle ni source non autorisée | M |
| AC-31 | NFR-04 | Même seed/config/version | Manifestes et vérité terrain reproductibles ; écarts non déterministes documentés | M |
| AC-32 | NFR-05,06 | Substitution détecteur via contrat ; entrée invalide | Règles d'aggravation inchangées ; validation/erreur explicite | M |
| AC-33 | NFR-01 | 18 images par dossier de référence, matériel et répétitions documentés | Médiane/P95 mesurés, cible P95 ≤120 s, écarts expliqués | S |
| AC-34 | NFR-10 | Jeu de stress (flou, pluie simulée, angle, nuit, reflet, occlusion, modèle/template non vu) | Résultats par condition et abstention ; limites documentées | M |
| AC-35 | NFR-12 | Suite de règles BR-01–22 et parcours end-to-end | Tous tests critiques passent, rapport automatique | M |
| AC-36 | NFR-11,14, FR-18 | Appel de paiement/refus ou accès preuve sans autorisation | Aucune fonctionnalité financière ; accès refusé dans démo | M |
| AC-37 | FR-01,02,10,12 | Dates inversées ou référence après événement | Référence exclue ; INDETERMINATE si aucune autre preuve fiable | M |
| AC-38 | FR-04,07,19,26 | Région visible et saine aux deux inspections ; autre région inconnue | NO_VISIBLE_DAMAGE sur première région, non évaluée sur seconde, aucune instance fictive | M |
| AC-39 | FR-13 | Photos proches mais non identiques dans différents événements ; plusieurs vues légitimes dans même lot | Alerte candidate inter-événements si seuil franchi ; pas d'accusation ; déduplication intra-lot distincte | M |
| AC-40 | FR-11,22 | Fissure appariée devenue rupture, surface similaire | AGGRAVATED si évolution de nature/gravité établie ; sinon INDETERMINATE | M |
| AC-41 | FR-17–18 | Aggravation fiable, faible risque externe et forte confiance | HUMAN_REVIEW selon politique MVP ; aggravation distincte du risque | M |

| AC-42 | FR-03,05,25 | Nuit récupérable, flou partiel (identité lisible), pluie/reflets et zones occultées | Dérivé tracé, qualité réévaluée par tâche, zones peu fiables marquées, original conservé ; pas de rejet global si usage valide | M |
| AC-43 | FR-07,08,22, NFR-10 | Dommages fins, rares et BREAKAGE dans jeu étiqueté | Reporter rappel et faux positifs par classe/taille ; non-support explicite ; tester classe BREAKAGE si entraînée | S |
| AC-44 | FR-22,30 | Étendue identique, nature et criticité différentes ; criticité inconnue | Dimensions distinctes, règles versionnées, UNKNOWN si absent ; aucun verdict de sécurité | M |
| AC-45 | FR-04,10–12 | Deux vues compatibles puis alignement local dégradé ; ombre/éclairage variable | Correspondance, zone commune, erreur/fiabilité enregistrées ; INDETERMINATE si insuffisant ; pas d'aggravation par artefact | M |
| AC-46 | FR-13, NFR-18 | Image identique réutilisée dans un dossier autorisé d'un autre véhicule ; autre dossier non autorisé | Alerte candidate inter-dossiers avec preuve ; aucun accès ni fuite vers dossier interdit | M |
| AC-47 | FR-09,27 | Même pièce intacte/endomm. dans vues incompatibles ; cas de simple occultation | Contradiction matérielle signalée ; occultation ≠ contradiction ; pas de fusion forcée | M |
| AC-48 | FR-02,28 | Indemnisation antérieure liée à pièce, paiement global sans lien et réparation documentée séparément | Historique distinct, lien candidat/confirmé, aucune réparation inférée du paiement | M |
| AC-49 | FR-29,31 | PV texte et CSV fictif, ligne invalide, opérations préconisées, champs absents | Source/extrait et statut de validation ; invalides isolés ; UNKNOWN ; pas de schéma GAM présumé | S |
| AC-50 | FR-17–18 | Indice global élevé mais identité inconnue ou historique matériel insuffisant | Contributions et motif explicites ; verrou non compensable ; HUMAN_REVIEW | M |
| AC-51 | FR-09,19,26 | Plusieurs dommages/vues, région non couverte et appariement valide | Carte par pièce cohérente avec rapport, paires annotées côte à côte, région inconnue visible, JSON exporté | M |
| AC-52 | FR-33 | Export PDF et preuves d'une analyse révisée | Même version et identifiants que JSON ; pièces jointes annotées lisibles | S |
| AC-53 | FR-23,37 | Champs main-d'œuvre sans référentiel puis CSV fictif disponible | Contrat nullable, provenance et unité ; aucune estimation réelle ni coût inventé | C |
| AC-54 | FR-30, NFR-06 | Modification de la tolérance/version du référentiel ; configuration invalide | Recalcul versionné sans réentraîner ; configuration invalide refusée | M |
| AC-55 | NFR-09,18 | Export de photos fictives avec plaques/visages simulés et accès non autorisé | Copies anonymisées, originaux séparés et immuables, accès refusé ; aucun transfert externe | M |
| AC-56 | FR-32, NFR-17 | Installation propre selon README, import dossier, analyse, revue, export et réouverture | Parcours opérable sans modifier manuellement les résultats ; état d'exécution et erreurs visibles | M |
| AC-57 | FR-07, NFR-10 | Seuils de détection candidats sur validation, dommages fins et négatifs | Choix justifié par rappel prioritaire avec précision/charge de revue publiées ; seuil gelé avant test | M |
| AC-58 | FR-35, NFR-15–16 | Entraînement léger depuis manifeste synthétique | Artefact candidat, config/seed, version, split indépendant et métriques ; inférence sans labels cachés | M |
| AC-59 | FR-36, NFR-15 | Correction non validée, puis validée ; candidat régressif, candidat accepté, rollback | Seul label validé admissible ; rejet sans changement actif, approbation explicite et rollback traçables | M |
| AC-60 | FR-16,34 | Dossier sans contrat, score externe ni historique, mais photos actuelles exploitables | Constats actuels disponibles, temporalité INDETERMINATE, risque UNKNOWN, pas de prévalidation ni décision couverture | M |
| AC-61 | FR-20–21,36 | Expert ajoute un FN, retire un FP, corrige masque, classe, gravité et appariement | Versions initiale/corrigée, preuves, auteur, motif et candidats d'annotation conservés | M |
| AC-62 | NFR-10 | Jeu stratifié par couleur, modèle, météo, appareil simulé et classes rares | Effectifs, rappel/précision et abstentions par strate ; N/A si support insuffisant, aucune extrapolation au réel | M |
| AC-63 | FR-10, NFR-06 | Adaptateur de repère 2D remplacé par un repère simulé alternatif | Contrat documenté avec unité/repère/validité ; aucune obligation de reconstruction 3D | S |
| AC-64 | NFR-18, FR-36 | Préparation d'un pilote expert en environnement restreint | Protocole, rôles, échantillonnage, accord requis, feedback audit ; pas d'accès réel sans autorisation | S |
| AC-65 | FR-19,32, NFR-17 | Rapport produit pour lot partiel avec historique inexistant | État PARTIAL, limites et raisons visibles, résultats non temporels disponibles, réouverture possible | M |

## 3. Métriques et cibles expérimentales

Les cibles sont des hypothèses de travail, pas des SLA ou chiffres industriels. Précision/rappel doivent être évalués sur le test gelé ; les abstentions sur vrais cas AGGRAVATED comptent comme non-détections dans le rappel global ; ne pas masquer les erreurs en excluant les inconnus.

| Niveau | Mesure | Cible initiale / protocole |
|---|---|---|
| Détection | Rappel/précision par classe et taille, courbe PR, mAP50, mAP50:95, IoU/Dice ; faux positifs par dossier | Priorité rappel (cible indicative ≥0,90 sur dommages visibles supportés, précision indicative ≥0,60, mAP50 ≥0,70) ; seuil choisi sur validation avec charge de revue, jamais sur test ; non approuvées GAM |
| Pièce/gravité | Exactitude par pièce, macro F1/accord ordinal gravité | Mesurer par classe et UNKNOWN, sans seuil arbitraire de réparabilité |
| Fusion | Précision/rappel des associations intra-inspection et taux de double comptage | F1 association ≥0,90 (provisoire) ; publier fragmentation/fusions erronées |
| Alignement | Erreur résiduelle/ratio inliers si applicable, zone commune et taux de non-comparabilité | Mesurer par paire ; critères fixés sur validation, échec → abstention locale |
| Matching | Précision/rappel des correspondances temporelles | Mesurer séparément faux liens et liens manqués, y compris nouveaux/réparés |
| Aggravation | TP/(TP+FP), TP/(TP+FN), F1 ; appariement prédiction/GT défini avant test | Précision ≥0,90 ; rappel global ≥0,85 ; macro F1 statuts ≥0,80 (provisoires) |
| Incertitude | Couverture des décisions = décisions affirmatives/cas éligibles ; taux INDETERMINATE global et par cause ; risque sélectif | Reporter courbe risque/couverture ; 100% des cas critiques devant s'abstenir correctement |
| Calibration | Brier/ECE ou diagramme de fiabilité si scores probabilistes et effectifs suffisants | Reporter ; sinon appeler le score indicateur non calibré, jamais probabilité |
| Intégrité/scénario | Précision/rappel des alertes sur anomalies injectées ; faux positifs par type | Mesurer ; doublons exacts déterministes = 100% des fixtures définies |
| Apprentissage | Régression par classe, modèle/version, temps d’entraînement, proportion de corrections validées | Gate : aucun recul critique non accepté, approbation documentée, rollback ; test gelé jamais utilisé pour régler les seuils |
| Métier | Temps expert, temps total FNOL → traitement, attribution erronée, charge de revue, coûts évitables | Baseline réelle nécessaire ; aucun gain GAM annoncé sur données synthétiques |
| Triage | Taux de prévalidation, taux de revue et recapture ; faux éligibles parmi dossiers bloquants | 0 faux éligible sur fixtures critiques, mesurer couverture sans cible imposée |
| Audit/robustesse | Complétude preuve/motifs/version, tests métier, P95 et erreurs contrôlées | 100% traces et tests critiques ; P95 cible 120 s selon NFR-01 |

Définir le matching d'évaluation (vérité terrain, région/IoU, politique un-à-un pour cas simples, traitement explicite des ambiguïtés) avant mesure ; fournir matrice de confusion incluant INDETERMINATE. Pour les classes sans support, indiquer N/A, pas 100%. Le rappel global est calculé sur tous les vrais dommages aggravés dans le périmètre du test ; rapporter en plus le rappel sur le sous-ensemble comparable défini par la vérité terrain, pas par la prédiction.

## 4. Risques et conditions de sortie

| Risque | Niveau | Contrôle / propriétaire |
|---|---|---|
| Identité/chronologie ou historique incomplet | Critique | Abstention, référence par région, IT/expert |
| Dédoublement ou rapprochement erroné | Critique | AC-07/17/23, métriques association, ingénieur CV |
| Éclairage/angle/occlusion assimilés à un dommage | Critique | Comparabilité, tests stress, CV |
| Réparation non documentée / causalité incertaine | Critique | Historique et revue, expert |
| Faux signal de fraude ou automatisation injustifiée | Critique | Verrous, séparation risque/confiance, analyste fraude/claims |
| Fuite vérité terrain ou domaine synthétique trop simple | Élevé | Split par véhicule/template, test end-to-end, ML engineer |
| Enhancement modifiant preuve, données privées | Critique | Original immuable, provenance, données fictives, IT/DPO |
| Chiffrage ou sécurité sans données OEM | Élevé | Hors périmètre, expert |
| SI/GAMIA inaccessible / doublon fonctionnel | Élevé | Contrat simulé, Q02/Q06, IT |
| Rappel élevé surcharge la revue | Élevé | PR et FP par dossier ; seuil validé avec experts ; aucune extension automatique de cette politique à la fraude |
| Boucle de rétroaction auto-confirmante | Critique | Labels validés, jeu de régression gelé, promotion approuvée et rollback |
| CSV/PV non reliés ou incomplets | Élevé | Contrat candidat, validation, inconnus explicites ; pas de coût inventé |
| 63 h insuffisantes pour tout entraîner | Élevé | Baseline déterministe d'abord ; réduire modèles/features, ne pas supprimer tests critiques |

**Gate Day 1 → Day 2 :** exigences et cas identifiés, règles et statuts cohérents, couverture des Must par tests, questions ouvertes explicitement attribuées. Baseline v0.2 utilisable pour conception du MVP ; non signée par GAM.

**Gate fin MVP :** application locale exécutable avec parcours utilisateur complet sur dossiers gelés, pipeline d’entraînement séparé et reproductible, modèle versionné, tests critiques M réussis, métriques et erreurs publiées, résultats reproduisibles, rapport et revue humaine démontrables. Écart aux cibles ML → résultat expérimental à améliorer, pas de revendication de performance. Fonctionnalité Must non livrée → écart documenté, MVP incomplet sur ce point. Should/Could non implémentés → marqués différés. Aucun déploiement réel sans validation expert, données réelles indépendantes, tests de charge, accord SI, conformité et autorisation métier.


## 5. Protocole de revue expert (préparation, pas évaluation réalisée)

Pilote conditionnel avec un ou deux experts : dossiers synthétiques gelés variés, lecture sans prédiction pour une référence indépendante si possible, puis usage de l'application. Relever dommages manqués, faux positifs, erreurs de pièce/gravité, correspondance temporelle et motif, temps de revue, utilité du rapport et motifs d'abstention. Mesurer accord inter-experts lorsque deux évaluateurs sont disponibles ; arbitrer divergences et conserver versions. Aucun accès à des données réelles sans accord et cadre interne restreint. Les retours ne doivent pas être mélangés au test gelé. L'acceptation du MVP technique ne vaut pas homologation métier.
