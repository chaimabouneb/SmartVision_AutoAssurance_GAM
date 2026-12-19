# Phase 3B.1–3B.2 — External dataset registry and acquisition decision

Reviewed 2026-12-12. Additive to baseline v0.2 and Phase 2. No images acquired in this delivery; the execution environment could not resolve the download host. Counts below are publisher-reported, not measured. Download only from publisher or its authorized distribution. No mirror bypass. Do not put data or permissions in Git.

| ID | Domain / task | Published size | Native labels | Access decision |
|---|---|---:|---|---|
| hitl | Real candidate; parts/damages | 1812 (998 part, 814 damage); 24851 polygons | separate part/damage polygons; anticipated Supervisely-style layout, verify archive | P0: CC0 1.0 declared; verify actual image provenance/rights |
| syndcar | Synthetic perception; parts/damages | 245 | YOLO damage boxes (4 classes), parts polygons (28 classes) | P0: CC BY 4.0, attribution; keep separate from real-domain evaluation |
| cardd | Real candidate; damage | 4000, >9000 instances | COCO boxes/masks; 6 classes | P0 request: written prior consent, clarify insurer prototype and commercial testing/redistribution |
| cddm | Multi-view | 4414 close/distant pairs | native JSON; 9 components × 3 damage types | P1 request: license form; clarify released partitions, training availability, privacy masking. Do not assume longitudinal change |
| veri | Vehicle Re-ID, surveillance | >50000 images, 776 identities | identity/attributes, camera context | P2: noncommercial research on request; not for GAM deployment without separate approval; no raw plates needed |

## Official sources / access

- Humans in the Loop: https://humansintheloop.org/resources/datasets/car-parts-and-car-damages-dataset/ (form); publisher-named Kaggle listing https://www.kaggle.com/datasets/humansintheloop/car-parts-and-car-damages (listing found but contents unavailable in browser). Verify publisher and version before use. Official CLI https://github.com/Kaggle/kaggle-cli .
- Loureiro et al., SYNDCAR v1 (2025), https://data.mendeley.com/datasets/hzpj48krdt/1 ; DOI 10.17632/hzpj48krdt.1. Use Download All, or download the supplied ZIP directly on the Files tab. CC BY attribution: preserve title, author list, DOI, version, license https://creativecommons.org/licenses/by/4.0/ and modification log. The publisher describes this as synthetic despite use of five capture devices; do not count as real accident imagery without confirmation.
- Wang et al., CarDD (2023), https://cardd-ustc.github.io/ ; DOI 10.1109/TITS.2023.3258480. Form https://cardd-ustc.github.io/docs/CarDD_license.pdf ; contact wangxk0624@mail.ustc.edu.cn. Prior consent for research, separate commercial permission, no unauthorized transfer. Ask about derived weights, team use, demos and later deployment; do not assume image rights are transferable.
- Peng et al., CDDM (2025), https://github.com/SCUT-CCNL/CDDM ; DOI 10.1109/TITS.2025.3542174. Form in official repository. README describes sensitive information masking for publicly released val/test but not original training set. Confirm available partitions. No claim of verified physical severity labels: scratches/dents/cracks are types.
- Liu et al., VeRi/PROVID, https://vehiclereid.github.io/VeRi/ . Publisher requests full name/affiliation for noncommercial use; plate strings no longer intended for distribution. Defer until need and permissions established; surveillance-to-claim domain gap.

## Training release gate (not yet passed)

Record license/version, rights holder, permitted purposes and sharing, source URL, date, raw archive SHA256, file manifest, permission reference (restricted), provenance and privacy review. Data is quarantined at intake. CLI acknowledgement is not legal verification. Review source terms for derived models and insurer demo. No personal data or identifiers in Git, and do not share original archives with third parties without permission. Verify license and image provenance even with CC0/CC BY. Remove GPS and mask faces/plates on derived perception copies only, retaining task-specific controlled data when separately authorized. Do not apply transformations that remove evidence from runtime originals.

## Provisional taxonomy mapping (not a conversion yet)

Frozen report enum: SCRATCH/DENT/CRACK/BREAKAGE/OTHER/UNKNOWN. Preserve raw class, task, source, native annotation and mapping version. CarDD dent/scratch/crack -> DENT/SCRATCH/CRACK; lamp broken/glass shatter -> BREAKAGE with raw subtype; tire flat -> OTHER, review. HITL dent/scratch/cracked -> DENT/SCRATCH/CRACK; broken part -> BREAKAGE; flaking/paint chip/missing part/corrosion -> OTHER pending expert review. SYNDCAR scratches/cracks -> SCRATCH/CRACK; broken glass/lights -> BREAKAGE. Do not silently map front door to left front door when side unknown, or generic panel to bumper. Preserve ambiguous part labels and resolve only when supported. No inferred severity from class alone, no physical area from projected pixels, no hidden damage labels inferred from exterior. Do not treat HITL parts-only photos as negative damage examples. Bounding boxes from SYNDCAR are not damage masks. Do not combine labels with different task completeness into a single exhaustive annotation file.

## Next steps after acquisition

Run intake and native audit, inspect real source layout and reports, manually inspect stratified image/overlay samples, assess class/size/part/view distribution and label completeness. Compare gaps against baseline. Identify vehicle, scene, paired view, source-image lineage and duplicates across datasets before any split. Preserve published test groups where possible; no leakage, no synthetic regression in training. Use similarity review beyond exact hashes, privacy review and annotation corrections before train-ready export. Near duplicate detection and grouping are pending. Actual metrics cannot be computed before real imports.

## Scraping plan (Phase 3B.5; not executed)

Only after gap analysis. Prefer Wikimedia Commons API for candidate metadata, not uncontrolled Google Images scraping. Review asset-level license, provenance, author, URL, required attribution and permitted use; respect service policies, rate limits, robots where applicable. Documentation: https://www.mediawiki.org/wiki/API:Imageinfo and https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/en . Search for genuinely missing classes, clean vehicles, adverse acquisition and authorized before/after series; don't assume two photographs show the same vehicle or known chronology. Keep unreviewed candidates outside training; manual labeling and independent groups required. No fabricated severity, repair, fraud or hidden damage labels.
