# Matrice de couverture du design
**ACI-SD | v0.2.1-design | 11/12/2026 | Proposition de conception — non validée GAM.**


**Statut de chaque ligne : DESIGNÉ / test prévu, non implémenté.** Les AC et CR originaux restent normatifs ; leur priorité est conservée. M01–M15 : [ports](03_Data_Contracts.md), S01–S11 et T1–T6 : [pipeline](04_Pipeline_Design.md). Les S/C ne sont pas promises dans les 63 h.
## 1. Exigences → modules
| ID | Priorité | Modules responsables | UC (baseline) |
|---|---|---|---|
| FR-01 | M | M01 | UC-01 |
| FR-02 | M | M01,M08 | UC-02 |
| FR-03 | M | M02 | UC-03 |
| FR-04 | M | M03,M06 | UC-03, UC-07 |
| FR-05 | M | M02 | UC-03 |
| FR-06 | M | M03 | UC-04 |
| FR-07 | M | M04 | UC-05 |
| FR-08 | M | M04 | UC-05 |
| FR-09 | M | M05 | UC-06 |
| FR-10 | M | M06 | UC-07 |
| FR-11 | M | M07 | UC-08 |
| FR-12 | M | M07 | UC-08 |
| FR-13 | M | M08 | UC-09 |
| FR-14 | M | M08 | UC-09 |
| FR-15 | M | M08 | UC-09 |
| FR-16 | M | M01,M09 | UC-10 |
| FR-17 | M | M09 | UC-10 |
| FR-18 | M | M09 | UC-10 |
| FR-19 | M | M10 | UC-11 |
| FR-20 | M | M11 | UC-12 |
| FR-21 | M | M10,M11,M14 | UC-11, UC-12 |
| FR-22 | M | M04 | UC-05 |
| FR-23 | C | M15 | UC-13 |
| FR-24 | C | M15 | UC-14 |
| FR-25 | M | M01,M02,M09 | UC-03, UC-10 |
| FR-26 | M | M10 | UC-11 |
| FR-27 | M | M05,M08 | UC-06, UC-09 |
| FR-28 | M | M01,M08 | UC-02, UC-09 |
| FR-29 | S | M12 | UC-02, UC-15 |
| FR-30 | M | M04,M07,M09,M14 | UC-05, UC-08, UC-10 |
| FR-31 | S | M12 | UC-15 |
| FR-32 | M | M01,M10,M11,M14 | UC-01, UC-11, UC-12 |
| FR-33 | S | M10 | UC-11 |
| FR-34 | M | M06,M07,M10 | UC-07, UC-08, UC-11 |
| FR-35 | M | M13 | UC-16 |
| FR-36 | M | M11,M13 | UC-12, UC-16 |
| FR-37 | C | M12,M15 | UC-13, UC-15 |
| NFR-01 | S | M14 | Transversal |
| NFR-02 | M | M01,M02,M14 | Transversal |
| NFR-03 | M | M07,M10 | Transversal |
| NFR-04 | M | M13 | Transversal |
| NFR-05 | M | M04,M07 | Transversal |
| NFR-06 | M | M01–M15 | Transversal |
| NFR-07 | M | M09,M10 | Transversal |
| NFR-08 | M | M01,M02 | Transversal |
| NFR-09 | M | M01,M13 | Transversal |
| NFR-10 | M | M04,M06,M13 | Transversal |
| NFR-11 | M | M09,M11 | Transversal |
| NFR-12 | M | M07,M09,M14 | Transversal |
| NFR-13 | M | M14 | Transversal |
| NFR-14 | M | M01,M08,M11 | Transversal |
| NFR-15 | M | M13 | Transversal |
| NFR-16 | M | M13,M14 | Transversal |
| NFR-17 | M | M14,M10 | Transversal |
| NFR-18 | M | M01,M08,M13 | Transversal |

## 2. Règles métier → modules
| Règle | Responsable |
|---|---|
| BR-01 | M03,M06,M07 |
| BR-02 | M03,M04,M07 |
| BR-03 | M06,M07 |
| BR-04 | M05,M06,M07 |
| BR-05 | M01,M06,M07 |
| BR-06 | M05 |
| BR-07 | M02,M06,M07 |
| BR-08 | M07,M08,M09 |
| BR-09 | M01,M02 |
| BR-10 | M09,M10 |
| BR-11 | M08 |
| BR-12 | M03,M04,M07 |
| BR-13 | M09 |
| BR-14 | M11 |
| BR-15 | M02,M09 |
| BR-16 | M04,M06,M09 |
| BR-17 | M08 |
| BR-18 | M04,M14 |
| BR-19 | M06,M07,M10 |
| BR-20 | M11,M13 |
| BR-21 | M01,M10,M13 |
| BR-22 | M01,M09 |

## 3. Cas d’utilisation → modules
| UC | Responsable |
|---|---|
| UC-01 Recevoir dossier | M01,M14 |
| UC-02 Consulter historique | M01,M08,M12 |
| UC-03 Contrôler preuves | M02,M03,M09 |
| UC-04 Vérifier véhicule | M03 |
| UC-05 Analyser dommages | M04 |
| UC-06 Consolider multi-vues | M05 |
| UC-07 Comparer inspections | M06 |
| UC-08 Établir aggravation | M07 |
| UC-09 Recouper incohérences | M08 |
| UC-10 Orienter dossier | M09 |
| UC-11 Produire rapport | M10 |
| UC-12 Réviser résultats | M11 |
| UC-13 Aider réparation (C) | M15 |
| UC-14 Examiner manipulation (C) | M15 |
| UC-15 Importer expertise (S) | M12 |
| UC-16 Entraîner et promouvoir | M13 |

## 4. AC → implémentation et validation
| AC | Priorité | Exigences baseline | Modules | Test | Résultat attendu (baseline) |
|---|---|---|---|---|---|
| AC-01 | M | FR-10–12 | M06,M07 | T1,T4 | AGGRAVATED, référence, mesures, motifs et preuves |
| AC-02 | M | FR-02,04,12 | M06,M07 | T1,T4 | INDETERMINATE, pas NEW |
| AC-03 | M | FR-11 | M07 | T1,T4 | PREEXISTING_STABLE |
| AC-04 | M | FR-11 | M07 | T1,T4 | NEW depuis référence ; causalité inconnue |
| AC-05 | M | FR-02,10,11 | M06,M07 | T1,T4 | REPAIRED pour ancien dommage ; baseline post-réparation pour nouveau |
| AC-06 | M | FR-06,12,18 | M03,M07,M09 | T1,T4 | Comparaison affirmative bloquée, alerte IDENTITY_MISMATCH, HUMAN_REVIEW |
| AC-07 | M | FR-09 | M05 | T1,T4 | Un état physique, trois références ; pas de double comptage |
| AC-08 | M | FR-13,18 | M08,M09 | T2,T4 | DUPLICATE_EVIDENCE, motifs, HUMAN_REVIEW si bloquant ; aucun verdict fraude |
| AC-09 | M | FR-14 | M08 | T2,T4 | Disponibilité/incohérence indiquée ; pas de verdict fraude ni date inventée |
| AC-10 | M | FR-03–04,18,25 | M02,M09 | T1,T4 | RECAPTURE avec régions/vues requises ; pas de classification affirmative |
| AC-11 | M | FR-16–18 | M09 | T1 | HUMAN_REVIEW ; scores séparés, provenance |
| AC-12 | M | FR-19,21,26, NFR-03,07 | M10 | T3,T6 | Rapport complet, preuves, limites, versions et motifs ; pas de somme invalide |
| AC-13 | M | FR-20–21, NFR-11,14 | M11 | T3,T6 | Nouvelle version motivée ; original préservé ; tentative interdite |
| AC-14 | M | FR-05, NFR-08 | M02 | T2 | Hash original inchangé ; dérivé avec lien/transformation |
| AC-15 | M | FR-01, NFR-02 | M01,M14 | T2,T3 | Erreur localisée, observations valides conservées ; PARTIAL si nécessaire |
| AC-16 | M | FR-07–08,22 | M04 | T4,T5 | Classe, boîte/masque, pièce, gravité ou UNKNOWN ; métriques §3 |
| AC-17 | M | FR-10–12 | M06,M07 | T1,T4 | Deux états, stabilité/NEW si preuves ; pas d'aggravation artificielle |
| AC-18 | M | FR-10–12 | M06,M07 | T1,T4 | INDETERMINATE si non comparable ; jamais AGGRAVATED sur différence brute |
| AC-19 | M | FR-11–12 | M07 | T1 | INDETERMINATE si intervalle chevauche la frontière ; pas de verdict forcé |
| AC-20 | M | FR-11 | M07 | T1,T4 | IMPROVED_OBSERVED / DISAPPEARANCE_OBSERVED ; réparation non prouvée |
| AC-21 | M | FR-02,10–12 | M06,M07 | T1 | Pas de REPAIRED ni baseline inventée ; INDETERMINATE si nécessaire |
| AC-22 | M | FR-06,12,18 | M03,M09 | T1,T4 | UNKNOWN ; pas de comparaison affirmative ; HUMAN_REVIEW |
| AC-23 | M | FR-10–12 | M06,M07 | T1,T4 | Candidats conservés, INDETERMINATE, revue |
| AC-24 | M | FR-15 | M08 | T1,T4 | INCONSISTENT candidat / UNKNOWN ; pas de causalité ni fraude déduites |
| AC-25 | M | FR-16–18 | M09 | T1,T4 | HUMAN_REVIEW puis PREVALIDATION_ELIGIBLE ; jamais indemnisation |
| AC-26 | M | FR-25, NFR-13 | M01,M14 | T3 | Lot versionné, originaux conservés ; pas de doublon d'état à exécution équivalente |
| AC-27 | M | FR-04,12,22 | M03,M07 | T1,T4 | Non évalué/UNKNOWN ; absence non affirmée |
| AC-28 | C | FR-23 | M15 | T1 | Avis expert, aucun temps ou coût inventé |
| AC-29 | C | FR-24 | M15 | T5 | Suspicion motivée si détecteur validé ; pas de certification/verdict |
| AC-30 | M | NFR-08,09 | M01,M13 | T2 | Hash inchangé, aucune identité réelle ni source non autorisée |
| AC-31 | M | NFR-04 | M13 | T5 | Manifestes et vérité terrain reproductibles ; écarts non déterministes documentés |
| AC-32 | M | NFR-05,06 | M04,M07 | T2 | Règles d'aggravation inchangées ; validation/erreur explicite |
| AC-33 | S | NFR-01 | M14 | T4 | Médiane/P95 mesurés, cible P95 ≤120 s, écarts expliqués |
| AC-34 | M | NFR-10 | M04,M06,M13 | T4,T5 | Résultats par condition et abstention ; limites documentées |
| AC-35 | M | NFR-12 | M07,M09,M14 | T1,T4 | Tous tests critiques passent, rapport automatique |
| AC-36 | M | NFR-11,14, FR-18 | M01,M09 | T6 | Aucune fonctionnalité financière ; accès refusé dans démo |
| AC-37 | M | FR-01,02,10,12 | M06,M07 | T1,T4 | Référence exclue ; INDETERMINATE si aucune autre preuve fiable |
| AC-38 | M | FR-04,07,19,26 | M03,M07,M10 | T1,T4 | NO_VISIBLE_DAMAGE sur première région, non évaluée sur seconde, aucune instance fictive |
| AC-39 | M | FR-13 | M08 | T2,T4 | Alerte candidate inter-événements si seuil franchi ; pas d'accusation ; déduplication intra-lot distincte |
| AC-40 | M | FR-11,22 | M07 | T1,T4 | AGGRAVATED si évolution de nature/gravité établie ; sinon INDETERMINATE |
| AC-41 | M | FR-17–18 | M09 | T1 | HUMAN_REVIEW selon politique MVP ; aggravation distincte du risque |
| AC-42 | M | FR-03,05,25 | M02 | T2,T4 | Dérivé tracé, qualité réévaluée par tâche, zones peu fiables marquées, original conservé ; pas de rejet global si usage valide |
| AC-43 | S | FR-07,08,22, NFR-10 | M04,M13 | T4,T5 | Reporter rappel et faux positifs par classe/taille ; non-support explicite ; tester classe BREAKAGE si entraînée |
| AC-44 | M | FR-22,30 | M04 | T1 | Dimensions distinctes, règles versionnées, UNKNOWN si absent ; aucun verdict de sécurité |
| AC-45 | M | FR-04,10–12 | M06,M07 | T4 | Correspondance, zone commune, erreur/fiabilité enregistrées ; INDETERMINATE si insuffisant ; pas d'aggravation par artefact |
| AC-46 | M | FR-13, NFR-18 | M08 | T2,T6 | Alerte candidate inter-dossiers avec preuve ; aucun accès ni fuite vers dossier interdit |
| AC-47 | M | FR-09,27 | M05,M08 | T1,T4 | Contradiction matérielle signalée ; occultation ≠ contradiction ; pas de fusion forcée |
| AC-48 | M | FR-02,28 | M01,M08 | T2,T4 | Historique distinct, lien candidat/confirmé, aucune réparation inférée du paiement |
| AC-49 | S | FR-29,31 | M12 | T2 | Source/extrait et statut de validation ; invalides isolés ; UNKNOWN ; pas de schéma GAM présumé |
| AC-50 | M | FR-17–18 | M09 | T1 | Contributions et motif explicites ; verrou non compensable ; HUMAN_REVIEW |
| AC-51 | M | FR-09,19,26 | M05,M10 | T4,T6 | Carte par pièce cohérente avec rapport, paires annotées côte à côte, région inconnue visible, JSON exporté |
| AC-52 | S | FR-33 | M10 | T6 | Même version et identifiants que JSON ; pièces jointes annotées lisibles |
| AC-53 | C | FR-23,37 | M12,M15 | T2 | Contrat nullable, provenance et unité ; aucune estimation réelle ni coût inventé |
| AC-54 | M | FR-30, NFR-06 | M14,M07 | T2,T3 | Recalcul versionné sans réentraîner ; configuration invalide refusée |
| AC-55 | M | NFR-09,18 | M01,M10 | T6 | Copies anonymisées, originaux séparés et immuables, accès refusé ; aucun transfert externe |
| AC-56 | M | FR-32, NFR-17 | M01,M10,M11,M14 | T6 | Parcours opérable sans modifier manuellement les résultats ; état d'exécution et erreurs visibles |
| AC-57 | M | FR-07, NFR-10 | M04,M13 | T5 | Choix justifié par rappel prioritaire avec précision/charge de revue publiées ; seuil gelé avant test |
| AC-58 | M | FR-35, NFR-15–16 | M13 | T5 | Artefact candidat, config/seed, version, split indépendant et métriques ; inférence sans labels cachés |
| AC-59 | M | FR-36, NFR-15 | M11,M13 | T3,T5 | Seul label validé admissible ; rejet sans changement actif, approbation explicite et rollback traçables |
| AC-60 | M | FR-16,34 | M06,M07,M09,M10 | T4 | Constats actuels disponibles, temporalité INDETERMINATE, risque UNKNOWN, pas de prévalidation ni décision couverture |
| AC-61 | M | FR-20–21,36 | M11 | T3,T6 | Versions initiale/corrigée, preuves, auteur, motif et candidats d'annotation conservés |
| AC-62 | M | NFR-10 | M13 | T5 | Effectifs, rappel/précision et abstentions par strate ; N/A si support insuffisant, aucune extrapolation au réel |
| AC-63 | S | FR-10, NFR-06 | M06 | T2 | Contrat documenté avec unité/repère/validité ; aucune obligation de reconstruction 3D |
| AC-64 | S | NFR-18, FR-36 | M11,M13 | T6 | Protocole, rôles, échantillonnage, accord requis, feedback audit ; pas d'accès réel sans autorisation |
| AC-65 | M | FR-19,32, NFR-17 | M10,M14 | T4,T6 | État PARTIAL, limites et raisons visibles, résultats non temporels disponibles, réouverture possible |

## 5. Change Requests → décisions de design
| CR | Décision baseline | Modules | AC |
|---|---|---|---|
| CR-01 | MVP | M02 | AC-14, AC-42 |
| CR-02 | MVP | M02 | AC-42 |
| CR-03 | MVP | M02 | AC-42 |
| CR-04 | Taxonomie obligatoire ; entraînement selon support | M04, M13 | AC-43 |
| CR-05 | Tests selon support | M04, M13 | AC-43, AC-57 |
| CR-06 | MVP : indicateur simple ; règles détaillées à valider | M04 | AC-44 |
| CR-07 | MVP | M06, M07 | AC-45 |
| CR-08 | MVP : contrôle, pas invariance garantie | M06, M07 | AC-45 |
| CR-09 | MVP exact ; similarité candidate selon faisabilité | M08 | AC-46 |
| CR-10 | MVP | M05, M08 | AC-47 |
| CR-11 | MVP | M01, M08 | AC-48 |
| CR-12 | Import structuré ; NLP limité | M12 | AC-49 |
| CR-13 | MVP déterministe, sans causalité | M08 | AC-24 |
| CR-14 | MVP | M09 | AC-50 |
| CR-15 | MVP schématique | M05, M10 | AC-51 |
| CR-16 | MVP | M05, M10 | AC-51 |
| CR-17 | JSON/preuves M ; PDF S | M05, M10 | AC-51, AC-52 |
| CR-18 | Contrat nullable ; chiffrage différé | M12, M15 | AC-53 |
| CR-19 | MVP | M07, M14 | AC-54 |
| CR-20 | MVP fictif et séparation copies ; DPO avant réel | M01, M10 | AC-55 |
| CR-21 | Strates synthétiques, limites publiées | M13 | AC-62 |
| CR-22 | Selon support ; N/A explicite | M04, M13 | AC-43, AC-62 |
| CR-23 | MVP | M01, M10, M11, M14 | AC-56 |
| CR-24 | MVP | M04, M13 | AC-57 |
| CR-25 | MVP ; BR-16 | M04, M06, M07, M09, M13 | AC-45, AC-50, AC-57 |
| CR-26 | MVP | M13 | AC-58 |
| CR-27 | Contrats prêts ; accès réel conditionnel | M11, M13 | AC-58, AC-64 |
| CR-28 | CSV candidat simulé | M12 | AC-49 |
| CR-29 | Extension ; pas de coûts fictifs validés | M12, M15 | AC-53 |
| CR-30 | MVP contrôlé | M11, M13 | AC-59 |
| CR-31 | MVP | M11 | AC-61 |
| CR-32 | MVP | M13 | AC-58 |
| CR-33 | MVP ; BR-22 | M01, M06, M07, M09, M10 | AC-36, AC-60 |
| CR-34 | MVP | M06, M07, M09, M10 | AC-60 |
| CR-35 | Simulée/validée ; extraction avancée différée | M12 | AC-49 |
| CR-36 | MVP | M06, M07, M09, M10, M14 | AC-60, AC-65 |
| CR-37 | Contrat repère ; reconstruction différée | M06 | AC-63 |
| CR-38 | Protocole préparé ; pilote conditionnel | M11, M13 | AC-64 |
| CR-39 | Contraintes conception ; déploiement réel différé | M01, M10, M11, M13 | AC-55, AC-64 |
| CR-40 | MVP : approbation/rollback hors ligne | M11, M13 | AC-59 |

## 6. Nouveaux tests de conception (SD, ne remplacent pas AC)
| ID | Cas | Attendu |
|---|---|---|
| SD-01 | crash après blob, avant commit | blob orphelin non visible ; nettoyage contrôlé |
| SD-02 | double soumission même snapshot/config | même run_id |
| SD-03 | lease expirée et ancien worker revient | fencing refuse commit obsolète |
| SD-04 | deux experts corrigent même revision | un commit, autre 409 |
| SD-05 | candidat non approuvé ou checksum invalide | aucune activation |
| SD-06 | modèle actif change pendant run | run conserve pinned digest |
| SD-07 | preuve d’autre dossier non autorisé | aucune fuite, même dans index |
| SD-08 | upload path traversal / bombe image | refus contrôlé |
| SD-09 | stage échoue au milieu | checkpoints valides, PARTIAL ou FAILED ; jamais auto-éligible |
| SD-10 | restauration DB + blobs | integrity + FK + hash scan, rapport réouvert |
| SD-11 | nouveau lot après rapport | nouveau snapshot, ancien immuable |
| SD-12 | score externe hors échelle / périmé | UNKNOWN/INVALID/STALE, revue |
| SD-13 | contradiction identité d’une photo au sein d’un lot | exclure photo ; ne pas donner MATCH par majorité |
| SD-14 | labels ou identifiants GT dans manifest serving | rejet du dataset |
| SD-15 | modèle sans support d’une classe | inconnu explicite, ne pas conclure absence |
| SD-16 | réparation entre référence et sinistre sans état post-réparation fiable | pas de baseline inventée ; indéterminé |
| SD-17 | recapture après accident | ne peut servir de preuve antérieure |
| SD-18 | conflit évolution de nature et étendue | revue ; pas de décision forcée |
