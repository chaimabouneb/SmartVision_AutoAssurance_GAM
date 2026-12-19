# Spécification des exigences — AutoClaim AI

**Référence :** ACI-SRS-001 | **Version :** 0.2 | **Date :** 06/12/2026 | **Statut :** baseline de conception MVP, non approuvée par GAM. MVP fonctionnel sur données synthétiques, non homologué pour la production.

## 1. Contexte, preuves et limites

**Problème :** distinguer, pour un même véhicule, les dommages nouveaux, stables, aggravés ou non déterminables à partir de lots photographiques historiques et actuels. Restituer les preuves et les incertitudes au gestionnaire, sans confondre évolution physique, imputabilité au sinistre, fraude et indemnisation.

| Origine | Constat | Conséquence |
|---|---|---|
| PV [S0] | Analyse métier/fraude déjà en place ; composante CV à internaliser ; comparaison de lots souscription/sinistre/historique, chocs et intérieur ; qualité, pièces, gravité, scénario, confiance. | Complément visuel spécialisé ; confirmer les frontières. |
| GAM [S1–S3] | GAMIA est présenté comme intégré au SI, analysant photos et rapports, dommages, coûts et incohérences ; traitement des dossiers simples annoncé. Expertise à distance et gestion centralisée annoncées. | Ne pas reconstruire le SI ni affirmer l'absence de CV. |
| GAM [S2] | Souscription : carte grise, permis, contrôle technique, caractéristiques et valeur ; déclaration : constat et pièces du tiers selon le cas. | Réutiliser les données structurées disponibles ; ces pièces ne prouvent pas la disponibilité des photos historiques. |
| Webinaire SmartClaim Vision [S21] | Slides : qualité adaptative, localisation/gravité, alignement mesuré, historique, confiance et rapport ; extraits oraux : application exécutable, rappel prioritaire en détection, CSV d’expertise et apprentissage ultérieur. | Agent d’expertise distinct du traitement de dossiers ; intégration simulée et préparation des données réelles. |
| Écart PV / public | Sous-traitance CV, architecture, interfaces, précision, méthode de comparaison et périmètre opérationnel non établis publiquement. | Hypothèse de travail : service longitudinal complémentaire, intégration simulée ; validation IT indispensable. |
| Qapter [S4–S6] | Inspections à la souscription, contours des dommages, capture guidée, VIN, triage, estimation ; revendique comparaison avant/après. | Référence fonctionnelle, pas preuve d'une méthode d'aggravation ni d'une performance transposable. |
| Inspektlabs [S7] | Inspection avant/après, historique, anomalies d'images et API ; intérieur si pertinent. | Comparaison historique, couverture, contrôle d'identité ; allégations commerciales non validées indépendamment. |
| Progressive / Covéa-Tractable [S8–S10] | Capture guidée, examen des preuves, coopération IA-assureur. Progressive rappelle que le paiement n'implique pas toujours réparation. | Réparer et indemniser sont des événements distincts ; ne pas importer les règles étrangères. |
| GAA / I-CAR [S11–S13] | Expertise, matériau, contraintes constructeur, accessibilité et dégâts cachés déterminent réparabilité. | Gravité visuelle ≠ décision de réparation ni coût fiable. |
| Recherche [S14–S15] | CarDD : dommages annotés ; CDDM : fusion de vues proches/lointaines. | Ressources de perception ; ne fournissent pas à elles seules une vérité longitudinale d'aggravation. |
| CNA / NIST / NASA [S16–S19] | Rôle de l'expert agréé, protection des données, gouvernance IA et exigences vérifiables. | Contrôle humain, preuve, tests et séparation des responsabilités. |

Les pourcentages commerciaux (coûts, précision, automatisation) du corpus ne sont ni des mesures GAM ni des cibles garanties. Certaines pages GAM sont protégées par vérification anti-bot lors de l'ouverture directe ; recoupement via extraits indexés et corpus fourni. Aucun accès au SI, aux contrats, aux jeux de données ni aux procédures internes.

## 2. Objectifs, parties prenantes et périmètre

| ID | Objectif métier | Indicateur à mesurer (baseline GAM inconnue) |
|---|---|---|
| BO-01 | Réduire le temps de traitement visuel | Temps médian et P95 d'analyse ; temps expert par dossier |
| BO-02 | Réduire les erreurs d'attribution des dommages | Taux d'attributions temporelles erronées |
| BO-03 | Identifier l'aggravation de manière fiable | Précision/rappel AGGRAVATED, taux d'abstention |
| BO-04 | Prioriser les anomalies pertinentes | Précision/rappel des alertes confirmées, charge de revue |
| BO-05 | Standardiser et expliquer l'expertise visuelle | Complétude des rapports, accord expert |
| BO-06 | Préserver la maîtrise des décisions et des données | Traçabilité, corrections, incidents, décisions non autorisées |
| BO-07 | Internaliser une capacité CV maintenable | Fonctionnalités remplaçables, reproductibilité, dépendances maîtrisées |

**Acteurs :** assuré (preuves), souscription (état initial), gestionnaire (dossier), expert automobile (validation technique), analyste fraude (investigation), SI/GAMIA (données métier, score existant, décision autorisée), IT/DPO/conformité (accès, intégration, gouvernance). L'assuré ne reçoit pas de décision du MVP.

**Must — MVP 63 h :** application exécutable (interface minimale, lancement documenté, import d'un dossier et de plusieurs lots, analyse, rapport et revue), données synthétiques longitudinales, dommages extérieurs visibles (rayure, enfoncement, fissure), correction photo non destructive, contrôle qualité/identité/intégrité par tâche, fusion et comparaison temporelle, confiance explicable, carte par pièce minimale, alertes, export JSON et preuves côte à côte, corrections expertes versionnées et pipeline d'entraînement reproductible hors inférence. Baseline déterministe puis perception entraînée légère ; toute limite ou simulation identifiée dans l'interface. Aucune vérité terrain cachée en entrée d'inférence. Les règles simples de scénario et contrôles de chronologie font partie du MVP ; prévoir une classe BREAKAGE dans la taxonomie, tester si le jeu d'apprentissage le permet.

**Limite de capacité :** P0 = requis dans le MVP ; P1 = incrément prioritaire (ou contrat minimal obligatoire lorsqu'indiqué) ; P2 = extension. Prioriser la tranche verticale et les tests bloquants ; réduire la sophistication, pas les protections métier. Le budget personnel reste 63 h ; le webinaire ne fixe pas une date officielle fiable.

**Should :** OCR VIN/plaque si disponible, capture guidée avancée, classe BREAKAGE entraînée si données suffisantes, criticité détaillée, import CSV d’expertise simulé, extraction textuelle limitée des PV, export PDF, tests de dommages fins/rares et diversité avancée. La représentation par pièce, le contrôle inter-dossiers exact, la cohérence inter-vues et l’historique d’indemnisation ont une version minimale obligatoire.

**Could / extension :** estimation tabulaire sur CSV réels, géométrie 2.5D/3D (contrat de repère extensible), dommages visibles intérieurs (si photos comparables), vitrage/roues/optique, réparation/remplacement/rénovation, estimation de main-d'œuvre et coût via référentiel agréé, détection spécialisée de manipulation/IA, données réelles. Le MVP signale les régions intérieures hors périmètre ; pas d'inférence d'absence.

**Won't :** décision financière, responsabilité, couverture, refus/accusation de fraude, sécurité de circulation, dommage mécanique/structurel caché, chiffrage certifié, reconstruction 3D complète, réécriture de GAMIA, connexion réelle sans accord, apprentissage automatique non contrôlé en production. Aucun déploiement de modèle sans validation explicite. Pas de données réelles personnelles dans le MVP.

## 3. Vocabulaire, modèle métier et règles de référence

- **Inspection** : état observé à une date ou intervalle ; souscription/renouvellement, sinistre antérieur, post-réparation, sinistre actuel. Une photo ≠ une inspection.
- **Observation** : dommage détecté sur une image ; **dommage physique** : entité regroupant des observations d'une inspection ; **évolution** : lien temporel entre états de dommages. Une pièce peut porter plusieurs dommages distincts.
- **Aggravation (définition proposée)** : évolution défavorable significative d'un dommage préexistant apparié sur le même véhicule, sur une zone comparable, avec ordre temporel fiable ; mesure d'étendue et/ou gravité/nature avec incertitude. Ce n'est ni l'aggravation du risque contractuel ni une preuve de fraude ou de causalité.
- **Référence** : dernière observation antérieure fiable de la région avant l'événement déclaré, en tenant compte de réparations/remplacements documentés ; conserver toutes les observations historiques, y compris T0. Une photo prise après l'événement ne peut pas établir l'état antérieur. Si l'intervalle entre référence et événement laisse place à d'autres causes, signaler que l'imputabilité reste inconnue.
- **Qualité** : utilisabilité par image, tâche et région (flou, exposition, bruit, reflet, pluie, occlusion, résolution, angle) ; **couverture** : zone observée / partielle / non observée ; **comparabilité** : correspondance spatiale, visibilité, échelle et conditions suffisantes pour la mesure. Absence de détection ≠ absence de dommage.
- **Gravité visuelle** : S1 superficiel, S2 localisé significatif, S3 déformation/rupture importante, UNKNOWN si insuffisant ; S0 = région inspectée sans dommage visible, pas un dommage. Échelle ordinale provisoire à valider avec expert ; étendue, nature et criticité de zone distinctes (criticité UNKNOWN sans référentiel), jamais certification de sécurité ; pas de correspondance automatique avec opération ou coût. Taxonomie initiale SCRATCH, DENT, CRACK, BREAKAGE, OTHER, UNKNOWN ; classes effectivement supportées déclarées dans le modèle.
- **Pièces** : avant/arrière, capot, coffre/hayon, toit, pare-chocs, ailes, portes avant/arrière G/D, panneaux arrière G/D, vitrage, optiques, roues ; MVP peut couvrir un sous-ensemble explicitement déclaré. Orientation G/D selon véhicule. Type extensible OTHER/UNKNOWN.

| Statut temporel | Condition minimale |
|---|---|
| NEW | Dommage actuel absent de manière suffisamment établie sur une région antérieure observable ; nouveau depuis la référence, non nécessairement causé par le sinistre. |
| PREEXISTING_STABLE | Appariement fiable ; variation dans la tolérance et aucun changement défavorable significatif de gravité. |
| AGGRAVATED | Appariement fiable ; évolution défavorable au-delà de l'incertitude/tolérance ou changement de gravité validable. |
| IMPROVED_OBSERVED | Diminution observable significative ; cause non établie. |
| DISAPPEARANCE_OBSERVED | Dommage ancien non retrouvé sur une zone suffisamment observable avec capacité de détection adéquate ; réparation non prouvée. |
| REPAIRED | Réparation/remplacement documenté et état cohérent ; référence réinitialisée pour la pièce concernée. |
| INDETERMINATE | Identité, chronologie, appariement, qualité, couverture ou mesure insuffisants/contradictoires. |

Le statut GAM « non comparable » correspond à INDETERMINATE avec code motif ; « préexistant » se restitue avec précision sur la stabilité ou l’évolution. Aucun dommage physique ne reçoit un statut « fraude ». Cas sans dommage visible : résultat de région, pas une instance NEW. Fusion/scission ou impacts superposés ambigus : relation multiple candidate, revue humaine, ne pas forcer l'appariement 1:1. Une aggravation peut coexister avec des dommages nouveaux et stables dans un dossier. Le résultat est par dommage, puis résumé par dossier.

## 4. Exigences fonctionnelles

M = Must ; S = Should ; C = Could. Les exigences ci-dessous sont des propositions de conception issues du PV et des références, non des exigences signées. UC et AC : voir les deux autres documents.

| ID | Le système doit… | P | Objectif | UC |
|---|---|:--:|---|---|
| FR-01 | Recevoir un dossier identifié, événement, véhicule et lots d'images ; valider format, liens et dates disponibles. | M | BO-01 | UC-01 |
| FR-02 | Récupérer les inspections antérieures et preuves de réparation disponibles ; distinguer indisponible/inconnu. | M | BO-02 | UC-02 |
| FR-03 | Mesurer qualité et régions peu fiables par tâche (flou, exposition, bruit, pluie/reflets/saleté, occultation) ; conserver et exploiter les usages valides, tenter une correction si utile, marquer les observations inutilisables sans rejet global par défaut. | M | BO-01 | UC-03 |
| FR-04 | Établir la couverture des pièces/régions par inspection et la comparabilité des régions temporelles. | M | BO-03 | UC-03, UC-07 |
| FR-05 | Produire si utile un dérivé non destructif (luminosité, bruit/netteté), conserver transformation, original immuable et réévaluer la qualité ; ne pas inventer de détails. | M | BO-06 | UC-03 |
| FR-06 | Évaluer la cohérence d'identité sur chaque lot : identifiants disponibles, caractéristiques et contradictions ; retourner MATCH/MISMATCH/UNKNOWN. | M | BO-02 | UC-04 |
| FR-07 | Détecter et classifier les dommages visibles supportés avec rappel prioritaire ; fournir localisation, masque ou boîte, confiance et candidats à revue. Déclarer classes non supportées. | M | BO-05 | UC-05 |
| FR-08 | Associer les dommages à la pièce et région véhicule ; signaler pièce inconnue/ambiguë. | M | BO-05 | UC-05 |
| FR-09 | Consolider les observations multi-vues en dommages physiques distincts sans double comptage ; restituer carte canonique 2D par pièce et conflits non résolus. | M | BO-02 | UC-06 |
| FR-10 | Sélectionner une référence par région, associer les vues compatibles, aligner localement si nécessaire, mesurer fiabilité géométrique et comparabilité photométrique ; apparier dommages avec justification, surface commune et ambiguïté. | M | BO-03 | UC-07 |
| FR-11 | Classifier l'évolution par dommage en utilisant les statuts §3 ; enregistrer mesures comparables, tolérance et motifs. | M | BO-03 | UC-08 |
| FR-12 | S'abstenir de classification temporelle affirmative quand les préconditions ne sont pas réunies ; préciser la preuve manquante. | M | BO-06 | UC-08 |
| FR-13 | Détecter doublons exacts et rechercher ressemblances candidates intra-véhicule et inter-dossiers dans le corpus autorisé ; distinguer recapture légitime et réutilisation suspecte. | M | BO-04 | UC-09 |
| FR-14 | Extraire les métadonnées disponibles, distinguer date déclarée/capture/réception, signaler contradictions et données absentes. | M | BO-04 | UC-09 |
| FR-15 | Vérifier des règles explicites de cohérence scénario/zone/type ; retourner COMPATIBLE, INCONSISTENT ou UNKNOWN sans conclure à la causalité. | M | BO-04 | UC-09 |
| FR-16 | Recevoir un score/indicateurs métier externes avec provenance, date, version, échelle et disponibilité ; simuler ce contrat dans le MVP ; risque externe facultatif pour l’expertise, son absence peut bloquer la prévalidation. | M | BO-04 | UC-10 |
| FR-17 | Exposer séparément qualité/couverture, confiance d'identité, perception, appariement, évolution et risque ; ajouter un indice global de fiabilité explicable avec contributions, données manquantes et verrous non compensables ; signaler score non calibré. | M | BO-06 | UC-10 |
| FR-18 | Recommander PREVALIDATION_ELIGIBLE, HUMAN_REVIEW ou RECAPTURE selon règles et verrous de UC-10 ; ne jamais décider d'un paiement/refus. | M | BO-01, BO-06 | UC-10 |
| FR-19 | Générer un rapport structuré par dossier, inspection, pièce et dommage, avec preuves, historique, changements et limites ; JSON exportable, images annotées et paires avant/après côte à côte quand comparables ; absence de paire explicitée. | M | BO-05 | UC-11 |
| FR-20 | Permettre au réviseur autorisé de ajouter, supprimer, corriger/valider les constats (masque/région, classe, gravité, appariement, statut, orientation) et justifier ses corrections sans écraser le résultat initial. | M | BO-06 | UC-12 |
| FR-21 | Journaliser provenance, versions, seuils, exécution, erreurs, résultats et corrections. | M | BO-06 | UC-11, UC-12 |
| FR-22 | Estimer la gravité visuelle selon l'échelle §3 ou UNKNOWN, avec étendue, nature et criticité de zone distinctes, sans inférer une opération certaine. | M | BO-05 | UC-05 |
| FR-23 | Proposer des opérations non contraignantes uniquement avec référentiel constructeur et données suffisantes ; sinon avis expert. | C | BO-05 | UC-13 |
| FR-24 | Signaler une manipulation potentielle à partir d'indices et d'un détecteur validé ; ne pas certifier l'authenticité. | C | BO-04 | UC-14 |
| FR-25 | Indiquer les vues/régions à reprendre et autoriser un nouveau lot rattaché au même dossier sans effacer les précédents. | M | BO-01 | UC-03, UC-10 |
| FR-26 | Produire un bilan par dossier conservant tous les statuts et régions non évaluables ; ne pas sommer des surfaces non comparables. | M | BO-03 | UC-11 |

| FR-27 | Recouper les vues d'une inspection ; distinguer non-visibilité, erreur de perception et contradiction matérielle ; signaler les conflits non résolus. | M | BO-04 | UC-06, UC-09 |
| FR-28 | Importer les événements d'indemnisation et leurs liens documentés au dommage/pièce ; signaler une correspondance historique candidate, sans présumer réparation ou fraude. | M | BO-02, BO-04 | UC-02, UC-09 |
| FR-29 | Accepter des PV historiques structurés ou un texte source ; extraire au minimum des observations simulées/validées avec provenance, distinguer opération préconisée et réalisée ; signaler champs inconnus. | S | BO-02, BO-05 | UC-02, UC-15 |
| FR-30 | Utiliser des référentiels versionnés (pièces, types, gravité, criticité, qualité, scénario, alertes, décision) modifiables sans réentraînement des règles métier ; valider leur schéma et version. | M | BO-05, BO-07 | UC-05, UC-08, UC-10 |
| FR-31 | Importer un CSV d'expertise selon un contrat candidat, valider colonnes/types/unités, mettre en quarantaine les lignes invalides et préserver provenance ; ne pas supposer le schéma GAM. | S | BO-07 | UC-15 |
| FR-32 | Exécuter le workflow complet dans une application minimale utilisable : import, lancement, progression/erreurs, consultation de résultats et revue, export et réouverture d'un dossier. | M | BO-01, BO-05 | UC-01, UC-11, UC-12 |
| FR-33 | Exporter un PDF lisible et les preuves annotées associées au rapport JSON ; maintenir les mêmes versions/identifiants. | S | BO-05 | UC-11 |
| FR-34 | Produire un rapport courant même si le lot historique est absent ; conserver les constats actuels valides, statuts temporels inconnus et indication du besoin de preuve. | M | BO-05 | UC-07, UC-08, UC-11 |
| FR-35 | Exécuter hors inférence un pipeline d'entraînement/validation reproductible sur données synthétiques ou futures données autorisées ; produire artefact, manifeste, métriques et version. | M | BO-07 | UC-16 |
| FR-36 | Stocker les corrections comme candidats d'annotation ; valider et versionner les labels, entraîner hors ligne, comparer au modèle approuvé, autoriser explicitement la promotion et permettre le retour à la version précédente. | M | BO-06, BO-07 | UC-12, UC-16 |
| FR-37 | Exposer un contrat optionnel RepairRecommendation (pièce, dommage, opération, heures, unité, source, confiance et validation), valeurs UNKNOWN si non étayées ; estimer par modèle tabulaire uniquement sur données qualifiées. | C | BO-05 | UC-13, UC-15 |

## 5. Données et contrat logique d'intégration

| Entité | Minimum / contraintes |
|---|---|
| Vehicle | vehicle_id opaque ; VIN/plaque, marque, modèle, couleur facultatifs ; identifiants datés ; jamais identité confirmée par couleur seule. |
| Policy / Claim | policy_id, claim_id, vehicle_id, date/intervalle événement, date déclaration, scénario brut et champs structurés (direction impact, zone, type si disponibles) ; statut et garanties fournis par SI, non décidés ici. |
| Inspection | inspection_id, vehicle_id, event_type, event_id, intervalle capture, source, statut ; aucun nombre de photos fixe exigé si couverture suffisante. |
| Photograph | image_id, inspection_id, référence originale, hash, format, dimensions, horodatages distincts, provenance, vue, qualité, régions observées ; métadonnées facultatives. |
| Observation | observation_id, image_id, type, part_id, boîte/masque, repère, score et version ; états inconnus explicites. |
| Damage state | damage_state_id, inspection_id, part_id, observation_ids, étendue avec unité/repère, gravité, incertitude ; identifiant de piste estimé. |
| Evolution | evolution_id, référence(s), état(s) actuel(s), appariement, variation, statut, motifs, preuves et incertitude. |
| Repair event | repair_id, date/intervalle, pièce, nature réparation/remplacement, justificatif, statut de vérification ; indemnisation seule ≠ réparation. |
| External risk | source, claim_id, indicateurs, score, échelle, version, date, disponibilité ; pas de valeur par défaut « risque faible ». |
| Assessment / Review | assessment_id, claim_id, version, evidence_ids, résultats, règles/versions, recommandation, motifs, revue et historique des corrections. |

| Compensation event | compensation_id, claim_id, date, état, part/damage_ref si connu, montant facultatif, source et lien vérifié/candidat ; distinct du paiement global et de Repair event. |
| Historical report | report_id, inspection/claim_id, date, texte/référence originale, observations extraites, champ source, validation ; opération recommandée ≠ réalisée. |
| View comparison | inspection_ids, image_ids, part_id, repère et zone commune, métrique d'alignement, erreur, fiabilité photométrique, motif de non-comparabilité. |
| Reference catalogue | version, classes supportées, critères/seuils et origine ; change control. |
| Feedback / annotation | review_id, original_prediction_id, correction, auteur, date, motif, preuves, label_status (CANDIDATE/VALIDATED/REJECTED), version ; aucune promotion automatique. |
| Training run / model release | dataset_manifest, split, code/config/seed, métriques et limites, modèle/artefact, état CANDIDATE/APPROVED/REJECTED/RETIRED, approbateur, version précédente. |
| Expertise CSV / RepairRecommendation | schéma candidat : vehicle_make/model/year, part_code, damage_type, severity, extent/unité, repair_operation, labor_hours, labor_rate, part_cost, devise, expert_validated, provenance ; champs facultatifs, validation obligatoire avant usage. |

**Entrée logique :** identifiants + données du dossier + références d'inspections/photos + historique réparation/indemnisation + rapports/CSV disponibles + scénario + risque externe (si disponible). Informations contractuelles facultatives pour analyse physique ; pas de moteur de couverture. **Sortie :** observations par image, états consolidés, évolutions, couverture, alertes, scores séparés et indice global explicable, recommandation, motifs, versions et identifiants de preuves. Une indisponibilité du SI doit être explicite ; aucun accès réel présumé. API, stockage et schémas physiques à définir en phase 2.

**Données synthétiques :** générer états persistants T0/T1/T2 et réparations optionnelles, vues rapprochées/éloignées et défauts contrôlés ; vérité terrain séparée des entrées (identifiants physiques, correspondances, masques, états, couverture, anomalies). Split par véhicule et variantes de template/source ; aucun véhicule ou dérivé proche à cheval entre partitions. Les identifiants de vérité terrain ne doivent jamais servir au matching en exécution. Tester sur observations prédites, pas uniquement sur masques parfaits. Documenter licences et écart synthétique/réel.

**Contrats et confidentialité :** séparer les images originales accessibles aux rôles autorisés, les dérivés d'analyse et les copies anonymisées pour entraînement/export ; plaques et visages masqués sur copies non nécessaires à l'identité, sans détruire l'original. MVP exclusivement fictif. Prévoir adaptateurs pour JSON/CSV, stockage et référentiel de pièces extensible à un repère 3D ; pas de reconstruction 3D requise. Les annotations validées ne rejoignent pas automatiquement le test gelé. Les données futures GAM restent conditionnées à autorisation et contrôle qualité des labels/liens.

## 6. Exigences non fonctionnelles

| ID | Exigence / critère vérifiable | P |
|---|---|:--:|
| NFR-01 | Mesurer latence médiane/P95 sur matériel documenté, cible expérimentale P95 ≤ 120 s pour 18 images de référence. | S |
| NFR-02 | Erreurs de décodage, lots partiels et données manquantes donnent un état contrôlé ; les résultats valides restent disponibles. | M |
| NFR-03 | Chaque constat temporel et recommandation référence preuves, motifs et version. | M |
| NFR-04 | Reproduire génération et évaluation avec seed, configuration, versions et manifestes. | M |
| NFR-05 | Remplacer le détecteur par un autre adaptateur sans modifier les règles métier d'aggravation. | M |
| NFR-06 | Documenter les contrats et états d'erreur des modules ; valider les entrées/sorties. | M |
| NFR-07 | Rendre les motifs lisibles à un gestionnaire ; aucune décision opaque par score unique. | M |
| NFR-08 | Préserver les originaux et vérifier leurs empreintes avant/après traitement. | M |
| NFR-09 | Utiliser uniquement des identités fictives et données autorisées dans le MVP ; minimisation des champs. | M |
| NFR-10 | Mesurer la robustesse par condition (angle, lumière, flou, occultation, pluie/reflets, marque/modèle, couleur, simulation d’appareil, véhicule/template non vu, classes fines/rares si représentées). | M |
| NFR-11 | Interdire toute décision financière dans le MVP ; enregistrer les validations/corrections. | M |
| NFR-12 | Tester automatiquement chaque règle critique et les parcours principaux. | M |
| NFR-13 | Rejouer une même exécution sans doublonner les résultats métier ; nouvelles versions distinguées. | M |
| NFR-14 | Contrôler l'accès aux données et aux modifications dans la démo (rôles simulés si nécessaire) ; définir authentification réelle en phase 2/production. | M |

| NFR-15 | Séparer entraînement, validation, test et inférence ; refuser toute promotion sans évaluation sur test de régression indépendant, approbation et rollback documenté. | M |
| NFR-16 | Versionner données, modèles et référentiels ; exécuter un entraînement reproductible sur matériel documenté, ne pas exiger déterminisme bit à bit. | M |
| NFR-17 | Documenter démarrage local, dépendances verrouillées, mode de démonstration, jeux d'exemple et procédure de reprise ; aucune intervention manuelle sur les sorties pour réussir la démo. | M |
| NFR-18 | Prévoir exécution interne restreinte sans transfert externe non autorisé, anonymisation des exports/datasets, accès minimal et journalisation ; validation DPO avant données réelles. | M |

## 7. Questions ouvertes et décisions de conception

| ID | Question / validation requise | Responsable | Impact / décision MVP |
|---|---|---|---|
| Q01 | Définition d'aggravation, seuils, nature, fusion d'impacts ? | Expert | Critique : règles paramétrables, seuils expérimentaux. |
| Q02 | GAMIA reçoit-il les images brutes, des résultats CV externes ou les deux ? Existe-t-il déjà un comparateur longitudinal ? | IT/AI | Critique : ne pas dupliquer ; adaptateur simulé. |
| Q03 | Photos systématiques à souscription/renouvellement ? Historique inter-contrats ? Dates fiables ? | Souscription/IT | Critique : historique facultatif, abstention. |
| Q04 | Identifiant véhicule stable, accès VIN/plaque, changements de plaque, données de réparation ? | IT/Expert | Critique : identité et référence inconnues si non prouvées. |
| Q05 | Vues obligatoires, classes de dommages/pièces, intérieur, seuils qualité ? | Expert | Taxonomie MVP provisoire. |
| Q06 | Signification/échelle du score fraude, règles de routage, responsable de l'autorisation ? | Fraude/Claims | Critique : score externe simulé, aucune décision financière. |
| Q07 | Quel volume, matériel, SLA, baseline temps/erreurs, tolérance aux faux positifs ? | Operations/IT | Cibles MVP non contractuelles. |
| Q08 | Référentiels OEM, pièces, temps barémés et tarifs main-d'œuvre ? | Expert | Chiffrage différé. |
| Q09 | Données réelles annotées, historique de corrections, accès, conservation, hébergement et conformité ? | DPO/IT | Données synthétiques uniquement ; déploiement réel bloqué. |
| Q10 | Quelle preuve d'acceptation et procédure de recours/correction ? | Claims/Conformité | Revue humaine auditée ; validation métier future. |

| Q11 | Quel schéma CSV, clés de rapprochement photo/dommage, labels et unités ; quelles données réellement accessibles ? | Expert/IT | Contrat candidat, aucune valeur GAM inventée. |
| Q12 | Quel rappel minimal et taux de faux positifs acceptable par classe/zone et capacité de revue ? | Expert/Claims | Priorité rappel en perception uniquement, seuil validation. |
| Q13 | Qui approuve les annotations, versions, régression et promotion ? Quel cadre interne d'accès ? | IT/Expert/DPO | Entraînement hors ligne, approbation simulée. |
| Q14 | Quels champs, formats et modalités d'évaluation du rapport et quels experts pilotes ? | Expert/Claims | JSON obligatoire, PDF souhaité ; protocole pilote. |
| Q15 | Date officielle de livraison et critères du Buildathon ? | Organisation | Transcription ambiguë, maintenir 63 h personnelles. |

**Décision de travail :** monolithe modulaire, séparation domaine/application/adaptateurs et pipeline orchestré ; choix provisoire pour 63 h, architecture détaillée en phase 2. L'extraction de services indépendants sera justifiée par la charge et les contraintes opérationnelles, non par le nombre d'algorithmes.

## 8. Références et qualité des sources

Corpus fourni : `Pasted text(7).txt` (1 847 lignes dans l'index), extraits GAM, Progressive, GAA, I-CAR, Solera/Qapter, Inspektlabs et Tractable ; les blocs Qapter répétés ne sont pas des preuves indépendantes. Sources consultées/recoupées le 06/12/2026. [S0] PV fourni dans la conversation (notes de réunion, pas document contractuel).

| ID | Référence | Nature |
|---|---|---|
| S1 | [GAMIA — expert virtuel](https://gam.dz/gamia-un-expert-virtuel-ne-du-metier-40-ans-dexperience-convertis-en-intelligence-artificielle/) ; corpus L1–3 | Communication GAM |
| S2 | [GAM Automobile](https://gam.dz/particuliers/automobile/) ; corpus L187–223 | Offre publique GAM |
| S3 | [Transformation IT GAM](https://gam.dz/de-la-numerisation-a-lia-en-passant-par-la-digitalisation-recit-dune-transformation-it-au-service-de-la-performance-operationnelle-et-de-la-satisfaction-client/) ; [GAMIA](https://gam.dz/gamia-lalgerian-intelligence-qui-reinvente-la-performance-dans-lassurance/) ; [Gestion centralisée / AGA](https://gam.dz/entreprises/devenir-aga/) | Communication GAM ; ne confirme pas les composants CV |
| S4 | [Qapter Underwriting](https://www.qapter.com/solutions/underwriting/) ; corpus L639–674 | Fournisseur |
| S5 | [Qapter Claims](https://www.qapter.com/solutions/claims/) ; corpus L1007–1124 | Fournisseur |
| S6 | [Qapter — preexisting/hidden damage](https://www.qapter.com/qapter-blog/detecting-hidden-preexisting-and-fraudulent-damages/) | Fournisseur, comparaison avant/après revendiquée |
| S7 | [Inspektlabs — inspection guide](https://inspektlabs.com/blog/everything-you-need-to-know-about-motor-insurance-claim-inspection/) ; [insurance](https://inspektlabs.com/insurance) ; corpus L1311–1660 | Fournisseur, chiffres non indépendants |
| S8 | [Progressive — claims](https://www.progressive.com/answers/how-to-file-an-auto-claim/) ; corpus L20–75 | Assureur US, non transposable juridiquement |
| S9 | [Progressive — Guided Photo](https://www.progressive.com/claims/faq/repair-estimates/) ; corpus fin (FAQ Photo Estimate) | Assureur US |
| S10 | [Covéa–Tractable, renouvellement 2026](https://tractable.ai/covea-renewal-tractable/) ; corpus fin | Communiqué de partenariat |
| S11 | [GAA — appraisal](https://gaa.qc.ca/en/documents/articles/damage-appraisal/how-is-automobile-damage-appraisal-done/) ; corpus L310–320 | Organisme professionnel Québec |
| S12 | [I-CAR — Repair vs Replace](https://www.rts.i-car.com/crn-2332.html) ; corpus L380–410 | Expertise technique |
| S13 | [I-CAR — Indirect Damage](https://rts.i-car.com/crn-1406.html) ; corpus L545–556 | Expertise technique |
| S14 | [CarDD](https://cardd-ustc.github.io/) | Recherche, perception |
| S15 | [MVA-CDD / CDDM](https://ieeexplore.ieee.org/abstract/document/10904063) ; [code/données](https://github.com/SCUT-CCNL/CDDM) | Recherche, fusion multi-vues |
| S16 | [CNA — Expert en assurance](https://cna.dz/expert-en-assurance/31/05/2021/) | Cadre algérien |
| S17 | [CNA — Loi 25-11 du 24/07/2025](https://cna.dz/publication-de-la-loi-n-25-11-du-24-juillet-2025-sur-la-protection-des-donnees-personnelles/30/07/2025/) | Loi 18-07 modifiée ; obligations à instruire avec conformité avant données réelles |
| S18 | [NIST AI RMF](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10) | Gouvernance volontaire, pas loi locale |
| S19 | [NASA — Requirements, Appendix C](https://www.nasa.gov/reference/system-engineering-handbook-appendix/) | Guide d'ingénierie |
| S20 | [Cheraga, comparaison GAMIA/Tractable, accepté 19/11/2026](https://asjp.cerist.dz/en/articleAparaitre/2760349) | Résumé seulement ; ne prouve pas l'architecture interne |

| S21 | Webinaire Buildathon GAM Assurances × CREARENA — I2 SmartClaim Vision, 03/12/2026, enregistrement 01:18:06 ; slides observées vers 30:55, 36:20–41:45 ; transcription automatique partielle fournie (~01:06–01:18). | Source directe des attentes, transcription bruitée ; aucune confirmation du schéma CSV, des seuils ni du calendrier officiel. |

**Gestion des changements :** [registre CR-01–40](04_Change_Register.md). Les choix de solution (seuils, repère 2D, stockage, modèles) sont des propositions d'ingénierie, pas des exigences contractuelles GAM.

**Validation :** revue métier Q01–Q15 et approbation requises avant production ; phase 2 MVP peut commencer avec ces hypothèses explicites.
