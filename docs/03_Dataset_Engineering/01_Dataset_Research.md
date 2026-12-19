# 3.1 — Dataset research and selection

Desk research, 12 December 2026. Candidate sources only; no external data downloaded, licensed or trained on. Compare purpose, annotations, access and longitudinal suitability.

| Source | Published characteristics | Intended role / limitation | Access decision |
|---|---|---|---|
| [CarDD](https://cardd-ustc.github.io/) (Wang et al., 2023, DOI 10.1109/TITS.2023.3258480) | 4,000 real images, >9,000 instances, six damage categories | Real perception; not complete vehicle histories; taxonomy mapping required | Licensing form required; verify commercial/derivative/model use and rights before download |
| [SYNDCAR](https://data.mendeley.com/datasets/hzpj48krdt/1) (2025, DOI 10.17632/hzpj48krdt.1) | 245 images, four damage classes, 28 parts; YOLO boxes for damage, polygons for parts; five devices | Joint part/damage perception; no dent class in published labels; verify physical template lineage | Repository states CC BY 4.0; attribution and asset rights review |
| [Humans in the Loop](https://humansintheloop.org/resources/datasets/car-parts-and-car-damages-dataset/) | 1,812 images (998 parts, 814 damages); polygons; eight damage categories | Practical candidate for part and damage models; parts/damage subsets not assumed jointly annotated | Publisher states CC0; access form and underlying provenance review |
| [VeRi-776](https://vehiclereid.github.io/VeRi/) | >50,000 images, 776 vehicles, 20 surveillance cameras | Re-identification research; domain differs from insurance closeups; no claim histories | Review terms, privacy, plates and access before use |
| [CDDM / MVA-CDD](https://ieeexplore.ieee.org/abstract/document/10904063) | Multi-view dataset and alignment/fusion method | Research reference for multi-view association; not verified longitudinal | Access/licensing and actual annotations not verified; nonblocking |

No reviewed source is established to contain the complete vehicle histories, repairs, compensation, hidden damage verification and controlled counterfactuals needed here. Build those independently. Never fabricate longitudinal pairs by pairing unrelated real photos.

## Generation tools

- [OpenCV](https://docs.opencv.org/): image transforms, masks, compositing and local alignment; [Albumentations](https://albumentations.ai/docs/2-core-concepts/targets/): synchronized image and annotation augmentation; pin version and check library licensing (do not assume all distributions have identical terms).
- [BlenderProc](https://www.dlr.de/en/rm/research/publications-and-downloads/software/blenderproc): RGB/depth/segmentation and controlled poses; useful when authorized 3D assets and hardware available. Not a crash-physics solver; deformation modeling must be supplied.
- [CARLA](https://carla.readthedocs.io/en/latest/ref_sensors/): driving and sensor simulation; not established to provide required physically accurate damage morphologies; defer for MVP.
- [GroupShuffleSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupShuffleSplit.html): group-level splits, not necessarily balanced by class. Build dependency groups first and audit counts.
- [I-CAR indirect damage](https://rts.i-car.com/crn-1406.html): supports risk/inspection rationale, not numerical hidden-damage probabilities.

## Decision

Two separate tracks: controlled 2D/2.5D renderer for repeatable longitudinal integration fixtures; authorized real or higher-fidelity images for perception research and transfer evaluation. A procedural drawing is not a photograph, and performance on drawings cannot be advertised as real-world detection accuracy. Start with original procedural assets, no external download blocker. Do not redistribute datasets or images without permissions. Record source URL, acquisition date, license, attribution, allowed uses, asset hashes, source/template grouping and review status. Do not mix test data into training or tune thresholds on test. Download candidates only after rights clearance; actual inspection and class mapping remain next implementation tasks.
