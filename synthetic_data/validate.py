"""Validate pilot structural/semantic integrity, not real-world model performance."""
import argparse,json,math
from pathlib import Path
from datetime import datetime
from collections import Counter,defaultdict
import numpy as np
from PIL import Image
from jsonschema import Draft202012Validator,FormatChecker
from .generate import digest,bbox,normbox,count

SCHEMAS=Path(__file__).parent/'contracts'

def check(ok,msg):
    if not ok: raise ValueError(msg)
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def resolve(root,ref):
    p=(root/ref).resolve(); check(p.is_relative_to(root.resolve()) and p.is_file(),f'Invalid ref {ref}'); return p
def validate_schema(data,name):
    s=read(SCHEMAS/f'{name}.schema.json');Draft202012Validator(s,format_checker=FormatChecker()).validate(data)
def mask(root,ref,shape):
    with Image.open(resolve(root,ref)) as im: a=np.array(im)
    check(a.shape==shape and set(np.unique(a)).issubset({0,255}),f'Invalid binary mask {ref}');return a

def validate(root):
    root=Path(root); m=read(root/'manifest.json'); validate_schema(m,'dataset_manifest'); stats=Counter(); split_groups=defaultdict(set); hashes=defaultdict(set); ids=set()
    check(len(m['records'])>0,'Empty manifest')
    for r in m['records']:
        sample=r['sample_id']; split=r['split'];check(sample not in ids,'Duplicate sample');ids.add(sample)
        for typ in ['vehicle_group','template_group']: split_groups[(typ,r[typ])].add(split)
        sp=resolve(root,r['serving_ref']); lp=resolve(root,r['label_private_ref']);check(sp.parent==root.resolve()/'serving' and lp.parent==root.resolve()/'labels_private','Invalid data partition');check(digest(sp)==r['serving_digest'] and digest(lp)==r['label_digest'],'Record digest mismatch')
        s=read(sp);l=read(lp);validate_schema(s,'claim_snapshot');check(l['sample_id']==sample and l['vehicle_id']==s['vehicle']['vehicle_id'],'Label reference mismatch')
        stats['dossiers']+=1;ins={};photos={}; event_start=datetime.fromisoformat(s['event']['start']);curr=set(s['current_inspection_ids'])
        for i in s['inspections']:
            iid=i['inspection_id'];check(iid not in ins,'Duplicate inspection');ins[iid]=i;stats['inspections']+=1
            check(i['expected_vehicle_id']==s['vehicle']['vehicle_id'],'Unexpected identity in normal pilot')
            check((i['event_type']=='CURRENT_CLAIM')==(iid in curr),'Current inspection mismatch')
            a=datetime.fromisoformat(i['capture']['start']);b=datetime.fromisoformat(i['capture']['end']);check(a<=b and (a>=event_start if iid in curr else b<event_start),'Bad inspection chronology')
            for p in i['photos']:
                pid=p['photo_id'];check(pid not in photos,'Duplicate photo ID');photos[pid]=(iid,p);stats['photos']+=1
                cap=datetime.fromisoformat(p['capture']['start']);check(a<=cap<=b and cap<=datetime.fromisoformat(p['received_at']),'Photo time outside lot')
                h=p['blob_sha256']; hashes[h].add(split);path=resolve(root,f'blobs/{h}.png');check(digest(path)==h,'Blob digest mismatch')
                with Image.open(path) as im: check(im.format=='PNG' and im.size==(p['width'],p['height']),'Image size/type mismatch');im.verify()
        check(curr.issubset(ins),'Missing current inspection')
        for rep in s['historical_reports']: resolve(root,rep['source_ref']);check(rep['inspection_id'] in ins,'Report inspection missing')
        for rec in s['repairs']+s['compensations']:
            for ref in rec['evidence_refs']: resolve(root,ref)
        # Private track/reference checks. Every physical track has an explicit state in all 3 inspections.
        tracks={t['track_id']:t for t in l['physical_tracks']};check(len(tracks)==len(l['physical_tracks']),'Duplicate track ID');stats['physical_tracks']+=len(tracks)
        states={}
        for tid,t in tracks.items():
            check({x['inspection_id'] for x in t['states']}==set(ins) and len(t['states'])==len(ins),'Incomplete physical timeline')
            for st in t['states']:
                states[(tid,st['inspection_id'])]=st;extent=st['canonical_extent_fraction'];check((extent is not None and 0<extent<=1) if st['exists'] else extent is None,'Invalid canonical area')
        seen=set(); observations=set()
        for im in l['images']:
            pid=im['photo_id'];check(pid in photos and pid not in seen,'Unknown or duplicate labeled image');seen.add(pid);iid,p=photos[pid]
            check(im['inspection_id']==iid and im['blob_sha256']==p['blob_sha256'] and im['view']==p['declared_view'] and (im['width'],im['height'])==(p['width'],p['height']),'Image label linkage')
            shape=(p['height'],p['width']);occ=mask(root,im['acquisition']['occlusion_mask_ref'],shape);parts={}
            for part in im['parts']:
                v=mask(root,part['visible_mask_ref'],shape);f=mask(root,part['projected_mask_ref'],shape);parts[part['part_id']]=(v,f);check(count(f)>0,'Missing projected part')
                check(np.array_equal(v,np.where(occ>0,0,f)),'Part visibility mask mismatch');ratio=count(v)/count(f);check(math.isclose(ratio,part['visible_fraction']),'Part visibility fraction mismatch');expected='NOT_OBSERVED' if ratio==0 else 'PARTIAL' if ratio<.99 else 'OBSERVED';check(part['coverage']==expected,'Bad coverage label')
                stats['part_views']+=1;stats['unobserved_part_views']+=int(ratio==0)
            for a in im['instances']:
                tid=a['track_id'];check(tid in tracks and a['part_id'] in parts and (pid,tid) not in observations,'Invalid instance identity');observations.add((pid,tid));tr=tracks[tid];st=states[(tid,iid)];check(st['exists'] and tr['part_id']==a['part_id'] and tr['damage_type']==a['damage_type'] and st['severity']==a['severity'],'Instance physical state mismatch')
                v=mask(root,a['visible_mask_ref'],shape);f=mask(root,a['projected_mask_ref'],shape);pv,pf=parts[a['part_id']];check(count(f)>0 and not np.any((f>0)&(pf==0)) and not np.any((v>0)&(pv==0)),'Damage outside part');check(np.array_equal(v,np.where(occ>0,0,f)),'Damage visibility mismatch')
                b=bbox(v);check(b==a['bbox_xyxy_px'] and normbox(b)==a['bbox_xyxy_norm'] and count(v)==a['visible_pixels'],'Box/area mismatch');expected='OCCLUDED' if b is None else 'PARTIAL' if count(v)<count(f) else 'VISIBLE';check(a['visibility']==expected,'Incorrect visibility');stats['instance_records']+=1;stats['visible_instances']+=int(b is not None);stats['occluded_instances']+=int(b is None)
            for tid,tr in tracks.items():
                if tr['part_id'] in parts and states[(tid,iid)]['exists']:check((pid,tid) in observations,'Missing projected instance')
        check(seen==set(photos),'Missing photo annotations')
        # Check oracle completeness and physical prerequisites, not run the product's classification algorithm.
        check({x['track_id'] for x in l['expected_temporal']}==set(tracks) and len(l['expected_temporal'])==len(tracks),'Incomplete temporal oracle')
        for e in l['expected_temporal']:
            a=states[(e['track_id'],e['reference_inspection_id'])];b=states[(e['track_id'],e['current_inspection_id'])];status=e['status'];stats['expected_'+status]+=1
            if status=='NEW':check(not a['exists'] and b['exists'],'NEW fixture contradicts physical states')
            elif status=='AGGRAVATED':check(a['exists'] and b['exists'] and b['canonical_extent_fraction']>a['canonical_extent_fraction'],'Worsening fixture inconsistent')
            elif status=='PREEXISTING_STABLE':check(a['exists'] and b['exists'] and a['canonical_extent_fraction']==b['canonical_extent_fraction'],'Stable fixture inconsistent')
            elif status=='INDETERMINATE':check(any(x['track_id']==e['track_id'] and x['visibility']=='OCCLUDED' for im in l['images'] if im['inspection_id']==e['current_inspection_id'] for x in im['instances']),'Expected occlusion missing')
        stats['hidden_component_fixtures']+=len(l['hidden_damage_truth']);check(any(x['simulated_damage'] is True for x in l['hidden_damage_truth']) and any(x['simulated_damage'] is False for x in l['hidden_damage_truth']),'Missing hidden-damage counterexample')
        # No private UUIDs or refs in runtime snapshot. Documents are checked separately.
        text=sp.read_text(encoding='utf-8');check(not any(t in text for t in tracks) and 'labels_private' not in text and 'masks_private' not in text,'Ground truth leaked into serving')
    check(all(len(v)==1 for v in split_groups.values()) and all(len(v)==1 for v in hashes.values()),'Split leakage')
    stats['unique_blobs']=len(hashes);stats['template_groups']=sum(k[0]=='template_group' for k in split_groups)
    provenance=read(root/'provenance_private.json'); expected=provenance['files_sha256']; actual={p.relative_to(root).as_posix():digest(p) for p in root.rglob('*') if p.is_file() and p.name!='provenance_private.json'};check(expected==actual,'Provenance file inventory/digest mismatch')
    return dict(stats)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('dataset',type=Path);args=p.parse_args();print(json.dumps(validate(args.dataset),indent=2,sort_keys=True))
