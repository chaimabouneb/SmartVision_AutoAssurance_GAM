# Pipelines — orchestration, cas limites et apprentissage

**ACI-SD | v0.2.1-design | 11/12/2026 | Proposition de conception — non validée GAM.**

## 1. DAG inference (ordre topologique)
Les états sont enregistrés par snapshot et stage. Exécution séquentielle MVP, parallélisation future par image/inspection indépendante. Les dépendances ci-dessous sont des dépendances de données ; un stage PARTIAL peut alimenter le suivant, ERROR/SKIPPED est propagé comme indisponibilité, pas liste vide.

| Étape | Dépendances | Traitement / stratégie minimale | Résultat et décision d'échec |
|---|---|---|---|
| S01 Intake M01 | — | schéma, autorisations, liens, capture/événement, stocker originaux, résoudre historique/risque | snapshot exact, sources absentes ; entrée invalide globale → FAILED ; fichier isolé → PARTIAL |
| S02 Quality M02 | S01 | décodage, Laplacien, histogramme/exposition, bruit/reflets/occlusion indicateurs ; CLAHE/gamma/denoise léger si utile, réévaluer original et dérivé | utilisabilité par tâche (IDENTITY, PERCEPTION, COMPARISON), défauts localisés ; pas de rejet global par défaut |
| S03 Identity & views M03 | S01,S02 | VIN/plaque fictifs lisibles (OCR si réalisable), attributs, conflit, vues AV/AR/G/D et obliques, gros plan, régions | MATCH/MISMATCH/UNKNOWN par lot/photo ; exclure preuves incompatibles ; continuer observations courantes non attribuées si possible |
| S04 Perception M04 | S02,S03 | baseline CV sur images synthétiques puis détecteur léger entraîné via adapter ; seuil recall choisi sur val ; masques, pièces, taille, gravité, criticité | observations par image, support du modèle, régions non évaluées ; candidat faible ≠ dommage confirmé |
| S05 Fusion M05 | S03,S04 | projections par pièce si valides, association spatiale/type/apparence, une observation ne rejoint qu'un cluster confirmé ; contrôle contradictions | DamageState, carte couverture/état, ambiguïtés ; ne pas doubler ni fusionner arbitrairement |
| S06 Comparison M06 | S01,S02,S03,S05 | référence par région avant événement ; compatibilité vue, alignement local ORB/RANSAC ou transformation valide ; métriques et incertitude, matching part/type/overlap/descripteur + candidats non appariés | ViewComparison + correspondances + raisons ; modèle planaire non fiable sur surfaces courbes → abstention |
| S07 Evolution M07 | S06 | règles pures BR-01–07,12,19 ; classer chaque état ou paire, intervalle Δ/τ, traiter réparations et disparition | Evolution et NO_VISIBLE_DAMAGE par région ; aucun historique → INDETERMINATE, current findings préservés |
| S08 Integrity M08 | S01,S03,S05,S07 | SHA256 et similarité candidate (pHash), EXIF/chronologie, contradictions, indemnisation, PV, scénario ; corpus autorisé | alertes + preuves + check statuses, absence de source = UNKNOWN ; pas verdict |
| S09 Decision M09 | S01,S02,S03,S04,S05,S06,S07,S08 | politique triage ordonnée et confiance séparée | scores, verrous, recommandation, raisons, vues à reprendre |
| S10 Report M10 | S01–S09 | rapport même partiel, images annotées et paires réellement comparables, carte, versions, limites | JSON + artefacts, PARTIAL ou COMPLETED ; erreur publication → FAILED récupérable |
| S11 Review M11 | S10 + acteur | correction motivée, revalider et recalculer conséquences, nouveau rapport et candidat label | version préservée, 409 conflit ; pas de mutation de checkpoint |

### Algorithmes et arbitrages
- Qualité : calibrer seuils par résolution et tâche sur validation ; flou faible ne détruit pas identité lisible. Une amélioration artificielle ne devient jamais preuve indépendante ; enregistrer le choix original/dérivé. Aucune super-résolution générative.
- Perception : baseline simple (contrastes/formes, templates visuels déclarés, pas données latentes) ; modèle léger segmentation entraîné ensuite (p. ex. torchvision ou YOLO-seg selon licence et matériel). Si pas de support de BREAKAGE/rare/zone, signaler. La baseline déterministe ne remplace pas l'exigence d'un entraînement reproductible ; résultat ML non livré = écart MVP. Localisation des pièces via repère/segmentation visible, pas ID de simulateur. Recall prioritaire, conserver candidats à revue ; publier FP/dossier. Pas de coût ou sécurité déduits de la gravité.
- Fusion : regrouper seulement si identité/vues/part compatibles ; projections communes + IoU/position/forme ; assignation à coût avec option non apparié (Hungarian facultatif, dummy nodes et gate avant/après) ; préserver split/merge ambigus. Ne pas fusionner par classe/pièce seule. Mesure représentative de la zone comparable, pas addition de surfaces. Conflit intact/dommage si même zone effectivement visible et sensibilité suffisante ; sinon occultation/UNKNOWN.
- Alignement : extraire points de référence hors zones endommagées si possible, filtrer correspondances, estimer homographie locale seulement si modèle géométrique adéquat ; vérifier nombre/spread d'inliers, erreur résiduelle à résolution fixe, dégénérescence et couverture commune, cohérence photométrique. Échec = non comparable. Aucun homography global sur véhicule 3D. Préférer vues canoniques proches, alignement par pièce ; mesurer le biais par éclairage/rain/occlusion. Seuils illustratifs dans policy, sélectionner sur validation. Les références CarDD/CDDM soutiennent perception/fusion, pas la classification longitudinale comme telle.
- Matching : même véhicule établi et même région, contraintes de part/temps/repère et candidats ; comparer forme/position/apparence, pas seulement IoU ; conserver candidats non liés et marge d'ambiguïté. Pas d'obligation 1:1 si impacts fusionnés, revoir. Une correspondance élevée ne prouve pas à elle seule un dommage ancien. Une mesure d'étendue normalisée n'est possible qu'avec masques et région commune ; Δ=[current.lower−old.upper,current.upper−old.lower], bornes conservatrices, τ>0. Cas de nature/gravité contradictoires → revoir. Intervalle d'incertitude expérimental, pas IC garanti.

## 2. Fraude et intégrité — catalogue minimal
| Code | Entrée / règle | Sortie / action |
|---|---|---|
| IDENTITY_MISMATCH | contradictions VIN/plaque vérifiées, véhicule incompatible | BLOCKING, exclure preuve concernée, HUMAN_REVIEW |
| IDENTITY_UNKNOWN | identité insuffisante | REVIEW, pas de temporalité affirmative |
| DUPLICATE_EVIDENCE | hash exact entre événements, contexte d'utilisation vérifié | BLOCKING si présenté comme preuve actuelle, revue ; même événement = déduplication ou reprise légitime |
| SIMILAR_IMAGE_CANDIDATE | pHash proche, jamais preuve seule | REVIEW, vérification visuelle ; si non implémenté déclarer limite (FR-13/AC-39 non livré) |
| CAPTURE_TIME_CONFLICT | capture incompatible événement selon fiabilité | REVIEW/BLOCKING si conflit matériel, pas d'auto-fraude |
| METADATA_MISSING | EXIF absent | INFO, vérifier autres sources, pas fraude |
| VIEW_CONTRADICTION | même zone suffisamment visible, observations incompatibles | REVIEW, garder conflit et observations |
| PRIOR_DAMAGE_MATCH | correspondance avec historique | INFO/REVIEW selon contexte ; ni fraude ni causalité |
| PRIOR_COMPENSATION_MATCH | dommage/pièce lié à événement indemnisé | REVIEW, lien candidat/confirmé ; paiement ≠ réparation, pas décision double indemnisation automatique |
| SCENARIO_INCONSISTENT | règle métier explicite, type/zone/impact incompatible candidat | REVIEW, expliquer et laisser indirect damage possible |
| SCENARIO_UNKNOWN | absent/non structurable | REVIEW si matériel |
| MANIPULATION_SUSPECTED | uniquement modèle validé ou indice documenté | extension C, jamais authentification ; non évalué si absent |

Chaque contrôle rend CHECKED/CANDIDATE/UNKNOWN/NOT_SUPPORTED et evidence refs, source scope/version. Recherche cross-case via index de blobs et hash visuel filtré par ACL **avant** comparaison ; pas de divulgation d'identifiants/images non autorisés. Alerte prior compensation possible pour dommage stable/aggravé, jamais déduction d'intention. Externe GAMIA = input distinct, simulation et échelle/version affichées. Si historique indisponible, ne pas présenter « aucune fraude ».

## 3. Indice et routage (ordre strict, UC-10)
Composantes [0,1] : qualité utile, couverture, identité, perception, appariement, évolution ; chacune `value|null`, `applicable`, méthode et raisons. Heuristique initiale : minimum des composantes requises disponibles, null si une composante requise manque ; valeur affichée /100, non calibrée. Pour rapport courant sans historique, composantes temporelles inconnues et indice global null (indice perception séparé possible). Ne jamais intégrer un score fraude dans cette moyenne/minimum.

```
if identity_mismatch or material_blocking_alert or valid_external_high_risk:
    HUMAN_REVIEW
elif current_evidence_missing_and_recoverable and not chronological_conflict:
    RECAPTURE (specific views; no retrospective claims)
elif identity_unknown or essential_history_missing or material_indeterminate or
     material_aggravation or disputed_repair or material_scenario_unknown_or_inconsistent or
     external_risk_unavailable_invalid_stale or material_stage_failure or
     global_confidence_missing_or_below_policy:
    HUMAN_REVIEW
elif policy_simple_case and all_required_checks_pass and valid_external_low_risk:
    PREVALIDATION_ELIGIBLE
else:
    HUMAN_REVIEW
```
Le risque externe inconnu ne bloque pas l'analyse physique, mais bloque prévalidation. Recapture ne peut pas combler un passé manquant ; si problème actuel et passé, consigne recapture + limites historiques et nouveau run, ensuite revue. Aggravation même certaine et risque faible → HUMAN_REVIEW. Les règles ne sont pas des seuils GAM. Le rapport expose toutes les causes y compris secondaires. Pas de paiement/refus.

## 4. State machine et reprise
Run: QUEUED → RUNNING → COMPLETED | PARTIAL | FAILED ; FAILED/PARTIAL → nouvelle tentative explicite du même run pour échec transitoire, conserver checkpoints compatibles et rapports antérieurs ; si nouvelles entrées/règles/modèle/code → nouveau run. `CANCELLED` optionnel non MVP. Révision de rapport ≠ run ; nouvelle acquisition ≠ correction. Lease 60 s, heartbeat 15 s (config), un worker, reprise seulement lease expirée et fencing token; stage output accepté uniquement si attempt actuel. Timeout 60 s/image candidat et budget dossier configurable (pas SLA), limiter retries à 1 pour transitoires. Défaillance permanente isolée, jamais boucle infinie. Checkpoints par stage et digest des dépendances; re-exécution invalide descendants. Publication atomique des références uniquement après blob durable; erreurs de rendu ne font pas disparaître résultats. État COMPLETED = toutes étapes matérielles réalisées, pas toutes classifications certaines ; PARTIAL = source/étape matérielle manquante même si un rapport existe (AC-65). FAILED = aucun rapport fiable publié ou échec global ; UI montre motifs.

## 5. Training DAG indépendant (UC-16)
1. Générateur Day 3 : états T0/T1/T2 par véhicule, réparations, paiements séparés, scénarios, images multi-vues (4–6), vue partielle et anomalies ; mêmes défauts persistants géométriquement cohérents. 60 véhicules / 720–1080 images cibles initiales, réduire si temps ; variations de templates distinctes. Seed, versions, sources, licences. Labels : masques, état physique/track GT, couverture, correspondances, temporalité, anomalies, provenance.
2. Export deux espaces : `serving/` images + manifestes observables ; `labels_private/` GT réservé aux entraînement/évaluation ; aucun identifiant de dommage/masque ou repère caché fourni au worker. Ne pas encoder classe/split/GT dans noms de fichier ou metadata visible. Fixtures de règles séparées et explicitement oracle.
3. Split par véhicule ET famille template/source (groupes connexes si partage), 60/20/20 indicatif ; si rareté, documenter et ajuster avant gel. Aucun dérivé proche cross split. Train augmentation seule, validation réglage seuils et choix modèle, holdout final gelé ; jeu de régression indépendant distinct du test final si itérations répétées. Mesurer labels et images par classe, condition et famille.
4. Baseline déterministe puis entraînement léger offline. Config/seed/code/env/hash, métriques (precision/recall, mAP, IoU, FP/dossier, association, aggravation, risque/couverture) ; validation seule pour choix seuil, test gelé une fois choix fixé ; IC/efffectifs, N/A sans support. Prétraitement partagé train/serve. Aucune garantie d'écart synthétique-réel.
5. Enregistrer candidat (hash, support classes, config, métrique, limitations), gate : intégrité dataset, contrat, tests critiques et régression, approbateur explicite ; candidat régressif/rejeté n'est pas actif. L'activation atomique du profil approuvé et rollback vers ancien profil approuvé n'affectent pas runs déjà pinés. Mode déterministe approuvé séparément. Ne jamais entraîner dans processus web.
6. Corrections : CANDIDATE → VALIDATED/REJECTED par expert distinct de l'action de correction (même personne possible en démo, décision distincte) ; labels versionnés, intégrer à futur train/val après split check, jamais test gelé. Pilotage réel avec 1–2 experts conditionnel : annotations indépendantes, accord, erreurs, temps, charge revue et validation GAM.

## 6. Stratégie de tests
T1 unitaires du domaine (fixtures oracle, toutes BR/AC critiques) ; T2 contrats et adaptateurs (JSON invalides, modèle interchangeable, formats, SQLite/ACL) ; T3 intégration (worker, crash/lease/idempotence, références, recapture, correction et reprise) ; T4 E2E images réellement prédites (sans oracle) ; T5 ML (manifestes/split/calibration/holdout/regression/rollback) ; T6 UI et sécurité (rôles, parcours, exports, path traversal, confidentialité). Mapping individuel des 65 AC et 40 CR dans [traceabilité](08_Traceability.md). Les objectifs de métrique sont ceux de la baseline, non des résultats. Tests supplémentaires : crash entre blob et commit, perte du disque/DB verrouillée, stale review, race active model, corruption checkpoint, accès cross-claim et input trop volumineux.
