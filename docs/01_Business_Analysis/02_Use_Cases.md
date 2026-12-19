# Processus métier, cas d'utilisation et règles

**ACI-UC-001 | v0.2 | 06/12/2026 | Proposition MVP, non validée par GAM**

Référentiel : [SRS](01_Requirements.md). Les statuts et identifiants sont communs à la [validation](03_Acceptance_Criteria.md).

## 1. Processus et responsabilités

- [AS-IS éditable](diagrams/AS_IS.drawio) : reconstruction fonctionnelle à partir du PV et des sources GAM S1–S3 et webinaire S21, non description vérifiée de l'ordre exact des opérations. GAM annonce expertise à distance, GAMIA intégré, scoring et traitement de dossiers simples ; le rôle exact d'un fournisseur CV reste inconnu.
- [TO-BE éditable](diagrams/TO_BE.drawio) : agent d’expertise longitudinal, distinct de l’agent de traitement des dossiers, appelé par le SI, utilisant les observations historiques et actuelles ; les résultats sont transmis au SI/expert. Les décisions de garantie, responsabilité et indemnisation restent hors module.
- Gestionnaire : déclenche l'analyse et exploite les résultats. Expert : valide constat, évolution, gravité et réparabilité. Analyste fraude : interprète les alertes. SI/GAMIA : fournit contexte et risque existant, conserve les décisions autorisées. Assuré/agent : fournit ou complète les preuves. IT/conformité : définit accès, politique de données et interfaces.

## 2. Catalogue des cas d'utilisation

| UC | Acteur principal | Déclencheur / résultat | Exigences |
|---|---|---|---|
| UC-01 Recevoir dossier | SI | Déclaration ou demande d'analyse → dossier validé / erreurs explicites | FR-01, FR-32 |
| UC-02 Consulter historique | SI/gestionnaire | Dossier valide → inspections et réparations retrouvées ou indisponibles | FR-02, FR-28, FR-29 |
| UC-03 Contrôler preuves | Gestionnaire | Lots reçus → qualité, couverture, dérivés, consignes de reprise | FR-03–05, FR-25 |
| UC-04 Vérifier véhicule | SI/expert | Photos et données → MATCH/MISMATCH/UNKNOWN avec motifs | FR-06 |
| UC-05 Analyser dommages | Expert | Images exploitables → type, localisation, pièce, gravité/UNKNOWN | FR-07–08, FR-22, FR-30 |
| UC-06 Consolider multi-vues | Expert | Observations → états uniques par inspection, ambiguïtés explicites | FR-09, FR-27 |
| UC-07 Comparer inspections | Expert | Historique + états → référence par région, correspondances et mesures comparables | FR-04, FR-10, FR-34 |
| UC-08 Établir aggravation | Expert | Correspondances → statuts temporels et motifs, ou abstention | FR-11–12, FR-30, FR-34 |
| UC-09 Recouper incohérences | Analyste fraude | Historique, images, scénario → alertes documentées | FR-13–15, FR-27–28 |
| UC-10 Orienter dossier | Gestionnaire/SI | Constats et risque externe → recommandation et raisons | FR-16–18, FR-25, FR-30 |
| UC-11 Produire rapport | Gestionnaire/SI | Analyse complète ou partielle → rapport versionné avec preuves | FR-19, FR-21, FR-26, FR-32–34 |
| UC-12 Réviser résultats | Expert autorisé | Rapport à revoir → correction motivée, originale préservée | FR-20–21, FR-32, FR-36 |
| UC-13 Aider réparation (C) | Expert | Données OEM suffisantes → opération indicative ou avis expert | FR-23, FR-37 |
| UC-14 Examiner manipulation (C) | Analyste fraude | Indices disponibles → suspicion, jamais verdict d'authenticité | FR-24 |

| UC-15 Importer expertise (S) | Expert/IT | PV/CSV → observations et données structurées, lignes invalides isolées | FR-29, FR-31, FR-37 |
| UC-16 Entraîner et promouvoir | ML engineer / expert | Dataset versionné → candidat évalué, validation/rejet et version déployable | FR-35–36, NFR-15–16 |

## 3. Cas critiques détaillés

### UC-03 — Qualité et couverture des preuves
**Préconditions :** dossier identifié, fichiers référencés. **Succès :** conserver les originaux ; valider décodage ; évaluer flou, lumière, bruit, occlusion, reflets, résolution, angle ; attribuer qualité par tâche/région ; établir carte de couverture (vues globales avant/arrière/G/D et gros plans pertinents, vues additionnelles selon besoin) ; fournir les motifs et vues à reprendre. Si défaut récupérable, correction classique non destructive (exposition, bruit, netteté) puis réévaluation ; original disponible. Ne pas rejeter globalement une image partiellement utile, ni halluciner de détails. Qualité par usage/région, non simple moyenne. **Exceptions :** fichier invalide isolé ; lot partiel traité sans inventer une couverture ; lot actuel insuffisant → RECAPTURE si corrigible, sinon HUMAN_REVIEW ; historique irrécupérable → statut temporel INDETERMINATE. Les nouvelles photos constituent une nouvelle acquisition, pas une preuve rétrospective de l'état avant sinistre.

### UC-07 — Comparer deux ou plusieurs lots
**Préconditions :** observations actuelles disponibles ; inspections historiques et identité si disponibles. Sans historique, produire les constats actuels et INDETERMINATE pour la temporalité. **Succès :** sélectionner la référence antérieure fiable par pièce/région (T0, sinistre antérieur, post-réparation) ; vérifier identité, chronologie et couverture ; associer les états via pièce, région, géométrie et apparence ; associer les vues compatibles, déterminer comparabilité locale (alignement, erreur résiduelle, zone commune, éclairage) et conserver les mesures de fiabilité ; estimer variation d'étendue/gravité en repère commun et incertitude ; conserver les candidats non appariés. **Exceptions :** angles incompatibles, reflets, zone invisible, identité ambiguë ou contradictoire, réparation incertaine, historique contradictoire, appariement multiple ou split/merge non résolu → ne pas forcer de conclusion. Une région fiable peut être analysée indépendamment d'une région inconnue.

### UC-08 — Détecter l'aggravation (cœur métier)
**Préconditions :** résultats UC-07 ; seuil/tolérance et politique versionnés. **Succès :** appliquer la table §4 à chaque dommage ; distinguer variation réelle et erreur de mesure ; établir statut, motifs, références aux observations, étendue/gravité avant/après ; signaler l'intervalle temporel et l'imputabilité non établie ; consolider tous les statuts au niveau dossier sans double comptage. **Exceptions :** mesure non comparable, seuil non franchi de manière concluante, changement contradictoire, remplacement non documenté ou identité insuffisante → INDETERMINATE selon la région. Un dommage indépendant sur la même pièce est NEW si les preuves antérieures sont suffisantes, pas AGGRAVATED. Aucun statut ne prouve une fraude.

### UC-10 — Recommander le parcours du dossier
**Préconditions :** analyse complète ou partielle, statut des entrées externes connu. **Succès :** exposer séparément confiance perception/identité/appariement/évolution et suffisance de preuve ; fournir indice global de fiabilité explicable distinct du risque, vérifier les verrous de la table §5 ; appliquer politique de triage versionnée ; transmettre recommandation et causes, sans paiement ni refus. **Exceptions :** score externe absent/invalide/non comparable → HUMAN_REVIEW ; défaut de qualité récupérable → RECAPTURE sauf alerte bloquante ; erreur technique → statut d'exécution distinct, reprise ou revue ; pas d'auto-prévalidation par défaut. **Postcondition :** rapport versionné, traitement humain ou demande de preuve possible.

### UC-12 — Révision humaine
Le réviseur autorisé consulte images originales et dérivées, preuves, correspondances et motifs ; confirme, ajoute un dommage manquant, retire un faux positif ou corrige masque, classe, pièce, gravité, statut ou rapprochement ; indique une justification, date et identité de revue ; une nouvelle version est enregistrée, l'ancienne conservée. Le SI reçoit le résultat révisé. Chaque correction devient un candidat d’annotation distinct ; validation par expert avant usage en entraînement. Aucun apprentissage automatique sur corrections non qualifiées.

### UC-05/06 — Perception et fusion
Détecter avec rappel prioritaire ; candidats faibles visibles en revue, classes supportées affichées. Mesurer type, localisation, étendue et gravité visuelle ; criticité de zone indépendante. Consolider sur la carte canonique par pièce ; signaler contradictions inter-vues sans confondre occultation et contradiction réelle. Ne pas augmenter le nombre de dommages parce qu'ils apparaissent dans plusieurs photos.

### UC-09 — Recoupement historique
Rechercher doublons exacts et ressemblances candidates dans le corpus autorisé, y compris d'autres véhicules/dossiers ; analyser chronologie, identité, cohérence inter-vues, historiques d'indemnisation et scénario. Préserver le lien de preuve et le caractère incertain de chaque alerte. Indemnisation n'implique pas réparation, et un choc éloigné n'est pas une preuve d'incompatibilité physique. Ne jamais accéder à un dossier non autorisé.

### UC-11 — Rapport et application
L'utilisateur ouvre/import un dossier, déclenche l'analyse, consulte progression, résultats actuels et historiques, carte par pièce, preuves annotées côte à côte et alertes, puis exporte JSON ; PDF si implémenté. Sans comparaison possible, afficher cause et état actuel plutôt qu'une paire artificielle. Réouverture : résultat versionné et corrections conservés.

### UC-15 — Import expertise (S)
Accepter PV et CSV candidats, valider schéma, dates, unités, liens et source ; les lignes invalides sont isolées et les valeurs absentes restent inconnues. Un extrait textuel garde son passage source et sa validation ; un avis réparation ne vaut pas preuve d'exécution. Aucune estimation de coût réel à partir d'un CSV fictif.

### UC-16 — Apprentissage contrôlé
L'ingénieur prépare un manifeste de données et labels validés, sépare véhicules/templates, lance entraînement hors ligne, évalue rappel/précision par classe, régression et calibration ; produit un artefact candidat versionné. Un approbateur explicite contrôle les résultats avant promotion. Candidat rejeté : modèle approuvé inchangé. Correction non validée : exclue. Retour à la version précédente possible. Évaluation pilote réelle conditionnée à l'accès et à la validation GAM.

## 4. Règles métier et table de classification

| ID | Règle |
|---|---|
| BR-01 | Comparaison temporelle affirmative uniquement si identité suffisamment établie, chronologie valide et région comparable. |
| BR-02 | Non-observé, non-détecté et réellement absent sont distincts ; aucune absence inférée d'une image inutilisable. |
| BR-03 | Aggravation = même dommage apparié + évolution défavorable significative au-delà de tolérance/incertitude, ou évolution de nature/gravité établie. |
| BR-04 | Un autre impact sur la même pièce n'est pas automatiquement une aggravation ; correspondances ambiguës → revue. |
| BR-05 | Réparation vérifiée ou remplacement réinitialise la référence de la pièce ; paiement seul ne prouve pas réparation. |
| BR-06 | Une instance physique par inspection, plusieurs observations ; pas de somme naïve de surfaces ni de double comptage. |
| BR-07 | Une différence de lumière, angle ou échelle n'est pas une évolution ; traiter l'incertitude explicitement. |
| BR-08 | Alerte ≠ fraude ; cohérence du scénario ≠ preuve de causalité ; NEW signifie depuis la référence. |
| BR-09 | Originaux immuables ; dérivés et métadonnées avec provenance ; hash identique ne prouve pas la date de prise. |
| BR-10 | Aucun paiement, rejet, décision de couverture, sécurité routière ou responsabilité par le MVP. |
| BR-11 | Métadonnées absentes/modifiables : indicateur de disponibilité, non verdict ; incohérence datée à investiguer. |
| BR-12 | Dégâts cachés et régions hors périmètre : non évaluables ; pas de conclusion de réparabilité à partir de la seule gravité visuelle. |
| BR-13 | Une alerte bloquante, un score externe requis indisponible, une identité inconnue ou un statut matériel indéterminé interdisent la prévalidation. |
| BR-14 | Les corrections humaines sont versionnées, motivées et liées aux preuves ; aucun écrasement de l'historique. |

| BR-15 | Qualité insuffisante pour une tâche ne signifie pas rejet global ; dérivé non destructif, réévaluation et recapture en dernier recours. |
| BR-16 | Rappel prioritaire uniquement pour la perception ; appariement, aggravation et triage restent prudents ; indice global ne compense pas un verrou. |
| BR-17 | Recherche inter-dossiers limitée au corpus autorisé ; rapprochement d'indemnisation candidat n'est ni réparation ni fraude. |
| BR-18 | Référentiels, preuves, seuils et versions explicites ; criticité et gravité visuelle ne certifient pas la sécurité. |
| BR-19 | Analyse actuelle possible sans historique ; aucune attribution temporelle affirmative sans référence suffisante. |
| BR-20 | Correction humaine ≠ annotation validée ; aucune auto-promotion ou fuite de vérité terrain ; décision d'approbation traçable. |
| BR-21 | Original et dérivés à accès contrôlé ; anonymiser copies de partage/formation lorsque l'identité n'est pas requise. |
| BR-22 | Contrat facultatif pour expertise physique ; instruction, garanties, responsabilité et indemnisation restent au SI/personnel autorisé. |

**Ordre des règles (par dommage/région) :** vérifier BR-01/02/07 ; puis référence post-réparation si pertinente ; puis appariement ; enfin classification. Les statuts région et alertes sont séparés.

| Situation | Résultat attendu |
|---|---|
| Même dommage, augmentation robuste ou gravité empirée | AGGRAVATED |
| Même dommage, variation compatible avec stabilité | PREEXISTING_STABLE |
| Même dommage, diminution robuste | IMPROVED_OBSERVED |
| Dommage actuel distinct, absence antérieure suffisamment établie | NEW |
| Ancien dommage non retrouvé, visibilité et sensibilité suffisantes, réparation non prouvée | DISAPPEARANCE_OBSERVED |
| Réparation documentée et état cohérent | REPAIRED pour l'ancien état ; état actuel comparé à la nouvelle référence |
| Historique absent, identité inconnue, zone non comparable, mesure à la frontière, association ambiguë | INDETERMINATE |
| Aucun dommage observé sur région bien inspectée aux deux dates | NO_VISIBLE_DAMAGE (statut de région uniquement) |
| Identité contradictoire | INDETERMINATE + IDENTITY_MISMATCH (alerte distincte) |
| Photo identique réutilisée entre événements | DUPLICATE_EVIDENCE (alerte) ; ne pas établir l'évolution sur cette preuve seule |

**Mesure :** comparer une étendue normalisée dans un repère réellement comparable, ou une échelle de gravité avec critères explicites ; pas de différence brute de pixels. Pour une variation estimée Δ, intervalle [Δmin, Δmax] et tolérance τ > 0 : aggravation d'étendue si Δmin > τ ; amélioration si Δmax < −τ ; stabilité si intervalle entièrement dans [−τ, τ] et gravité stable ; sinon indéterminé sauf autre preuve robuste. Les seuils sont expérimentaux ; documenter les conflits de gravité/étendue, demander revue s'ils ne sont pas résolus.

## 5. Table de décision dossier (priorité décroissante)

| Condition | Recommandation | Motif |
|---|---|---|
| Identité contradictoire, réutilisation inter-événements significative, alerte bloquante ou score métier élevé selon politique | HUMAN_REVIEW | Investigation / preuve contradictoire |
| Qualité/couverture actuelle manquante et récupérable sans altérer la chronologie ; pas de blocage précédent | RECAPTURE | Vues supplémentaires précises |
| Historique essentiel inaccessible, identité inconnue, temporalité incertaine, résultat matériel indéterminé, erreur non récupérable, scénario matériel inconnu/incohérent, risque externe indisponible/invalide ou confiance insuffisante | HUMAN_REVIEW | Preuve / interprétation insuffisante |
| Tous verrous passés, cas simple défini par politique, risque faible et preuves suffisantes | PREVALIDATION_ELIGIBLE | Transmission de constats au SI pour traitement autorisé |
| Autre cas | HUMAN_REVIEW | Par défaut conservateur |

Le MVP utilise une politique illustrative versionnée, non les seuils GAM (inconnus) : ensemble de cas simples limité aux dommages extérieurs supportés, sans aggravation matérielle ou réparation litigieuse, sans alerte bloquante et avec toutes preuves requises. Une aggravation détectée est transmise à l'expert dans cette politique initiale. Les seuils ne sont pas des probabilités de fraude ; ne pas moyenner naïvement les scores. Une recapture ne reconstitue pas l'historique.

## 6. États et rapport

États d'exécution distincts des recommandations : RECEIVED → VALIDATED → PROCESSING → COMPLETED/PARTIAL/FAILED. Nouveau lot ou reprise → nouvelle exécution ou reprise idempotente. Recommandation : PREVALIDATION_ELIGIBLE / HUMAN_REVIEW / RECAPTURE. Revue : PENDING / CONFIRMED / CORRECTED. Le rapport conserve les preuves originales, le périmètre inspecté, les dommages par inspection, les liens temporels, les incertitudes, les alertes, la politique, la recommandation et les versions ; il n'est pas une expertise certifiée.

**Cycle de modèle (hors workflow sinistre) :** CANDIDATE → APPROVED / REJECTED ; APPROVED → RETIRED lors d’une promotion ou rollback. Le résultat d’inférence conserve la version utilisée ; un modèle non approuvé ne remplace jamais le modèle actif.
