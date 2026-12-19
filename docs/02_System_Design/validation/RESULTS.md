# Design artifact checks

Executed on 11/12/2026 in the creation environment.

```text
Baseline IDs covered: {'FR': 37, 'NFR': 18, 'BR': 22, 'UC': 16, 'AC': 65, 'CR': 40}
Schema + example + unknown field rejection: assessment_report.schema.json
Schema + example + unknown field rejection: claim_snapshot.schema.json
Schema + example + unknown field rejection: dataset_manifest.schema.json
Schema + example + unknown field rejection: model_release.schema.json
Schema + example + unknown field rejection: review.schema.json
Schema + example + unknown field rejection: stage_result.schema.json
Diagram XML + edge references + SVG: C4_Container.drawio
Diagram XML + edge references + SVG: C4_Context.drawio
Diagram XML + edge references + SVG: Component.drawio
Diagram XML + edge references + SVG: Domain_Model.drawio
Diagram XML + edge references + SVG: Persistence.drawio
Diagram XML + edge references + SVG: Sequence.drawio
Diagram XML + edge references + SVG: Training.drawio
Diagram XML + edge references + SVG: Workflow.drawio
SQLite DDL, integrity, candidate activation guard, active model guard: PASS
Markdown relative links: PASS
Design artifact validation: PASS (no application or ML performance tests run)
```

The checks validate references/structure and example schema conformance; not semantics of every case or runtime behavior. SVG previews produced with Graphviz; Draw.io XML checked for IDs/endpoints, not opened in the actual diagrams.net UI. No ML training, inference, benchmarks or application acceptance tests have been executed. The SQLite smoke test is in-memory only; concurrency/lease, crash recovery and role security remain implementation tests.
