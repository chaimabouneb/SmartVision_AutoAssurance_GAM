"""Additive generalized regression generator. Original pilot CLI remains unchanged."""
import argparse,csv,hashlib,json,shutil,io,platform,copy
from datetime import datetime,timedelta,timezone
from pathlib import Path
from collections import Counter
import cv2,numpy as np
from PIL import Image
from .generate import uid,digest,dump,png,timed,iso,bbox,count
from .validate import validate_schema
from .scenarios import CASES,CONTROLS,F,L,R,B,WHEEL
from .batch_renderer import VIEWS,VARIANTS,OW,OH,panel_scene,acquire_scene
VERSION='batch-0.2.0'; LINEAGE='procedural-pilot-shared-lineage'; ROOT=Path(__file__).parent
COLORS=[('grey',(126,132,142)),('blue',(75,123,166)),('red',(165,62,63)),('white',(208,211,214)),('green',(76,130,108)),('black',(61,65,72))]
PART_VIEW={F:'FRONT',B:'REAR',L:'LEFT',R:'RIGHT',WHEEL:'LEFT','HOOD':'FRONT','TRUNK':'REAR','REAR_LEFT_DOOR':'LEFT','REAR_RIGHT_DOOR':'RIGHT'}
BASE=datetime(2026,1,5,10,tzinfo=timezone(timedelta(hours=1)))
DAYS=[0,158,332]; UNKNOWN={'start':None,'end':None,'trust':'UNKNOWN','source':None}
def norm(b):return None if b is None else [b[0]/OW,b[1]/OH,b[2]/OW,b[3]/OH]
def blob(root,arr=None,raw=None):
    if raw is None:
        buf=io.BytesIO();Image.fromarray(arr).save(buf,format='PNG',compress_level=4);raw=buf.getvalue()
    h=hashlib.sha256(raw).hexdigest();p=root/'blobs'/f'{h}.png';p.parent.mkdir(exist_ok=True);p.write_bytes(raw);return h

def doc(root,name,text):
    ref=f'documents/{name}';p=root/ref;p.parent.mkdir(exist_ok=True);p.write_text(text,encoding='utf-8');return ref

def generate_case(root,seed,family,variant_name,spec,source=None):
    spec=copy.deepcopy(spec);flags=set(spec['flags']);tracks=spec['tracks'];assert len({t['key'] for t in tracks})==len(tracks)
    rng=np.random.default_rng(seed);id=lambda k:uid(seed,k);sid=id('sample');vid=id('vehicle');cid=id('current');prior=id('prior');plate='SIM'+str(seed%1000000).zfill(6);color_name,color=COLORS[int(rng.integers(len(COLORS)))];variant=int(rng.integers(len(VARIANTS))); n=4 if 'repair' in flags else 3;dates=[BASE+timedelta(days=x) for x in ([0,158,200,332] if n==4 else DAYS)];iids=[id(f'inspection:{i}') for i in range(n)]; cur=n-1; ref=cur-1; event=dates[cur]-timedelta(hours=2)
    label=dict(label_version='batch-0.2',sample_id=sid,vehicle_id=vid,family=family,variant=variant_name,template_variant=variant,source_lineage=LINEAGE,physical_tracks=[],images=[],expected_temporal=[],hidden_damage_truth=spec.get('hidden',[]),assertions=spec['assertions'],flags=sorted(flags),faults=[],integration_expectations=[],limitations=['schematic planar geometry; no true 3D, physical collision or diagnostic accuracy','oracle is independent scenario intent conditional on evidence'])
    ids={t['key']:id('track:'+t['key']) for t in tracks}; states={}
    for t in tracks:
        seq=[]
        for i,st in enumerate(t['states']):
            extent=None
            if st:
                _,parts,ds=panel_scene(PART_VIEW[t['part_id']],color,plate,[t],i,variant);extent=count(ds[t['key']])/count(parts[t['part_id']]);assert extent>0
            seq.append(dict(inspection_id=iids[i],exists=st is not None,damage_type=st['damage_type'] if st else None,severity=st['severity'] if st else None,canonical_extent_fraction=extent,center_uv=t['center'],radius_uv=st['radius'] if st else None))
        states[t['key']]=seq;label['physical_tracks'].append(dict(track_id=ids[t['key']],part_id=t['part_id'],states=seq))
        r=1 if t['expected']=='REPAIRED' else ref
        label['expected_temporal'].append(dict(track_id=ids[t['key']],status=t['expected'],reference_inspection_id=iids[r],current_inspection_id=iids[cur],evidence_conditional=True))
    if 'near_threshold' in flags:
        s=states['a'];delta=s[cur]['canonical_extent_fraction']-s[ref]['canonical_extent_fraction'];label['integration_expectations'].append(dict(stage='temporal',measurement_delta=delta,uncertainty_interval=[delta-.04,delta+.04],illustrative_tolerance=.05))
    if 'nature_change' in flags:label['integration_expectations'].append(dict(stage='temporal',same_physical_track=True,verified_nature_transition=['CRACK','BREAKAGE'],extent_not_held_exactly_constant=True, controlled_stage_input={'reference_extent_fraction':.08,'current_extent_fraction':.08}))
    inspections=[]; lookup={}; image_lookup={}; mock={}
    for i,date in enumerate(dates):
        if 'no_history' in flags and i<cur:continue
        views=[(v,v,0) for v in VIEWS]
        if 'missing_prior_left' in flags and i<cur:views=[v for v in views if v[0]!='LEFT']
        if 'extra_front_views' in flags and i==cur:views += [('FRONT_NEAR_LEFT','FRONT',-18),('FRONT_NEAR_RIGHT','FRONT',18)]
        photos=[]
        for vi,(decl,view,angle) in enumerate(views):
            pid=id(f'photo:{i}:{vi}');mode='normal';actual_plate=plate;actual_color=color; omit=False
            if 'unknown_identity' in flags:actual_plate=''
            if 'substitute' in flags and i==cur:actual_plate='SIMX'+str(seed%10000);actual_color=tuple(255-c for c in color)
            if i==cur:
                if 'unusable' in flags:mode='unusable'
                elif 'occlude_right' in flags and view=='RIGHT':mode='occlude:'+R
                elif 'occlude_front' in flags and decl=='FRONT_NEAR_LEFT':mode='occlude:'+F
                elif 'incompatible' in flags and view=='FRONT':mode='incompatible';angle=55
                elif 'glare' in flags and view=='FRONT':mode='glare'
                elif 'weather' in flags:mode={'FRONT':'night','LEFT':'rain','REAR':'blur'}.get(view,mode)
                elif 'stress' in flags:mode={'FRONT':'rain','LEFT':'dirt','REAR':'night','RIGHT':'glare'}[view];angle=24
                elif 'cosmetic_artifact' in flags and view=='RIGHT':mode='artifact'
                elif 'edit' in flags and view=='FRONT':mode='artifact'
                if 'contradiction' in flags and decl=='FRONT_NEAR_LEFT':omit=True
            img,parts,ds=panel_scene(view,actual_color,actual_plate,[] if 'substitute' in flags and i==cur else tracks,i,variant,omit=omit)
            if omit: ds={} # contradictory acquired evidence, not physical absence
            img,fp,vp,fd,vd,occ,T,acq=acquire_scene(img,parts,ds,rng,variant,mode,angle)
            sha=blob(root,img); source_pid=None; source_i=i; source_vehicle=vid if not ('substitute' in flags and i==cur) else id('substitute')
            # For injected reused imagery, annotations follow the source image, not the claimed timeline.
            if i==cur and view=='FRONT' and decl=='FRONT' and flags.intersection({'exact_reuse','similar_reuse','cross_reuse','cross_denied'}):
                if 'cross_reuse' in flags or 'cross_denied' in flags:
                    src,src_label=source;source_vehicle=src_label['vehicle_id'];source_i=None
                    p0=src['inspections'][-1]['photos'][0];sha=p0['blob_sha256'];source_pid=p0['photo_id'];source_ann=next(x for x in src_label['images'] if x['photo_id']==source_pid)
                    mock['authorized_photo_index']=[dict(claim_id=src['claim_id'],photo_id=source_pid,blob_sha256=sha)] if 'cross_reuse' in flags else []
                else:
                    p0=lookup[(ref,'FRONT')];source_pid=p0['photo_id'];source_i=ref;source_ann=image_lookup[source_pid];sha=p0['blob_sha256']
                    if 'similar_reuse' in flags:
                        a=np.array(Image.open(root/'blobs'/f'{sha}.png'));a=np.clip(a.astype(np.int16)+7,0,255).astype(np.uint8);sha=blob(root,a)
                im=copy.deepcopy(source_ann);im.update(photo_id=pid,inspection_id=iids[i],blob_sha256=sha,declared_view=decl,source_photo_id=source_pid,source_vehicle_id=source_vehicle,source_inspection_id=source_ann['source_inspection_id'],annotation_origin='REUSED_SOURCE'); label['images'].append(im);image_lookup[pid]=im
            else:
                def save(k,m):return png(root/f'masks_private/{pid}/{k}.png',m).relative_to(root).as_posix()
                pl=[];anns=[]
                for p,m in vp.items():
                    frac=count(m)/max(1,count(fp[p]));pl.append(dict(part_id=p,visible_mask_ref=save('v-'+p,m),projected_mask_ref=save('p-'+p,fp[p]),visible_fraction=frac,coverage='NOT_OBSERVED' if frac==0 else 'PARTIAL' if frac<.99 else 'OBSERVED'))
                for k,m in vd.items():
                    if count(fd[k])==0:continue
                    t=next(t for t in tracks if t['key']==k);st=t['states'][i];b=bbox(m);anns.append(dict(track_id=ids[k],part_id=t['part_id'],damage_type=st['damage_type'],severity=st['severity'],visible_mask_ref=save('v-'+ids[k],m),projected_mask_ref=save('p-'+ids[k],fd[k]),visible_pixels=count(m),bbox_xyxy_px=b,bbox_xyxy_norm=norm(b),visibility='OCCLUDED' if b is None else 'PARTIAL' if count(m)<count(fd[k]) else 'VISIBLE'))
                im=dict(photo_id=pid,inspection_id=iids[i],blob_sha256=sha,declared_view=decl,source_view=view,source_photo_id=pid,source_vehicle_id=source_vehicle,source_inspection_id=iids[i],annotation_origin='CONTRADICTORY' if omit else 'DIRECT',width=OW,height=OH,homography=T.tolist(),acquisition=dict(acq,occlusion_mask_ref=save('occ',occ)),parts=pl,instances=anns);label['images'].append(im);image_lookup[pid]=im
            cap=date+timedelta(minutes=vi); capture=timed(cap)
            if 'missing_time' in flags and i<cur:capture=copy.deepcopy(UNKNOWN)
            if 'chronology' in flags and i==ref:capture=timed(event+timedelta(hours=4),'UNTRUSTED','synthetic-conflicting-metadata')
            if source_pid and 'exact_reuse' in flags:capture=copy.deepcopy(p0['capture'])
            photo=dict(photo_id=pid,blob_sha256=sha,received_at=iso(date+timedelta(hours=1)),capture=capture,media_type='image/png',width=OW,height=OH,declared_view=decl);photos.append(photo);lookup[(i,decl)]=photo
        lotcap=timed(date);lotcap['end']=iso(date+timedelta(minutes=len(views)-1));inspections.append(dict(inspection_id=iids[i],expected_vehicle_id=vid,claim_id=None if i==0 else cid if i==cur else prior,event_type='SUBSCRIPTION' if i==0 else 'CURRENT_CLAIM' if i==cur else 'POST_REPAIR' if n==4 and i==2 else 'PRIOR_CLAIM',capture=lotcap,photos=photos))
    history='MISSING' if 'no_history' in flags else 'PARTIAL' if 'missing_prior_left' in flags else 'AVAILABLE'; risk=dict(availability='MISSING',source=None,version=None,issued_at=None,score=None,scale_min=None,scale_max=None,indicators=[])
    if flags.intersection({'risk_high','risk_low'}):risk.update(availability='AVAILABLE',source='synthetic-mock-risk-service',version='1',issued_at=iso(dates[cur]),score=90 if 'risk_high' in flags else 5,scale_min=0,scale_max=100,indicators=['MOCK_RISK_INDICATOR'] if 'risk_high' in flags else [])
    repairs=[];comp=[];reports=[]
    if 'repair' in flags:
        rr=doc(root,id('repair')+'.txt','DOCUMENT FICTIF : réparation porte avant gauche effectuée et vérifiée.');repairs=[dict(repair_id=id('repair'),part_id=L,time=timed(dates[2]-timedelta(days=1)),operation='REPAIR',verified=True,evidence_refs=[rr])]
    if 'payment' in flags or 'bad_documents' in flags:
        text='PV FICTIF : enfoncement porte avant gauche. Réparation préconisée, réalisation non documentée.';rr=doc(root,id('report')+'.txt',text);reports=[dict(report_id=id('report'),source_ref=rr,claim_id=prior,inspection_id=iids[1],validation='CANDIDATE' if 'bad_documents' in flags else 'VALIDATED',observations=[dict(part_id=L,damage_type='DENT',source_excerpt=text,recommended_operation='REPAIR',performed_operation=None)])]
        if 'payment' in flags:
            cr=doc(root,id('payment')+'.txt','PAIEMENT FICTIF : indemnisation antérieure porte avant gauche; réparation non attestée.');comp=[dict(compensation_id=id('payment'),claim_id=prior,part_id=L,damage_ref=None,link_status='CANDIDATE',time=timed(dates[1]+timedelta(days=4)),state='PAID',evidence_refs=[cr])]
        else:
            bad=doc(root,id('badcsv')+'.csv','part_code,labor_hours\nFRONT_LEFT_DOOR,not-a-number,EXTRA\n');mock['csv_import_ref']=bad;mock['historical_document_status']='ERROR'
    scenario=dict(text='Choc déclaré avant.',impact_zone='FRONT',event_kind='COLLISION')
    if 'scenario_conflict' in flags:scenario.update(text='Choc arrière déclaré.',impact_zone='REAR')
    if 'missing_scenario' in flags:scenario=dict(text=None,impact_zone=None,event_kind=None)
    s=dict(schema_version='0.2.1',claim_id=cid,vehicle=dict(vehicle_id=vid,vin=None,plate=None if 'unknown_identity' in flags else plate,make='Synthetic',model=f'Procedural vehicle variant {variant+1}',color=color_name),event=timed(event,'DECLARED','synthetic-declaration'),declared_at=iso(event+timedelta(hours=1)),scenario=scenario,policy_ref=None,current_inspection_ids=[iids[cur]],inspections=inspections,repairs=repairs,compensations=comp,historical_reports=reports,external_risk=risk,source_availability=dict(history=history,repair='AVAILABLE' if repairs else 'MISSING',compensation='AVAILABLE' if comp else 'MISSING'),data_mode='SYNTHETIC')
    if 'cross_denied' in flags:
        # External authorization must be exercised by an integration harness, never expose restricted rows to the application.
        mock['authorized_photo_index']=[];label['integration_expectations'].append(dict(stage='authorization',restricted_lookup_fixture=True,expected='NO_DISCLOSURE'))
    if 'topology_missing' in flags:mock['vehicle_topology']={'availability':'PARTIAL','component_presence':{'FRONT_RADAR':'ABSENT'}}
    if 'expert_followup' in flags:
        label['integration_expectations'].append(dict(stage='expert_review',findings=[dict(component=x['component'],disposition='CONFIRMED' if x['simulated_damage'] is True else 'DISMISSED' if x['simulated_damage'] is False else 'INCONCLUSIVE') for x in label['hidden_damage_truth']]))
    if 'corrupt' in flags:
        raw=b'\x89PNG\r\n\x1a\nintentional truncated synthetic test upload';p=root/'negative_inputs'/sid/'upload.png';p.parent.mkdir(parents=True);p.write_bytes(raw);label['faults'].append(dict(kind='CORRUPT_UPLOAD',photo_id=lookup[(cur,'REAR')]['photo_id'],raw_ref=p.relative_to(root).as_posix(),sha256=digest(p),application='replace photo bytes at ingestion; isolate from normal dataset'))
    if 'edit' in flags:label['integration_expectations'].append(dict(stage='integrity',edit='synthetic overlay',not_ai_generated=True))
    if mock:dump(root/f'integration_inputs/{sid}.json',mock)
    validate_schema(s,'claim_snapshot');sp=dump(root/f'serving/{sid}.json',s);lp=dump(root/f'labels_private/{sid}.json',label)
    rec=dict(sample_id=sid,vehicle_group=vid,template_group=LINEAGE,split='REGRESSION',serving_ref=sp.relative_to(root).as_posix(),serving_digest=digest(sp),label_private_ref=lp.relative_to(root).as_posix(),label_digest=digest(lp))
    return rec,s,label

def build(out,seed=20261212, families=None, controls=True):
    out=Path(out)
    if out.exists():raise FileExistsError(out)
    out.mkdir(parents=True);cv2.setNumThreads(1)
    families=list(CASES) if families is None else families
    if len(set(families))!=len(families) or not set(families)<=set(CASES):raise ValueError('Invalid family selection')
    # SC-23 reuses an earlier authorized dossier; always generate a source fixture if needed.
    if 'SC-23' in families and 'SC-02' not in families:families=['SC-02']+families
    if 'SC-23' in families:families=['SC-02']+[x for x in families if x!='SC-02']
    records=[];source=None
    for f in families:
        for vn,spec in [('primary',CASES[f])]+([('control',CONTROLS[f])] if controls and f in CONTROLS else []):
            # stable seed independent of ordering
            local_seed=int(hashlib.sha256(f'{seed}:{f}:{vn}'.encode()).hexdigest()[:12],16)
            rec,s,l=generate_case(out,local_seed,f,vn,spec,source);records.append(rec)
            if f=='SC-02' and vn=='primary':source=(s,l)
    used={p['blob_sha256'] for rec in records for ins in json.loads((out/rec['serving_ref']).read_text())['inspections'] for p in ins['photos']}
    for p in (out/'blobs').glob('*.png'):
        if p.stem not in used:p.unlink()
    manifest=dict(schema_version='0.2.1',dataset_id=uid(seed,'batch'),version=VERSION,seed=seed,generator_version=VERSION,source_licenses=['Original schematic procedural assets; no external images or real personal data'],frozen_test=False,records=records);validate_schema(manifest,'dataset_manifest');dump(out/'manifest.json',manifest);dump(out/'splits/regression.json',[r['sample_id'] for r in records]);dump(out/'provenance_private.json',dict(generator_version=VERSION,source_lineage=LINEAGE,python=platform.python_version(),numpy=np.__version__,opencv=cv2.__version__,code_sha256={p.name:digest(p) for p in [Path(__file__),ROOT/'scenarios.py',ROOT/'batch_renderer.py',ROOT/'renderer.py']},files_sha256={p.relative_to(out).as_posix():digest(p) for p in sorted(out.rglob('*')) if p.is_file()}));return out

def runtime_export(root,dest,sample_id=None):
    """A full export is a test corpus. A selected sample is an isolated runtime input."""
    root=Path(root);dest=Path(dest)
    if dest.exists():raise FileExistsError(dest)
    sources=sorted((root/'serving').glob('*.json')) if sample_id is None else [root/'serving'/f'{sample_id}.json']
    if not sources or any(not s.is_file() or s.parent.resolve()!=(root/'serving').resolve() for s in sources):raise ValueError('Unknown sample')
    dest.mkdir(parents=True)
    def copy_ref(ref):
        src=(root/ref).resolve();target=(dest/ref).resolve()
        if not src.is_relative_to(root.resolve()) or not target.is_relative_to(dest.resolve()) or not src.is_file():raise ValueError('Invalid runtime reference')
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,target)
    for s in sources:
        data=json.loads(s.read_text());copy_ref(s.relative_to(root).as_posix())
        for i in data['inspections']:
            for photo in i['photos']:copy_ref(f"blobs/{photo['blob_sha256']}.png")
        for rep in data['historical_reports']:copy_ref(rep['source_ref'])
        for rec in data['repairs']+data['compensations']:
            for ref in rec['evidence_refs']:copy_ref(ref)
        mock=root/'integration_inputs'/s.name
        if mock.exists():
            copy_ref(mock.relative_to(root).as_posix());obj=json.loads(mock.read_text())
            for row in obj.get('authorized_photo_index',[]):copy_ref(f"blobs/{row['blob_sha256']}.png")
            for key in ['csv_import_ref']:
                if obj.get(key):copy_ref(obj[key])

def materialize_fault(root,sample_id,dest):
    """Raw ingestion fixture, NOT a valid normal runtime snapshot."""
    root=Path(root);dest=Path(dest)
    if dest.exists():raise FileExistsError(dest)
    l=json.loads((root/'labels_private'/f'{sample_id}.json').read_text());s=json.loads((root/'serving'/f'{sample_id}.json').read_text());fault=l['faults'][0];dest.mkdir(parents=True)
    for i in s['inspections']:
        for p in i['photos']:
            ref=f"blobs/{p['blob_sha256']}.png"
            if p['photo_id']==fault['photo_id']:p['blob_sha256']=fault['sha256'];ref=f"blobs/{p['blob_sha256']}.png";src=root/fault['raw_ref']
            else:src=root/ref
            target=dest/ref;target.parent.mkdir(exist_ok=True);shutil.copyfile(src,target)
    dump(dest/'serving'/f'{sample_id}.json',s);return dest

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);p.add_argument('--runtime-out',type=Path);p.add_argument('--seed',type=int,default=20261212);p.add_argument('--families',nargs='+');p.add_argument('--no-controls',action='store_true');a=p.parse_args();build(a.out,a.seed,a.families,not a.no_controls)
    if a.runtime_out:runtime_export(a.out,a.runtime_out)
    print(a.out)
