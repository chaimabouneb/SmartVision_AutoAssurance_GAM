# Structure du dépôt et plan de construction

**ACI-SD | v0.2.1-design | 11/12/2026 | Proposition de conception — non validée GAM.**

## 1. Organisation cible (pas encore implémentée)
```
AutoClaim_AI/
  README.md
  docs/01_Business_Analysis/  # baseline originale intacte
  docs/02_System_Design/      # ce dossier
  pyproject.toml              # Python 3.11/3.12 selon compatibilité testée, lock
  src/autoclaim/
    domain/                   # IDs, enums, value objects, invariants purs
    application/              # use cases, ports, orchestration
    modules/
      evidence/               # intake, history gateway
      quality/                # image quality / derivatives
      identity/               # identity, views, coverage
      perception/             # detect, segment, locate, severity adapters
      fusion/                 # per-inspection states / map
      temporal/               # reference, alignment, matching
      aggravation/            # domain rules / classification
      integrity/              # duplicate, metadata, historical, scenario
      decision/               # score / gates
      reporting/              # report, export, revision
    infrastructure/           # SQLite, file store, model registry, clock
    web/                      # FastAPI routes, templates, sessions, ACL
    worker.py                 # durable job loop
    bootstrap.py              # dependency injection
  training/                   # generator, dataset builder, train/eval/promote CLI
  config/                     # versioned taxonomies and policies
  tests/{unit,contract,integration,e2e,ml,security}/
  fixtures/                   # oracle fixtures clearly separate
  var/                        # gitignore; private blobs, models, dataset
```
Éviter sous-dossiers vides et abstractions cérémonielles : créer un module quand un test/contrat l'exige. `domain` et `application` partagés minimaux ; règles métier spécifiques dans `modules/aggravation` et `modules/decision` sans infrastructure. API/worker même package, training importe preprocessing commun, aucune dépendance inverse. Pas de commit de données/model weights/secret. Pin versions après smoke test sur matériel disponible, documenter licence des modèles (Ultralytics AGPL/Enterprise à examiner si usage) et datasets. Choix candidats : NumPy/OpenCV/Pillow, PyTorch/torchvision, SciPy, Pydantic v2/FastAPI/Jinja2, sqlite3, pytest, scikit-learn. Pas d'installation nécessaire pour cette phase de design.

## 2. Plan par tranches verticales (budget initial 63 h, 6 h analyse/design comprises)
| Lot | Budget | Travail et formation 80/20 | Gate / livrable |
|---|---:|---|---|
| Business + design | 6 h | exigences, contrats, diagrammes, ADR, revoir risques | baseline + design + questions ouvertes |
| Dataset & training | 12 h | 3 h générateur état/renderer/GT séparé ; 3 h variabilité et split ; 3 h baseline/train léger ; 3 h eval/manifest/model registry | manifestes validés, images cohérentes, split gelé, entraînement reproductible |
| Qualité, identité, perception | 12 h | qualité par tâche, correction, identité/vues, détecteur + pièces, gravité ; tests | observations réelles, scores, unknown support, preuves |
| Fusion, comparaison, aggravation | 15 h | carte, matching, référence, géométrie, règles, tests d'incertitude | tous statuts/régions, AC-01–07/17–23/37–45 |
| History, decision, UI, review | 12 h | contrôles exact/similaire, scénario, score, worker/API, interface, rapport et feedback | scénario complet + partiel + revue, JSON, corrections versionnées |
| Tests, livraison | 6 h | e2e gelé, stress, sécurité, reprise, README, démo | exécution propre, mesures, écarts explicites |
| Total | 63 h | chaque lot inclut lecture/expérience/tests | pas promesse de résultat réel |

**Ordre recommandé** : créer skeleton API/CLI + une tranche fixture dès le premier lot de code ; intégrer le worker et la persistance tôt, pas seulement fin du projet. Tranche 1: dossier fictif → rapport partiel sans historique. Tranche 2: images actuelles/historiques → état → évolution. Tranche 3: alertes/triage et feedback. Tranche 4: entraînement et release gate + tests finaux. Chaque incrément exécutable. La répartition est celle de la baseline v0.2, pas un nouveau calendrier officiel ; au 11/12 réévaluer temps restant avant d'engager fonctionnalités S/C. Si temps limité, réduire variété, UI et sophistication ; ne pas retirer verrous, audit ou inconnus. Documenter tout Must non livré (en particulier similarité, modèle entraîné, contrôles météo si non réalisables). PDF, NLP avancé, 3D, manipulation IA, coût et intégration réelle différés.

## 3. Day 3 — Synthetic Data Generation : première séance 3h
- 30 min : lire CarDD/CDDM (types, multi-vues), JSON Schema et group split ; comprendre génération vs annotations ; choisir pièces extérieures planes simplifiées (portes/capot/pare-chocs schématiques) et 3 classes.
- 35 min : définir état canonique par véhicule, région et dommage ; événements ordonnés T0/T1/T2 ; scénarios stables/nouveaux/aggravés/réparés/absents, identité incohérente et preuve manquante. Définir renderer simple déterministe et famille template.
- 75 min : implémenter générateur minimal (2–3 véhicules, 3 états, 4 vues) ; renderer à partir d'état, projection/occlusion et bruit paramétrés ; créer `serving/` + `labels_private/` distincts, images et manifestes valides. Pas de vérité GT dans serving. Éviter dataset uniquement dessin simpliste sans négatifs/variations.
- 40 min : vérifier images/masques visuellement, hash/dates, invariants, reproduction seed, séparation groupes ; fixture de cas aggravé vs nouveau impact ; documenter paramètres et limites. Étendre ensuite à 60 véhicules seulement si cohérence établie.

Gate Day 3 : un mini dataset utilisable, contrat validé, cas reproductibles, vérité terrain indépendante et diagramme de génération. Pas de modèle performant exigé le premier jour de données. Formation et expérimentation en parallèle.

## 4. Definition of Done technique
- Chaque module expose contrat et test associé, comportement explicite en cas de données manquantes.
- Tous les AC M réussis avant déclaration MVP complet ; objectifs expérimentaux ML publiés même si non atteints. Toutes CR tracées et S/C différées identifiées.
- Installation clean, démarrage web/worker, exemple import, rapport et réouverture, corrections, modèle candidat approuvé/rollback en démo.
- Aucun faux éligible sur fixtures bloquantes, aucune inférence utilisant GT, aucun accès cross-case interdit, aucune décision financière.
- Validation GAM encore requise, aucune homologation par la seule réalisation des documents.
