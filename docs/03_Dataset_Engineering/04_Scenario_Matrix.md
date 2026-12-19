# 3.3 — Scenario matrix (independent test intent)

Each row represents a scenario family, not one generated file. Instantiate normal controls and paired counterexamples; vary color/device/template independently. Expected result assumes sufficient evidence except where stated. AC references indicate relevant fixture coverage, not full acceptance-test execution.

| ID | Scenario | Expected assessment | Baseline AC |
|---|---|---|---|
| SC-01 | Clean vehicle, same region visible at T0/T2 | NO_VISIBLE_DAMAGE; no fictitious instance | 38 |
| SC-02 | New distinct scratch after adequate clean reference | NEW; causality unknown | 04,16 |
| SC-03 | Same old damage unchanged | PREEXISTING_STABLE | 03 |
| SC-04 | Same damage grows beyond uncertainty/tolerance | AGGRAVATED; review | 01,41 |
| SC-05 | Same extent but verified crack becomes breakage | AGGRAVATED by nature | 40,44 |
| SC-06 | Smaller same damage, no repair proof | IMPROVED_OBSERVED | 20 |
| SC-07 | Old damage gone, adequate current visibility | DISAPPEARANCE_OBSERVED | 20 |
| SC-08 | Verified repair, coherent post-repair reference, later damage | REPAIRED old track; NEW later if adequate proof | 05 |
| SC-09 | Compensation without repair evidence | No REPAIRED; link old damage; uncertain if necessary | 21,48 |
| SC-10 | No historical lot, current damage visible | INDETERMINATE; preserve current findings | 02,60,65 |
| SC-11 | Missing historical region or class sensitivity | INDETERMINATE, not NEW | 02,27,38 |
| SC-12 | Two separate damages same part | Distinct tracks and evolution | 17 |
| SC-13 | Overlap/merge/split with ambiguous matching | INDETERMINATE; candidate links | 23 |
| SC-14 | Extent delta interval crosses threshold | INDETERMINATE | 19 |
| SC-15 | One physical damage observed in 3 views | One consolidated state, 3 evidence refs | 07,51 |
| SC-16 | Incompatible views / failed alignment | INDETERMINATE | 18,45 |
| SC-17 | Illumination/reflection mimics damage growth | No false aggravation; abstain if unreliable | 18,42,45 |
| SC-18 | Contradictory same-region views vs simple occlusion control | Material contradiction alert only when supported | 47 |
| SC-19 | Different VIN/plate or actual substituted vehicle | IDENTITY_MISMATCH, block affirmative comparison, review | 06 |
| SC-20 | Same make/model/color, unverifiable identity | UNKNOWN; review | 22,50 |
| SC-21 | Exact same photo across separate events | DUPLICATE_EVIDENCE, candidate alert | 08 |
| SC-22 | Similar cross-event image vs legitimate within-lot views | Candidate similarity alert only across relevant events | 39 |
| SC-23 | Reuse in authorized other claim; inaccessible claim control | Alert only within authorization; no disclosure | 46 |
| SC-24 | Missing EXIF / conflicting date / reference after event | Unknown or chronology alert; exclude invalid reference | 09,37 |
| SC-25 | Declared rear impact vs front-only evidence; no scenario control | Candidate inconsistency / UNKNOWN, not fraud | 24 |
| SC-26 | Blur/night partially recoverable; rain, glare, occlusion | Local usability; valid observations preserved | 14,42 |
| SC-27 | Current lot unusable, recapture available | RECAPTURE absent blocker; targeted views | 10,26 |
| SC-28 | One corrupt photo among valid | PARTIAL; keep valid evidence | 15 |
| SC-29 | Thin/rare scratch, crack, breakage; cosmetic artefact negatives | Per-class/size recall/precision; no unsupported class claim | 16,43,57,62 |
| SC-30 | Same extent, different nature/zone criticality | Severity/criticality distinct; no safety conclusion | 44 |
| SC-31 | High external risk with high visual confidence; missing risk control | HUMAN_REVIEW; separate scores | 11,25,50 |
| SC-32 | All mandatory evidence reliable, low risk, stable/simple | PREVALIDATION_ELIGIBLE only if policy gates satisfied | 25 |
| SC-33 | Missing contract, historical PV/CSV malformed and operation recommended | Partial result; unknown fields; not proof of completed repair | 49,53,60 |
| SC-34 | Realistic synthetic negative and manipulation fixture | Only candidate alert if validated detector; otherwise NOT_SUPPORTED | 29 |
| SC-35 | Multi-zone findings, missing coverage, part map and comparison | Traceable report, unknown explicitly shown | 12,51,65 |
| SC-36 | Independent template/color/device/weather stress | Stratified metrics and abstention | 34,62,63 |
| HD-01 | Cosmetic scratch, adequate view | NONE_SPECIFIC, not clearance | EXT-HD-01,07 |
| HD-02 | Minor exterior, actual simulated concealed defect | May miss; no assertion of absence; inspect if other signs warrant | EXT-HD-03,07 |
| HD-03 | Significant frontal deformation with cooling/structure candidates | Potential groups, inspect, actual severity null | EXT-HD-01–05 |
| HD-04 | Lateral intrusion signs | Side structural/restraint candidates; review | EXT-HD-01–05 |
| HD-05 | Rear deformation | Rear component candidates; targeted inspection | EXT-HD-01–05 |
| HD-06 | Wheel impact, suspected steering/suspension | Safety-related human review | EXT-HD-01–05 |
| HD-07 | Multiple zones, same component referenced twice | Deduplicate with all evidence; review as required | EXT-HD-02,03,05 |
| HD-08 | Poor visibility or wrong/unknown identity | UNKNOWN, no low-risk assertion | EXT-HD-03,07 |
| HD-09 | Old severe damage, unknown repair | Inspection indication if relevant; no new-event attribution | EXT-HD-01,03,07 |
| HD-10 | Severe exterior, simulated internal component intact | Potential alert still reasonable; expert can dismiss | EXT-HD-03,06 |
| HD-11 | Missing vehicle topology / absent component | Generic zone or unknown; absent component excluded | EXT-HD-02,03 |
| HD-12 | Independent inspection confirms, dismisses or is inconclusive | Separate validated review record; preserve prior alert and evidence | EXT-HD-06 |

Infrastructure and workflow-only acceptance coverage (not claims generator obligations): AC-13,26,30–33,35–36,52,54–56,58–59,61,64. SC families and generator validation may contribute to these, but full software tests are required. No hidden damage rules or trained detector are validated by this matrix alone.
