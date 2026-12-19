# Références techniques et revue des alternatives

**ACI-SD | v0.2.1-design | 11/12/2026 | Proposition de conception — non validée GAM.**

Sources consultées le 11/12/2026. Références métier déjà dans le SRS v0.2 ; ces sources justifient le design, pas les seuils, le schéma GAM, ni une performance mesurée.

| ID | Source | Application / limite |
|---|---|---|
| R01 | [Fowler — Monolith First](https://martinfowler.com/bliki/MonolithFirst.html) | frontières apprises avant distribution ; discipline modulaire nécessaire |
| R02 | [Cockburn — Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/) | ports et adaptateurs, tests métier sans UI/DB |
| R03 | [Azure — Pipes and Filters](https://learn.microsoft.com/en-us/azure/architecture/patterns/pipes-and-filters) | modules composables ; ici orchestrateur local, pas Azure imposé |
| R04 | [Azure — Claim Check](https://learn.microsoft.com/en-us/azure/architecture/patterns/claim-check) | références de blobs, pas images dans messages ; broker futur seulement |
| R05 | [C4 model — diagrams](https://c4model.com/diagrams) | contexte/container/component ; container C4 = application/store, pas Docker |
| R06 | [SQLite WAL](https://www.sqlite.org/wal.html) et [Foreign Keys](https://www.sqlite.org/foreignkeys.html) | un écrivain à la fois, transactions, activation FK ; PostgreSQL si contention |
| R07 | [OWASP File Upload](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) | validation, limites, stockage privé, défense multicouche ; pas audit sécurité réalisé |
| R08 | [JSON Schema 2020-12](https://json-schema.org/draft/2020-12), [Pydantic Models](https://docs.pydantic.dev/latest/concepts/models/) | schémas contractuels et validation ; invariants inter-champs restent métier |
| R09 | [OpenCV feature matching + homography](https://docs.opencv.org/4.x/d1/de0/tutorial_py_feature_homography.html) | candidat alignement local ; homographie ne résout pas géométrie 3D générale |
| R10 | [CarDD](https://cardd-ustc.github.io/) | dataset perception, vérifier licence ; non longitudinal |
| R11 | [MVA-CDD / CDDM](https://ieeexplore.ieee.org/abstract/document/10904063) | fusion et alignement multi-vues ; méthode étudiée, pas preuve de temporalité |
| R12 | [Google Rules of ML](https://developers.google.com/machine-learning/guides/rules-of-ml/) | baseline, training-serving skew, features cohérentes |
| R13 | [scikit-learn cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html) | split par groupe ; groupes doivent inclure familles template/source |
| R14 | [NIST AI RMF Measure playbook](https://airc.nist.gov/airmf-resources/playbook/measure/) | mesure, limites, validation et surveillance ; cadre 1.0 de référence, pas loi ni certification |
| R15 | [Google ML quality guidelines](https://docs.cloud.google.com/architecture/guidelines-for-developing-high-quality-ml-solutions) | holdout, data leakage et documentation des modèles |

**Lecture 80/20 pour entretiens** : R01/R02/R03 (frontières, injection, DAG) ; R05 (niveaux C4) ; R06/R07 (transactions et sécurité) ; R09 (hypothèses de géométrie) ; R12/R13/R14 (ML systems, fuite, validation). Comparer les alternatives par coût, risques, délai, opérabilité, testabilité, pas uniquement par popularité. Les ADR ci-joints indiquent critères de révision.
