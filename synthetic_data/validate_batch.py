"""Validate evidence integrity and scenario prerequisites, not product predictions."""
import argparse,math,json
from collections import Counter,defaultdict
from pathlib import Path
from datetime import datetime
import numpy as np
from PIL import Image
from .generate import digest,bbox,count
from .validate import check,read,resolve,validate_schema,mask
from .batch import norm,LINEAGE,OW,OH
from .scenarios import CASES,CONTROLS,R

def validate(root,require_full=False):
    root=Path(root);m=read(root/'manifest.json');validate_schema(m,'dataset_manifest');stats=Counter();coverage=set();photos={};tracks={};hashes=defaultdict(set);samples=set();vehicles=set();claims=set();labels=[];snapshots={}
    for r in m['records']:
        sid=r['sample_id'];check(sid not in samples,'Duplicate sample');samples.add(sid);sp=resolve(root,r['serving_ref']);lp=resolve(root,r['label_private_ref']);check(sp.parent==root.resolve()/'serving' and lp.parent==root.resolve()/'labels_private','Partition error');check(digest(sp)==r['serving_digest'] and digest(lp)==r['label_digest'],'Record digest mismatch');s=read(sp);l=read(lp);validate_schema(s,'claim_snapshot');check(sid==l['sample_id'] and l['vehicle_id']==s['vehicle']['vehicle_id']==r['vehicle_group'],'Vehicle link');check(l['vehicle_id'] not in vehicles and s['claim_id'] not in claims,'Duplicate vehicle/claim');vehicles.add(l['vehicle_id']);claims.add(s['claim_id']);check(r['split']=='REGRESSION' and r['template_group']==l['source_lineage']==LINEAGE,'Shared renderer must stay regression only');f=l['family'];v=l['variant'];check(v in ('primary','control') and (f,v) not in coverage,'Duplicate/invalid case');coverage.add((f,v));spec=(CASES if v=='primary' else CONTROLS)[f];flags=set(l['flags']);check(flags==set(spec['flags']) and l['assertions']==spec['assertions'],'Scenario spec mismatch');labels.append(l);snapshots[sid]=s;stats['dossiers']+=1;stats['hidden_component_fixtures']+=len(l['hidden_damage_truth'])
        curr=set(s['current_inspection_ids']);ins={i['inspection_id']:i for i in s['inspections']};check(len(ins)==len(s['inspections']) and curr<=set(ins),'Inspection refs');local=set();event=datetime.fromisoformat(s['event']['start'])
        for iid,i in ins.items():
            check(i['expected_vehicle_id']==l['vehicle_id'] and (iid in curr)==(i['event_type']=='CURRENT_CLAIM'),'Inspection link');start=datetime.fromisoformat(i['capture']['start']);end=datetime.fromisoformat(i['capture']['end']);check(start<=end and (start>=event if iid in curr else end<event),'Lot chronology');stats['inspections']+=1
            for p in i['photos']:
                pid=p['photo_id'];check(pid not in photos,'Duplicate photo');photos[pid]=(p,l['vehicle_id'],iid);local.add(pid);h=p['blob_sha256'];hashes[h].add(r['split']);path=resolve(root,f'blobs/{h}.png');check(digest(path)==h,'Blob digest mismatch')
                with Image.open(path) as im:check(im.format=='PNG' and im.size==(p['width'],p['height'])==(OW,OH),'Image format/size');im.verify()
                if p['capture']['start'] is not None:
                    cap=datetime.fromisoformat(p['capture']['start']);ok=start<=cap<=end and cap<=datetime.fromisoformat(p['received_at']);check(ok or ('chronology' in flags and p['capture']['trust']=='UNTRUSTED') or ('exact_reuse' in flags and iid in curr),'Unexpected chronology')
                else:check('missing_time' in flags and p['capture']['trust']=='UNKNOWN','Unexpected missing time')
                stats['photos']+=1
        for rep in s['historical_reports']:resolve(root,rep['source_ref']);check(rep['inspection_id'] is None or rep['inspection_id'] in ins,'Report inspection link')
        for rec in s['repairs']+s['compensations']:
            for ref in rec['evidence_refs']:resolve(root,ref)
        check(len(l['physical_tracks'])==len(spec['tracks'])==len(l['expected_temporal']),'Missing track/oracle');stats['physical_tracks']+=len(l['physical_tracks'])
        for tr,e,ex in zip(l['physical_tracks'],l['expected_temporal'],spec['tracks']):
            tid=tr['track_id'];check(tid not in tracks and tr['part_id']==ex['part_id'],'Track link');tracks[tid]=(tr,l['vehicle_id']);check(len(tr['states'])==len(ex['states']) and len({st['inspection_id'] for st in tr['states']})==len(tr['states']),'Timeline length')
            for st,x in zip(tr['states'],ex['states']):
                check(st['exists']==(x is not None),'Existence mismatch');a=st['canonical_extent_fraction'];check((0<a<=1 and st['severity']==x['severity'] and st['damage_type']==x['damage_type']) if x else a is None,'Physical state mismatch')
            check(e['track_id']==tid and e['status']==ex['expected'],'Oracle mismatch');st={x['inspection_id']:x for x in tr['states']};a=st[e['reference_inspection_id']];b=st[e['current_inspection_id']];status=e['status'];stats['expected_'+status]+=1
            if status=='NEW':check(not a['exists'] and b['exists'],'NEW inconsistent')
            if status=='AGGRAVATED':check(a['exists'] and b['exists'] and (b['canonical_extent_fraction']>a['canonical_extent_fraction'] or a['damage_type']!=b['damage_type']),'Worsening inconsistent')
            if status=='PREEXISTING_STABLE':check(a['exists'] and b['exists'] and a['canonical_extent_fraction']==b['canonical_extent_fraction'] and a['damage_type']==b['damage_type'],'Stable inconsistent')
            if status=='IMPROVED_OBSERVED':check(a['exists'] and b['exists'] and b['canonical_extent_fraction']<a['canonical_extent_fraction'],'Improvement inconsistent')
            if status in ('REPAIRED','DISAPPEARANCE_OBSERVED'):check(a['exists'] and not b['exists'] and bool(s['repairs'])==(status=='REPAIRED'),'Disappearance/repair inconsistent')
        check(local=={im['photo_id'] for im in l['images']} and len(local)==len(l['images']),'Image annotation coverage');txt=sp.read_text(encoding='utf-8');check(not any(t['track_id'] in txt for t in l['physical_tracks']) and all(x not in txt for x in ['labels_private','masks_private','hidden_damage_truth','expected_temporal']),'Private leakage');check(l['hidden_damage_truth']==spec.get('hidden',[]) and all(x['actual_damage_severity_at_inference'] is None for x in l['hidden_damage_truth']),'Hidden truth inconsistent')
    for l in labels:
        s=snapshots[l['sample_id']];flags=set(l['flags']);curr=set(s['current_inspection_ids']);byid={im['photo_id']:im for im in l['images']}
        for im in l['images']:
            p,vid,iid=photos[im['photo_id']];check(im['inspection_id']==iid and im['blob_sha256']==p['blob_sha256'] and im['declared_view']==p['declared_view'],'Image linkage');src,sv,si=photos[im['source_photo_id']];check(im['source_inspection_id']==si,'Source inspection mismatch')
            if im['annotation_origin']=='REUSED_SOURCE':
                check(im['source_vehicle_id']==sv and im['source_photo_id']!=im['photo_id'],'Reuse provenance');check((src['blob_sha256']!=p['blob_sha256']) if 'similar_reuse' in flags else (src['blob_sha256']==p['blob_sha256']),'Reuse bytes mismatch');stats['reused_photo_records']+=1
            elif im['source_vehicle_id']!=vid:check('substitute' in flags and not im['instances'],'Wrong source identity')
            shape=(OH,OW);occ=mask(root,im['acquisition']['occlusion_mask_ref'],shape);parts={}
            for part in im['parts']:
                v=mask(root,part['visible_mask_ref'],shape);f=mask(root,part['projected_mask_ref'],shape);check(count(f)>0 and part['part_id'] not in parts,'Part mask missing');parts[part['part_id']]=(v,f);check(np.array_equal(v,np.where(occ>0,0,f)),'Part visibility mismatch');frac=count(v)/count(f);check(math.isclose(frac,part['visible_fraction']) and part['coverage']==('NOT_OBSERVED' if frac==0 else 'PARTIAL' if frac<.99 else 'OBSERVED'),'Coverage mismatch');stats['part_views']+=1;stats['unobserved_part_views']+=int(frac==0)
            seen=set()
            for a in im['instances']:
                tid=a['track_id'];check(tid not in seen and tid in tracks,'Unknown/duplicate instance');seen.add(tid);tr,tv=tracks[tid];check(tv==im['source_vehicle_id'] and tr['part_id']==a['part_id'],'Source track mismatch');st=next(x for x in tr['states'] if x['inspection_id']==si);check(st['exists'] and st['damage_type']==a['damage_type'] and st['severity']==a['severity'],'Instance physical mismatch');v=mask(root,a['visible_mask_ref'],shape);f=mask(root,a['projected_mask_ref'],shape);pv,pf=parts[a['part_id']];check(count(f)>0 and not np.any((f>0)&(pf==0)) and not np.any((v>0)&(pv==0)) and np.array_equal(v,np.where(occ>0,0,f)),'Damage outside part/visibility');b=bbox(v);check(b==a['bbox_xyxy_px'] and norm(b)==a['bbox_xyxy_norm'] and count(v)==a['visible_pixels'],'Box/area mismatch');check(a['visibility']==('OCCLUDED' if b is None else 'PARTIAL' if count(v)<count(f) else 'VISIBLE'),'Visibility mismatch');stats['instance_records']+=1;stats['occluded_instances']+=int(b is None)
            if im['annotation_origin']=='DIRECT' and im['source_vehicle_id']==vid:
                expected={t['track_id'] for t in l['physical_tracks'] if t['part_id'] in parts and any(st['inspection_id']==si and st['exists'] for st in t['states'])};check(seen==expected,'Missing projected instance')
        current=[im for im in l['images'] if im['inspection_id'] in curr];mockp=root/'integration_inputs'/f"{l['sample_id']}.json";mock=read(mockp) if mockp.exists() else {}
        if 'no_history' in flags:check(len(s['inspections'])==1 and s['source_availability']['history']=='MISSING','Missing history fixture')
        if 'missing_prior_left' in flags:check(all(p['declared_view']!='LEFT' for i in s['inspections'] if i['inspection_id'] not in curr for p in i['photos']),'Missing coverage fixture')
        if 'repair' in flags:check(s['repairs'][0]['verified'] and any(i['event_type']=='POST_REPAIR' for i in s['inspections']),'Missing repair fixture')
        if 'payment' in flags:check(s['compensations'] and not s['repairs'],'Payment repair confusion')
        if 'extra_front_views' in flags:check(sum(i['source_view']=='FRONT' for i in current)==3,'Multiview fixture missing')
        if 'contradiction' in flags:check(any(i['annotation_origin']=='CONTRADICTORY' and not i['instances'] for i in current),'Contradiction absent')
        if 'substitute' in flags:check(all(i['source_vehicle_id']!=l['vehicle_id'] for i in current),'Identity substitution absent')
        if flags.intersection({'exact_reuse','similar_reuse','cross_reuse','cross_denied'}):check(sum(i['annotation_origin']=='REUSED_SOURCE' for i in current)==1,'Reuse injection absent')
        if 'cross_reuse' in flags:check(len(mock['authorized_photo_index'])==1 and mock['authorized_photo_index'][0]['claim_id']!=s['claim_id'],'Authorized index absent')
        if 'cross_denied' in flags:check(mock['authorized_photo_index']==[],'Restricted index exposed')
        if 'unusable' in flags:check(all(all(p['coverage']=='NOT_OBSERVED' for p in i['parts']) for i in current),'Unusable lot still observed')
        if 'occlude_right' in flags:check(any(p['part_id']==R and p['coverage']=='NOT_OBSERVED' for i in current for p in i['parts']),'Occlusion absent')
        if 'risk_high' in flags or 'risk_low' in flags:check(s['external_risk']['score']==(90 if 'risk_high' in flags else 5),'Risk fixture missing')
        if 'near_threshold' in flags:
            z=l['integration_expectations'][0];check(z['uncertainty_interval'][0]<.05<z['uncertainty_interval'][1],'Threshold interval not crossing tolerance')
        if 'corrupt' in flags:
            fault=l['faults'][0];p=resolve(root,fault['raw_ref']);check(digest(p)==fault['sha256'] and fault['photo_id'] in byid,'Fault bytes/ref mismatch')
            try:
                with Image.open(p) as im:im.verify()
            except (OSError,SyntaxError,ValueError):pass
            else:raise ValueError('Fault unexpectedly valid')
            stats['isolated_corrupt_fixtures']+=1
        if 'bad_documents' in flags:check(resolve(root,mock['csv_import_ref']).is_file() and s['historical_reports'][0]['observations'][0]['performed_operation'] is None,'Malformed docs missing')
        if 'expert_followup' in flags:check({x['disposition'] for x in l['integration_expectations'][0]['findings']}=={'CONFIRMED','DISMISSED','INCONCLUSIVE'},'Expert findings incomplete')
    check(all(len(v)==1 for v in hashes.values()),'Cross split leakage');check(set(read(root/'splits/regression.json'))==samples,'Split manifest mismatch');check({p.stem for p in (root/'blobs').glob('*.png')}==set(hashes),'Orphan blobs');prov=read(root/'provenance_private.json');check(prov['files_sha256']=={p.relative_to(root).as_posix():digest(p) for p in root.rglob('*') if p.is_file() and p.name!='provenance_private.json'},'Inventory mismatch');stats['families']=len({x[0] for x in coverage});stats['controls']=sum(x[1]=='control' for x in coverage);stats['template_variants']=len({l['template_variant'] for l in labels});stats['independent_template_lineages']=1;stats['unique_blobs']=len(hashes)
    if require_full:check(coverage=={(f,'primary') for f in CASES}|{(f,'control') for f in CONTROLS},'Incomplete case coverage')
    return dict(stats)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('dataset',type=Path);p.add_argument('--require-full',action='store_true');a=p.parse_args();print(json.dumps(validate(a.dataset,a.require_full),indent=2,sort_keys=True))
