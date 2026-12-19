"""Generate one immutable reference dossier; no inference or label injection in serving data."""
import argparse, csv, hashlib, json, shutil, uuid, sys, platform
from pathlib import Path
from datetime import datetime, timedelta, timezone
from importlib.metadata import version
import cv2
import numpy as np
from PIL import Image,ImageDraw
from .renderer import W,H,VIEWS,PANELS,base,footprint,paint,acquire

ROOT=Path(__file__).resolve().parents[1]
VERSION='pilot-0.1.0'
NS=uuid.UUID('6aaebc02-5b09-40c4-8d2a-591f49400634')
def uid(seed,key): return str(uuid.uuid5(NS,f'{seed}:{key}'))
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf-8'); return path
def png(path,a):
    path.parent.mkdir(parents=True,exist_ok=True); Image.fromarray(a).save(path,format='PNG',compress_level=6); return path
def iso(d): return d.isoformat()
def timed(d,trust='VERIFIED',source='synthetic-controlled-capture'): return {'start':iso(d),'end':iso(d),'trust':trust,'source':source}
def bbox(mask):
    y,x=np.where(mask>0)
    return None if not len(x) else [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]
def normbox(b): return None if b is None else [b[0]/W,b[1]/H,b[2]/W,b[3]/H]
def count(mask): return int(np.count_nonzero(mask))

def generate(out,config):
    out=Path(out); config=Path(config); cfg=json.loads(config.read_text(encoding='utf-8')); seed=cfg['seed']; rng=np.random.default_rng(seed)
    if out.exists(): raise FileExistsError(f'{out} exists; choose a new immutable version directory')
    out.mkdir(parents=True); (out/'blobs').mkdir(); (out/'documents').mkdir()
    cv2.setNumThreads(1)
    id=lambda k:uid(seed,k)
    vehicle_id=id('vehicle'); claim_id=id('claim2'); prior_claim=id('claim1'); sample=id('sample'); plate='SIM'+str(seed%100000).zfill(5)
    dates=[datetime(2026,m,d,10,0,tzinfo=timezone(timedelta(hours=1))) for m,d in [(1,5),(6,12),(12,3)]]
    tracks=cfg['tracks']; assert len({t['key'] for t in tracks})==len(tracks)
    tid={t['key']:id('track:'+t['key']) for t in tracks}
    label={'label_version':'pilot-0.1','sample_id':sample,'vehicle_id':vehicle_id,'physical_tracks':[],'images':[],'expected_temporal':[], 'hidden_damage_truth':cfg['hidden_truth'],'expected_integrity_alerts':[], 'expected_routing':'HUMAN_REVIEW','limitations':['cardinal views only; simplified panel projections','heuristic rendering; no physical collision simulation','expected outcomes conditional on sufficiently accurate independent perception']}
    physical={t['key']:[] for t in tracks}; inspections=[]; previews=[]
    for i,(date,event_type) in enumerate(zip(dates,['SUBSCRIPTION','PRIOR_CLAIM','CURRENT_CLAIM'])):
        iid=id(f'inspection:{i}'); cid=[None,prior_claim,claim_id][i]; photos=[]
        for vi,view in enumerate(VIEWS):
            pid=id(f'photo:{i}:{vi}'); arr,parts=base(view,tuple(cfg['color_rgb']),plate); damages={}; selected=[]
            for tr in tracks:
                st=tr['states'][i]; part=tr['part_id']; key=tr['key']
                if part not in parts: continue
                area=None
                if st is not None:
                    m=footprint(tr,st,view,parts); damages[key]=m; area=count(m)/count(parts[part]); arr=paint(arr,m,tr['damage_type']); selected.append(tr)
                physical[key].append({'inspection_id':iid,'exists':st is not None,'severity':None if st is None else st['severity'],'canonical_extent_fraction':area,'canonical_center_uv':tr['center'],'canonical_radius_uv':None if st is None else st['radius']})
            oc=cfg['occlusion']; occlude=oc['part_id'] if i==oc['time_index'] and oc['part_id'] in parts else None
            lighting=float(rng.uniform(.88,1.08)); blur=3 if i==1 and view=='REAR' else 0
            img,full,vis,full_d,vis_d,M,occ=acquire(arr,parts,damages,rng,occlude,lighting,blur)
            tmp=png(out/'_image.png',img); sha=digest(tmp); dest=out/'blobs'/f'{sha}.png'; tmp.replace(dest)
            cap=date+timedelta(minutes=vi)
            photos.append({'photo_id':pid,'blob_sha256':sha,'received_at':iso(date+timedelta(hours=1)), 'capture':timed(cap),'media_type':'image/png','width':W,'height':H,'declared_view':view})
            part_labels=[]; ann=[]; overlay=Image.fromarray(img); draw=ImageDraw.Draw(overlay)
            for p,m in vis.items():
                ref=f'masks_private/{pid}/part-{p}.png'; png(out/ref,m); fref=f'masks_private/{pid}/full-part-{p}.png'; png(out/fref,full[p]); frac=count(m)/max(1,count(full[p]))
                part_labels.append({'part_id':p,'visible_mask_ref':ref,'projected_mask_ref':fref,'visible_fraction':frac,'coverage':'NOT_OBSERVED' if frac==0 else 'PARTIAL' if frac<.99 else 'OBSERVED','class_sensitivity':'SIMULATED_ONLY' if frac else 'NOT_EVALUABLE'})
            for tr in selected:
                k=tr['key']; m=vis_d[k]; f=full_d[k]; b=bbox(m); ref=f'masks_private/{pid}/{tid[k]}.png'; png(out/ref,m); fref=f'masks_private/{pid}/full-{tid[k]}.png'; png(out/fref,f)
                ann.append({'track_id':tid[k],'part_id':tr['part_id'],'damage_type':tr['damage_type'],'severity':tr['states'][i]['severity'],'visible_mask_ref':ref,'projected_mask_ref':fref,'visible_pixels':count(m),'visibility':'OCCLUDED' if b is None else 'PARTIAL' if count(m)<count(f) else 'VISIBLE','bbox_xyxy_px':b,'bbox_xyxy_norm':normbox(b)})
                if b: draw.rectangle((b[0],b[1],b[2]-1,b[3]-1),outline=(255,165,35),width=2); draw.text((b[0],max(0,b[1]-13)),tr['damage_type'],fill=(255,220,95))
            occ_ref=f'masks_private/{pid}/occlusion.png'; png(out/occ_ref,occ)
            label['images'].append({'photo_id':pid,'inspection_id':iid,'blob_sha256':sha,'view':view,'width':W,'height':H,'canonical_to_image_affine':M.tolist(),'acquisition':{'lighting_factor':lighting,'blur_kernel':blur,'occlusion_mask_ref':occ_ref},'parts':part_labels,'instances':ann})
            previews.append((i,view,Image.fromarray(img),overlay))
        inspections.append({'inspection_id':iid,'expected_vehicle_id':vehicle_id,'claim_id':cid,'event_type':event_type,'capture':{'start':iso(date),'end':iso(date+timedelta(minutes=3)),'trust':'VERIFIED','source':'synthetic-controlled-capture'},'photos':photos})
    for tr in tracks:
        k=tr['key']; label['physical_tracks'].append({'track_id':tid[k],'part_id':tr['part_id'],'damage_type':tr['damage_type'],'states':physical[k]})
        label['expected_temporal'].append({'track_id':tid[k],'status':tr['expected'],'reference_inspection_id':inspections[1]['inspection_id'],'current_inspection_id':inspections[2]['inspection_id'],'physical_change':'WORSENED' if k=='worse' else 'APPEARED' if k=='new' else 'UNCHANGED','reason':{'stable':'Same scratch footprint in both adequately observable reference and current views','worse':'Same dent track, canonical footprint and severity increase','new':'Absent in adequate prior front view','occluded':'Current panel fully occluded; actual scratch remains present'}[k]})
    report_id=id('report'); comp_id=id('compensation'); report_ref=f'documents/{report_id}.txt'; comp_ref=f'documents/{comp_id}.txt'
    (out/report_ref).write_text('RAPPORT FICTIF — inspection du 12 juin 2026. Enfoncement de la porte avant gauche. Réparation préconisée, réalisation non documentée.\n',encoding='utf-8')
    (out/comp_ref).write_text('JUSTIFICATIF FICTIF — indemnisation enregistrée pour porte avant gauche, sinistre antérieur. Ne constitue pas une preuve de réparation.\n',encoding='utf-8')
    risk={'availability':'MISSING','source':None,'version':None,'issued_at':None,'score':None,'scale_min':None,'scale_max':None,'indicators':[]}
    snapshot={'schema_version':'0.2.1','claim_id':claim_id,'vehicle':{'vehicle_id':vehicle_id,'vin':None,'plate':plate,'make':'Synthetic','model':'Procedural sedan','color':cfg['color_name']},'event':timed(dates[2]-timedelta(hours=2),'DECLARED','synthetic-declaration'),'declared_at':iso(dates[2]-timedelta(hours=1)), 'scenario':{'text':'Choc avant avec contact latéral déclaré.','impact_zone':'FRONT_LEFT','event_kind':'COLLISION'},'policy_ref':None,'current_inspection_ids':[inspections[-1]['inspection_id']],'inspections':inspections,'repairs':[],'compensations':[{'compensation_id':comp_id,'claim_id':prior_claim,'part_id':'FRONT_LEFT_DOOR','damage_ref':None,'link_status':'CANDIDATE','time':timed(dates[1]+timedelta(days=4),'VERIFIED','synthetic-payment-record'),'state':'PAID','evidence_refs':[comp_ref]}],'historical_reports':[{'report_id':report_id,'source_ref':report_ref,'claim_id':prior_claim,'inspection_id':inspections[1]['inspection_id'],'validation':'VALIDATED','observations':[{'part_id':'FRONT_LEFT_DOOR','damage_type':'DENT','source_excerpt':'Enfoncement de la porte avant gauche. Réparation préconisée, réalisation non documentée.','recommended_operation':'REPAIR','performed_operation':None}]}],'external_risk':risk,'source_availability':{'history':'AVAILABLE','repair':'MISSING','compensation':'AVAILABLE'},'data_mode':'SYNTHETIC'}
    sp=dump(out/f'serving/{sample}.json',snapshot); lp=dump(out/f'labels_private/{sample}.json',label)
    manifest={'schema_version':'0.2.1','dataset_id':id('dataset'),'version':'pilot-0.1','seed':seed,'generator_version':VERSION,'source_licenses':['Original procedural geometry; no external images or real personal data'], 'frozen_test':False,'records':[{'sample_id':sample,'vehicle_group':vehicle_id,'template_group':'procedural-sedan-family-1','split':'REGRESSION','serving_ref':sp.relative_to(out).as_posix(),'serving_digest':digest(sp),'label_private_ref':lp.relative_to(out).as_posix(),'label_digest':digest(lp)}]}
    dump(out/'manifest.json',manifest)
    dump(out/'splits/regression.json',[sample]);
    csvp=out/'documents/expertise.csv'; fields=['report_id','claim_id','vehicle_id','part_code','damage_type','severity','extent','extent_unit','repair_operation','labor_hours','labor_rate','part_cost','currency','expert_validated','source_ref']
    with csvp.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerow(dict(report_id=report_id,claim_id=prior_claim,vehicle_id=vehicle_id,part_code='FRONT_LEFT_DOOR',damage_type='DENT',repair_operation='REPAIR',expert_validated='true',source_ref=report_ref))
    # Private audit preview only. Runtime export excludes it.
    for name,idx in [('contact_sheet',2),('annotated_contact_sheet',3)]:
        sheet=Image.new('RGB',(4*320,3*265),(236,239,242)); d=ImageDraw.Draw(sheet)
        for i,view,raw,annotated in previews:
            x=VIEWS.index(view)*320;y=i*265; d.text((x+8,y+6),f'T{i} | {view}',fill=(25,30,38)); sheet.paste((raw if idx==2 else annotated).resize((320,240)),(x,y+22))
        p=out/'previews_private'/f'{name}.png';p.parent.mkdir(exist_ok=True);sheet.save(p)
    provenance={'generator_version':VERSION,'seed':seed,'config_sha256':digest(config),'dependencies':{p:version(p) for p in ['numpy','Pillow','jsonschema']},'opencv':cv2.__version__,'python':platform.python_version(),'source_lineage':'original procedural sedan family; all 12 images regression only','code_sha256':{p.name:digest(p) for p in [Path(__file__),Path(__file__).with_name('renderer.py')]}, 'files_sha256':{p.relative_to(out).as_posix():digest(p) for p in sorted(out.rglob('*')) if p.is_file()}}
    dump(out/'provenance_private.json',provenance)
    return out

def export_runtime(src,dest):
    src=Path(src); dest=Path(dest)
    if dest.exists(): raise FileExistsError(dest)
    dest.mkdir(parents=True)
    for name in ['serving','blobs','documents']: shutil.copytree(src/name,dest/name)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--config',type=Path,default=ROOT/'synthetic_data/configs/pilot.json');p.add_argument('--runtime-out',type=Path);a=p.parse_args();generate(a.out,a.config)
    if a.runtime_out: export_runtime(a.out,a.runtime_out)
    print(a.out)
