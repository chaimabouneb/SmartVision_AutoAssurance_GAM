# Persistence, sécurité et cycle de vie

**ACI-SD | v0.2.1-design | 11/12/2026 | Proposition de conception — non validée GAM.**

## 1. Modèle physique minimal
[Diagramme](diagrams/Persistence.drawio). SQLite relationnel pour identités, jobs et versions ; payloads structurés JSON immuables pour snapshot/stage/report/review/manifest ; fichiers adressés par hash pour images, masques, modèles. Ce compromis évite 30 tables et migrations coûteuses mais conserve clés et versions ; normaliser les événements/observations si requêtes réelles justifient. DDL exécutable de conception [schema.sql](contracts/schema.sql) ; à migrer/tester au développement. Les JSON ne dispensent pas de valider relations inter-entités et autorisations en application.

| Table | Rôle / index |
|---|---|
| vehicle, claim, inspection | identités attendues et contexte ; claim.vehicle_id, inspection.vehicle_id |
| blob, photo | SHA256, taille/type, image→inspection ; mêmes bytes ≠ même événement ; index hash |
| artifact | original photo parent, kind et blob dérivé, transform/version ; FK |
| claim_access | ACL par principal et claim ; accès historiques explicitement autorisé |
| snapshot, snapshot_photo | payload digest + références exactes ; unique claim/digest ; photo N:M snapshot |
| model_release, active_profile | modèle/candidat et activation distincte ; approbation validée par service |
| run | unique idempotency digest, pinned versions, status, lease/fence ; queue index |
| stage_result | run/stage/attempt, checkpoint/input digest, output artifact refs/payload ; immuable |
| report | run/revision, immutable payload, previous_report_id ; unique run/revision |
| review | base report, new report, author, reason, operations ; nouvelle révision transactionnelle |
| annotation | review, label/status, source hash, validator ; candidats conservés |
| dataset_manifest | version/digest, split/metadata JSON ; jamais lu par inference |
| audit_event | action/actor/entity/time/reason/trace, append-only logique |

## 2. Transactions et idempotence
- Activer `PRAGMA foreign_keys=ON` sur chaque connexion ; WAL sur disque local, busy_timeout=5s ; DB écritures brèves, un worker. Pas de partage SQLite WAL sur filesystem réseau. Requête API import ne tient aucune transaction pendant décodage/inférence. DDL schema versionnée via migrations ; backup avant migration.
- Blob : stream taille bornée vers temp hors public, valider signature/décoder en limite, hash SHA256 ; fsync fichier, move atomique sur même volume, puis commit métadonnées. Réutiliser un blob identique sans confondre occurrences ; ref DB jamais vers fichier incomplet. Crash avant commit → orphan récupérable après délai/scan ; aucun effacement si référence DB ; scan intégrité et quarantine, pas de GC automatique en démo. Un disque plein renvoie erreur explicite. SHA256 prouve égalité de bytes, pas authenticité/date.
- Snapshot : canonical JSON UTF-8 tri clés et ordre listes déterministe défini, digest calculé après validation, `received_at` et autres faits importés conservés (pas horodatage de retry ajouté au digest) ; ACL réévaluée à chaque accès. Tout ajout/remplacement logique crée un nouveau snapshot, l'ancien inchangé.
- Run key = hash(snapshot digest + model profile digests + config digest + pipeline/code version + execution mode). Répéter requête retourne run existant ; si FAILED et retry autorisé, transition même run/attempt incrémenté. `BEGIN IMMEDIATE` pour claim/lease + vérification status/fence ; commit. Calcul hors transaction. Checkpoint écrit dans transaction vérifiant run/attempt/fence ; heartbeat périodique. En cas de lease expirée, reclaim et ancien worker ne publie plus. Validité checkpoint = mêmes entrées, mêmes versions, hash vérifié. Stage retenté → nouveaux checkpoints et invalidation descendants ; aucun doublon métier publié. Run terminal et rapport initial publiés atomiquement. Report version n est créée avec optimistic lock latest revision n−1, review + audit dans même transaction. Si retry d'un PARTIAL déjà publié, créer une nouvelle révision et garder l'ancien rapport ; invalider/revoir les corrections devenues obsolètes, ne pas les recopier silencieusement.
- Model registry : état APPROVED après vérifications + approbation, active_profile pointe vers version approuvée ; changement et audit atomiques. Rollback vers version approuvée précédente, jamais artefact rejeté ; les runs utilisent versions pinées. Référentiels immuables par digest, invalides refusés.

## 3. Arborescence des données (hors Git)
```
var/
  db/autoclaim.sqlite
  blobs/sha256/ab/<digest>
  tmp/                  # staging, quotas et nettoyage
  exports/<report_id>/<revision>/
  models/<digest>/      # read-only serving artifact
  training/             # ACL/processus séparés à terme
    datasets/<version>/serving/
    datasets/<version>/labels_private/
    experiments/<id>/
    registry/
  logs/                 # métadonnées seulement
```
Le MVP applique une séparation logique de processus et de répertoires ; un utilisateur OS unique peut techniquement lire les deux. En production isolation OS réelle (service accounts, mount labels_private interdit au worker). Le worker reçoit seulement manifestes observables. Originaux privés, dérivés référencés, exports redacted sur copies : masking visage/plaque fictifs, métadonnées sensibles supprimées de copie, garder original protégé. L'accès à un dossier ne donne pas automatiquement accès à tous les dossiers du véhicule ; contrôle ACL de chaque source, export limite les preuves à ce qui est autorisé. Aucune URL externe dans import. Seules données synthétiques et ressources licenciées.

## 4. Menaces et récupération
| Cas | Protection MVP | Gate réel |
|---|---|---|
| upload malveillant / image bombe | JPEG/PNG signature + décodeur borné, max pixels/octet, nom aléatoire/hash, no traversal/symlink, pas ZIP/URL | sandbox, AV, mise à jour dépendances |
| fuite de preuve cross-case | filtrage ACL avant index lookup, aucun identifiant non autorisé, logs minimaux | SSO, RBAC + tenant boundaries, tests intrusion |
| altération preuve / rapport | hash, append-only logique, version et provenance, pas d'écrasement | stockage immuable, audit renforcé |
| erreur / crash / DB busy | timeout, backoff court, transaction, lease, checkpoint, FAILED/PARTIAL | sauvegarde, haute disponibilité selon SLA |
| perte modèle / corruption | checksum au chargement, refuser version invalide, rollback approuvé | registry sécurisé, CI signed artifacts |
| concurrence correction | revision compare-and-swap + transaction, 409 | multi-utilisateurs validés |
| confidentialité | données fictives, accès local, pas réseau externe | DPO, loi 18-07 modifiée, retention/chiffrement/effacement approuvés |

Sauvegarde via SQLite backup API cohérent + manifeste blobs/model/config correspondant, arrêt écritures durant capture minimale ; restore test sur dossier fictif, integrity_check, foreign_key_check, hash scan et réouverture rapport. Ne pas copier fichier DB seul pendant WAL actif. RPO/RTO et rétention non connus : documenter mesures, pas SLA. Aucune décision financière persistée dans l'application.
