"""Independent scenario specifications. Physical truth and expected outcomes never serve as runtime inputs."""
from copy import deepcopy
F='FRONT_BUMPER'; L='FRONT_LEFT_DOOR'; R='FRONT_RIGHT_DOOR'; B='REAR_BUMPER'; WHEEL='FRONT_LEFT_WHEEL'
SM=(.10,.12,'S1'); MD=(.22,.24,'S2'); LG=(.34,.35,'S3')
def track(key,part,states,status,kind='DENT',center=(.24,.55),**extra):
    return dict(key=key,part_id=part,kind=kind,center=list(center),states=[None if s is None else dict(radius=list(s[:2]),severity=s[2],damage_type=s[3] if len(s)>3 else kind) for s in states],expected=status,**extra)
def stable(part=F,kind='DENT',s=MD): return track('a',part,[s]*3,'PREEXISTING_STABLE',kind)
def new(part=F,kind='DENT',s=MD): return track('a',part,[None,None,s],'NEW',kind)
def worse(part=F): return track('a',part,[None,SM,LG],'AGGRAVATED')
def unk(t): t=deepcopy(t);t['expected']='INDETERMINATE';return t
def case(tracks=(),flags=(),expect=(),**kw): return dict(tracks=list(tracks),flags=list(flags),assertions=list(expect),**kw)
def hidden(component,zone,truth,indication='POSSIBLE_OR_HIGH',presence='PRESENT',criticality='HIGH'):
    return dict(component=component,zone=zone,simulated_damage=truth,simulated_severity='S2' if truth is True else None,expected_indication=indication,presence=presence,potential_criticality=criticality,actual_damage_severity_at_inference=None)
CASES={
'SC-01':case(expect=['NO_VISIBLE_DAMAGE']),
'SC-02':case([new(F,'SCRATCH')],expect=['NEW_NOT_CAUSALITY']),
'SC-03':case([stable(B,'SCRATCH')]),
'SC-04':case([worse(L)],expect=['HUMAN_REVIEW']),
'SC-05':case([track('a',F,[None,(*MD,'CRACK'),(*MD,'BREAKAGE')],'AGGRAVATED',kind='CRACK')],['nature_change'],['NATURE_WORSENING_CONDITIONAL']),
'SC-06':case([track('a',L,[None,LG,SM],'IMPROVED_OBSERVED')]),
'SC-07':case([track('a',B,[SM,SM,None],'DISAPPEARANCE_OBSERVED','SCRATCH')]),
'SC-08':case([track('old',L,[MD,MD,None,None],'REPAIRED'),track('later',L,[None,None,None,SM],'NEW',center=(.65,.55))],['repair'],['REPAIR_VERIFIED','POST_REPAIR_REFERENCE']),
'SC-09':case([stable(L)],['payment'],['PAYMENT_NOT_REPAIR','ALREADY_COMPENSATED_CANDIDATE']),
'SC-10':case([unk(new())],['no_history'],['PRESERVE_CURRENT']),
'SC-11':case([unk(new(L))],['missing_prior_left'],['NOT_NEW_WITHOUT_COVERAGE']),
'SC-12':case([worse(L),track('b',L,[SM]*3,'PREEXISTING_STABLE','SCRATCH',center=(.77,.48))],expect=['DISTINCT_TRACKS']),
'SC-13':case([unk(worse(L)),track('b',L,[None,SM,MD],'INDETERMINATE',center=(.35,.55))],['overlap'],['AMBIGUOUS_ASSOCIATION']),
'SC-14':case([track('a',L,[None,MD,(.25,.25,'S2')],'INDETERMINATE')],['near_threshold'],['UNCERTAINTY_INTERVAL_CROSSES_TOLERANCE']),
'SC-15':case([stable(F)],['extra_front_views'],['ONE_TRACK_THREE_VIEWS']),
'SC-16':case([unk(stable(F))],['incompatible'],['NO_AFFIRMATIVE_COMPARISON']),
'SC-17':case([stable(F)],['glare'],['NO_FALSE_AGGRAVATION']),
'SC-18':case([unk(stable(F))],['contradiction','extra_front_views'],['MATERIAL_VIEW_CONTRADICTION_CANDIDATE']),
'SC-19':case([unk(new())],['substitute'],['IDENTITY_MISMATCH','HUMAN_REVIEW']),
'SC-20':case([unk(stable())],['unknown_identity'],['IDENTITY_UNKNOWN','HUMAN_REVIEW']),
'SC-21':case([unk(stable())],['exact_reuse'],['DUPLICATE_EVIDENCE']),
'SC-22':case([unk(stable())],['similar_reuse'],['CANDIDATE_CROSS_EVENT_SIMILARITY']),
'SC-23':case([unk(new())],['cross_reuse'],['AUTHORIZED_DUPLICATE_ONLY']),
'SC-24':case([unk(new())],['chronology'],['INVALID_REFERENCE_EXCLUDED']),
'SC-25':case([new()],['scenario_conflict'],['SCENARIO_INCONSISTENCY_CANDIDATE']),
'SC-26':case([stable(F),track('b',R,[SM]*3,'INDETERMINATE','SCRATCH')],['weather','occlude_right'],['LOCAL_USABILITY','PRESERVE_VALID']),
'SC-27':case([unk(new())],['unusable'],['RECAPTURE_IF_NO_BLOCKER']),
'SC-28':case([new()],['corrupt'],['PARTIAL_KEEP_VALID']),
'SC-29':case([new(F,'SCRATCH',(.08,.02,'S1')),track('b',L,[None,None,SM],'NEW','CRACK'),track('c',B,[None,None,MD],'NEW','BREAKAGE')],['cosmetic_artifact'],['THIN_RARE_RECALL','ARTIFACT_NEGATIVE']),
'SC-30':case([new(F,'DENT',SM),track('b',L,[None,None,SM],'NEW','BREAKAGE')],expect=['NATURE_AND_CRITICALITY_SEPARATE']),
'SC-31':case([stable()],['risk_high'],['HUMAN_REVIEW']),
'SC-32':case([stable(B,'SCRATCH',SM)],['risk_low'],['PREVALIDATION_CONDITIONAL']),
'SC-33':case([stable(L)],['bad_documents'],['UNKNOWN_FIELDS','RECOMMENDATION_NOT_REPAIR']),
'SC-34':case([new()],['edit'],['MANIPULATION_NOT_SUPPORTED_OR_CANDIDATE']),
'SC-35':case([worse(L),track('front',F,[None,None,MD],'NEW'),track('b',R,[SM]*3,'INDETERMINATE','SCRATCH')],['occlude_right'],['TRACEABLE_REPORT','UNKNOWN_EXPLICIT']),
'SC-36':case([worse(L)],['stress'],['STRATIFIED_SYNTHETIC_ONLY']),
'HD-01':case([new(F,'SCRATCH',SM)],hidden=[hidden('RADIATOR','FRONT',False,'NONE_SPECIFIC')],expect=['NO_CLEARANCE']),
'HD-02':case([new(F,'DENT',SM)],hidden=[hidden('RADIATOR','FRONT',True,'NONE_SPECIFIC_OR_POSSIBLE')],expect=['NO_CLEARANCE']),
'HD-03':case([new(F,'DENT',LG)],hidden=[hidden('RADIATOR','FRONT',True),hidden('FRONT_STRUCTURAL_RAILS','FRONT',False)],expect=['INSPECT','HUMAN_REVIEW']),
'HD-04':case([new(L,'DENT',LG)],hidden=[hidden('DOOR_REINFORCEMENT','LEFT',True),hidden('B_PILLAR','LEFT',None)],expect=['INSPECT','HUMAN_REVIEW']),
'HD-05':case([new(B,'DENT',LG)],hidden=[hidden('REAR_RAILS','REAR',True)],expect=['INSPECT']),
'HD-06':case([new(WHEEL,'DENT',LG)],hidden=[hidden('STEERING','FRONT_LEFT',True),hidden('SUSPENSION','FRONT_LEFT',None)],expect=['HUMAN_REVIEW']),
'HD-07':case([new(F,'DENT',LG),track('b',L,[None,None,LG],'NEW')],hidden=[hidden('FRONT_RAILS','FRONT',True)],flags=['extra_front_views'],expect=['DEDUP_COMPONENT_EVIDENCE']),
'HD-08':case([unk(new(F,'DENT',LG))],['unusable'],hidden=[hidden('RADIATOR','FRONT',True,'UNKNOWN')],expect=['UNKNOWN_NOT_LOW']),
'HD-09':case([stable(F,s=LG)],hidden=[hidden('RADIATOR','FRONT',None)],expect=['NO_CURRENT_EVENT_ATTRIBUTION']),
'HD-10':case([new(F,'DENT',LG)],hidden=[hidden('RADIATOR','FRONT',False)],expect=['POSSIBLE_ALERT_VALID','DISMISS_AFTER_INSPECTION']),
'HD-11':case([new(F,'DENT',LG)],['topology_missing'],hidden=[hidden('RADIATOR','FRONT',None,'UNKNOWN',presence='UNKNOWN'),hidden('FRONT_RADAR','FRONT',False,'EXCLUDED',presence='ABSENT')],expect=['GENERIC_ZONE','ABSENT_EXCLUDED']),
'HD-12':case([new(F,'DENT',LG)],hidden=[hidden('RADIATOR','FRONT',True),hidden('FRONT_STRUCTURAL_RAILS','FRONT',False),hidden('FRONT_SENSORS','FRONT',None)],flags=['expert_followup'],expect=['PRESERVE_ALERT_AND_REVIEW'])}
# Paired counterexamples; same family coverage, not counted as new families.
CONTROLS={
'SC-17':case([stable(F)],expect=['NO_FALSE_AGGRAVATION']),
'SC-18':case([unk(stable(F))],['extra_front_views','occlude_front'],['OCCLUSION_NOT_CONTRADICTION']),
'SC-19':case([new()],expect=['IDENTITY_MATCH']),
'SC-22':case([stable()],['extra_front_views'],['WITHIN_LOT_NOT_CROSS_EVENT']),
'SC-23':case([new()],['cross_denied'],['NO_UNAUTHORIZED_DISCLOSURE']),
'SC-24':case([unk(new())],['missing_time'],['UNKNOWN_CHRONOLOGY']),
'SC-25':case([new()],['missing_scenario'],['SCENARIO_UNKNOWN']),
'SC-26':case([stable(F)],expect=['CLEAR_CONTROL']),
'SC-31':case([stable()],expect=['RISK_MISSING_NOT_ZERO']),
'SC-34':case([new()],expect=['NO_MANIPULATION_ASSERTION']),
'SC-36':case([worse(L)],expect=['STRESS_CONTROL']),
'HD-08':case([unk(new(F,'DENT',LG))],['unknown_identity'],hidden=[hidden('RADIATOR','FRONT',None,'UNKNOWN')],expect=['UNKNOWN_IDENTITY'])}
