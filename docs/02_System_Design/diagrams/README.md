# Diagrammes de conception

Les fichiers `.drawio` sont éditables (diagrams.net ou extension VS Code). Chaque SVG est un aperçu de la même structure logique généré via Graphviz. Les flèches indiquent flux/interactions, pas forcément dépendances du code. Sequence est une vue dynamique numérotée (pas UML lifelines formelles). Component représente les modules du worker, avec interfaces externes. Les diagrammes sont des propositions, pas le SI réel de GAM.

- [C1 — contexte | SmartClaim Vision](C4_Context.drawio) · [aperçu SVG](C4_Context.svg)
- [C2 — conteneurs | un déploiement local](C4_Container.drawio) · [aperçu SVG](C4_Container.svg)
- [C3 — composants du worker et contrats](Component.drawio) · [aperçu SVG](Component.svg)
- [Domaine — relations logiques (cardinalités)](Domain_Model.drawio) · [aperçu SVG](Domain_Model.svg)
- [Runtime — sequence logique (numéros = ordre)](Sequence.drawio) · [aperçu SVG](Sequence.svg)
- [Activité — workflow métier, exceptions et routes](Workflow.drawio) · [aperçu SVG](Workflow.svg)
- [ML — training / validation / promotion](Training.drawio) · [aperçu SVG](Training.svg)
- [Persistence — physical entities and immutable payloads](Persistence.drawio) · [aperçu SVG](Persistence.svg)
