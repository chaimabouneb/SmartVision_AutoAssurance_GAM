# Registre de consolidation des changements — ACI-CR-001

**Version 0.2 | 06/12/2026 | Décisions de conception proposées, validation GAM en attente.**

Ce registre assure la traçabilité des 40 CR identifiées lors de l'analyse des slides et de la transcription partielle du webinaire du 03/12/2026. CR-01–22 : analyse des diapositives (30:55, 36:20–41:45) ; CR-23–40 : discussion orale partielle (~01:06–01:18). Certaines CR sont des recommandations d'ingénierie dérivées des sources, non des demandes textuelles de GAM. Toutes sont consolidées dans la spécification ; cela ne signifie pas que toutes seront implémentées en 63 heures.

MVP = obligatoire dans sa version minimale ; P0/P1/P2 = priorité initiale du registre, distincte de M/S/C dans le SRS. Les adaptations de périmètre sont explicites dans la dernière colonne. AC = scénario prévu, non exécuté.

| CR | Changement | Priorité | Exigences | Cas | Tests | Décision v0.2 |
|---|---|---|---|---|---|---|
| CR-01 | Correction photo non destructive | P0 | FR-05 | UC-03 | AC-14, AC-42 | MVP |
| CR-02 | Exploitation conditionnelle, pas de rejet par défaut | P0 | FR-03, FR-25 | UC-03 | AC-42 | MVP |
| CR-03 | Qualité par tâche et région | P0 | FR-03, FR-04 | UC-03 | AC-42 | MVP |
| CR-04 | Classe BREAKAGE | P1 | FR-07, FR-30 | UC-05 | AC-43 | Taxonomie obligatoire ; entraînement selon support |
| CR-05 | Dommages fins | P1 | FR-07, NFR-10 | UC-05 | AC-43, AC-57 | Tests selon support |
| CR-06 | Criticité de zone | P1 | FR-22, FR-30 | UC-05 | AC-44 | MVP : indicateur simple ; règles détaillées à valider |
| CR-07 | Fiabilité de l’alignement | P0 | FR-10 | UC-07 | AC-45 | MVP |
| CR-08 | Comparabilité photométrique | P0 | FR-03, FR-10 | UC-03, UC-07 | AC-45 | MVP : contrôle, pas invariance garantie |
| CR-09 | Doublons inter-dossiers autorisés | P1 | FR-13, NFR-18 | UC-09 | AC-46 | MVP exact ; similarité candidate selon faisabilité |
| CR-10 | Contradictions inter-vues | P0 | FR-27 | UC-06, UC-09 | AC-47 | MVP |
| CR-11 | Événements d’indemnisation | P0 | FR-28 | UC-02, UC-09 | AC-48 | MVP |
| CR-12 | PV d’expertise historiques | P1 | FR-29 | UC-15 | AC-49 | Import structuré ; NLP limité |
| CR-13 | Règles simples scénario | P1 | FR-15 | UC-09 | AC-24 | MVP déterministe, sans causalité |
| CR-14 | Indice global explicable | P0 | FR-17, FR-18 | UC-10 | AC-50 | MVP |
| CR-15 | Carte canonique par pièce | P1 | FR-09 | UC-06 | AC-51 | MVP schématique |
| CR-16 | Avant/après côte à côte | P0 | FR-19 | UC-11 | AC-51 | MVP |
| CR-17 | Exports PDF, JSON, preuves | P1 | FR-19, FR-33 | UC-11 | AC-51, AC-52 | JSON/preuves M ; PDF S |
| CR-18 | Opérations et main-d’œuvre | P2 | FR-23, FR-37 | UC-13, UC-15 | AC-53 | Contrat nullable ; chiffrage différé |
| CR-19 | Référentiels configurables | P0 | FR-30 | UC-05, UC-08, UC-10 | AC-54 | MVP |
| CR-20 | Anonymisation | P1 | NFR-09, NFR-18 | UC-01, UC-11 | AC-55 | MVP fictif et séparation copies ; DPO avant réel |
| CR-21 | Robustesse marque/couleur/météo/appareil | P1 | NFR-10 | UC-03, UC-05 | AC-62 | Strates synthétiques, limites publiées |
| CR-22 | Dommages rares | P1 | FR-07, NFR-10 | UC-05 | AC-43, AC-62 | Selon support ; N/A explicite |
| CR-23 | MVP opérationnel | P0 | FR-32, NFR-17 | UC-01, UC-11, UC-12 | AC-56 | MVP |
| CR-24 | Rappel prioritaire détection | P0 | FR-07 | UC-05 | AC-57 | MVP |
| CR-25 | Politique d’erreur par module | P0 | FR-07, FR-10, FR-17, FR-18 | UC-05, UC-07, UC-10 | AC-45, AC-50, AC-57 | MVP ; BR-16 |
| CR-26 | Pipeline entraînement reproductible | P0 | FR-35, NFR-16 | UC-16 | AC-58 | MVP |
| CR-27 | Futures données réelles | P0 | FR-35, NFR-18 | UC-16 | AC-58, AC-64 | Contrats prêts ; accès réel conditionnel |
| CR-28 | Adaptateur CSV expertise | P1 | FR-31 | UC-15 | AC-49 | CSV candidat simulé |
| CR-29 | Estimation tabulaire | P2 | FR-37 | UC-13, UC-15 | AC-53 | Extension ; pas de coûts fictifs validés |
| CR-30 | Human-in-the-loop learning | P0 | FR-36 | UC-12, UC-16 | AC-59 | MVP contrôlé |
| CR-31 | Corrections versionnées | P0 | FR-20, FR-21, FR-36 | UC-12 | AC-61 | MVP |
| CR-32 | Séparation entraînement/inférence | P0 | FR-35, NFR-15 | UC-16 | AC-58 | MVP |
| CR-33 | Frontière expertise / instruction | P0 | FR-18, NFR-11 | UC-10 | AC-36, AC-60 | MVP ; BR-22 |
| CR-34 | Contrat assurance facultatif | P1 | FR-01, FR-34 | UC-01, UC-07 | AC-60 | MVP |
| CR-35 | Extraction PV structurée | P1 | FR-29 | UC-15 | AC-49 | Simulée/validée ; extraction avancée différée |
| CR-36 | Analyse sans historique | P0 | FR-12, FR-34 | UC-07, UC-08, UC-11 | AC-60, AC-65 | MVP |
| CR-37 | Extension 3D | P2 | FR-10, NFR-06 | UC-07 | AC-63 | Contrat repère ; reconstruction différée |
| CR-38 | Évaluation experts | P1 | FR-20, FR-36 | UC-12, UC-16 | AC-64 | Protocole préparé ; pilote conditionnel |
| CR-39 | Environnement interne restreint | P1 | NFR-18 | UC-16 | AC-55, AC-64 | Contraintes conception ; déploiement réel différé |
| CR-40 | Gate de redéploiement | P1 | FR-36, NFR-15 | UC-16 | AC-59 | MVP : approbation/rollback hors ligne |

## Décisions d'arbitrage

- Le MVP est un logiciel utilisable sur données synthétiques, non une présentation ni une homologation industrielle. Les seuils et la capacité de revue sont à valider.
- La préférence GAM pour les faux positifs concerne la détection de dommages : elle n'autorise pas un appariement hasardeux, des accusations de fraude ou une indemnisation automatique.
- Correction photo, rapport courant partiel, règles simples, contrôles et entraînement reproductible : versions minimales obligatoires. PDF, NLP avancé, estimation tabulaire, 3D et entraînement réel ne doivent pas retarder le cœur d'aggravation.
- Les sources ne confirment pas le schéma CSV, les interfaces internes, la nomenclature, les seuils, l'accès aux données, le calendrier officiel ou le déploiement. Les questions Q01–Q15 restent ouvertes. Ne pas transformer une intention de collaboration en engagement de GAM.

## Repriorisation indicative des 63 h (sans modifier le classeur historique)

| Bloc | Budget | Résultat |
|---|---:|---|
| Analyse et conception | 6 h | Baseline, contrats, ADR et modèle métier |
| Données et entraînement | 12 h | Générateur, split, entraînement léger et versionnement |
| Qualité, identité et perception | 12 h | Analyse par tâche, classes supportées, observations |
| Fusion, comparaison et aggravation | 15 h | Carte, appariement, incertitude et tests critiques |
| Historique, confiance, interface et feedback | 12 h | Rapport, triage, revue et export JSON |
| Tests end-to-end, documentation et livraison | 6 h | Installation propre, métriques, rapport d'écarts |
| Total | 63 h | MVP cible ; les écarts éventuels sont déclarés |

Budget indicatif incluant formation et validation dans chaque bloc ; ne garantit pas la performance d'un détecteur sur le réel. La phase 2 détaillera les lots et les contrats ; l'ancien classeur v0.1 n'est pas modifié dans cette livraison.
