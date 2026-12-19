import json,shutil,tempfile,unittest
from pathlib import Path
from PIL import Image
from synthetic_data.batch import build,runtime_export,materialize_fault
from synthetic_data.validate_batch import validate
from synthetic_data.generate import digest,dump
from synthetic_data.scenarios import CASES,CONTROLS
class TestBatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.root=Path(cls.tmp.name);cls.families=['SC-01','SC-04','SC-08','SC-10','SC-15','SC-19','SC-21','SC-22','SC-23','SC-24','SC-28','HD-08','HD-12'];cls.a=build(cls.root/'a',families=cls.families)
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def label(self,f,v='primary'):
        return next(l for p in (self.a/'labels_private').glob('*.json') if (l:=json.loads(p.read_text()))['family']==f and l['variant']==v)
    def test_catalogue(self):self.assertEqual(len(CASES),48);self.assertEqual(len(CONTROLS),12)
    def test_batch_validation(self):s=validate(self.a);self.assertEqual(s['families'],14);self.assertEqual(s['isolated_corrupt_fixtures'],1);self.assertGreater(s['reused_photo_records'],0)
    def test_full_coverage_required(self):
        with self.assertRaisesRegex(ValueError,'Incomplete case coverage'):validate(self.a,True)
    def test_deterministic(self):
        a=build(self.root/'det1',families=['SC-04','SC-23'],controls=False);b=build(self.root/'det2',families=['SC-23','SC-04'],controls=False)
        # Selection order may change manifest record order; actual per-dossier outputs are invariant.
        for name in ['serving','blobs','labels_private','masks_private']:
            self.assertEqual({p.relative_to(a):digest(p) for p in (a/name).rglob('*') if p.is_file()},{p.relative_to(b):digest(p) for p in (b/name).rglob('*') if p.is_file()})
    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):build(self.a)
    def test_scoped_authorization(self):
        for v,n in [('primary',1),('control',0)]:
            l=self.label('SC-23',v);sid=l['sample_id'];out=self.root/('scope-'+v);runtime_export(self.a,out,sid);self.assertEqual(len(list((out/'serving').glob('*.json'))),1);mock=json.loads((out/'integration_inputs'/f'{sid}.json').read_text());self.assertEqual(len(mock['authorized_photo_index']),n);self.assertFalse((out/'labels_private').exists());self.assertFalse((out/'negative_inputs').exists())
    def test_raw_fault_isolation(self):
        l=self.label('SC-28');sid=l['sample_id'];out=self.root/'fault';materialize_fault(self.a,sid,out);s=json.loads((out/'serving'/f'{sid}.json').read_text());p=next(p for i in s['inspections'] for p in i['photos'] if p['photo_id']==l['faults'][0]['photo_id']);blob=out/'blobs'/f"{p['blob_sha256']}.png";self.assertEqual(digest(blob),p['blob_sha256']);
        with self.assertRaises(OSError):Image.open(blob)
        self.assertFalse((out/'labels_private').exists())
    def test_runtime_allowlist(self):
        out=self.root/'runtime';runtime_export(self.a,out);self.assertTrue({p.name for p in out.iterdir()}<={'serving','blobs','documents','integration_inputs'});self.assertEqual(len(list((out/'serving').glob('*.json'))),len(list((self.a/'serving').glob('*.json'))));
        for p in out.rglob('*.json'):
            text=p.read_text();self.assertNotIn('hidden_damage_truth',text);self.assertNotIn('expected_temporal',text)
    def test_tampered_bbox(self):
        d=self.root/'badbox';shutil.copytree(self.a,d);m=json.loads((d/'manifest.json').read_text());r=next(r for r in m['records'] if r['sample_id']==self.label('SC-04')['sample_id']);p=d/r['label_private_ref'];l=json.loads(p.read_text());a=next(a for im in l['images'] for a in im['instances'] if a['bbox_xyxy_px']);a['bbox_xyxy_px'][0]+=1;dump(p,l);r['label_digest']=digest(p);dump(d/'manifest.json',m)
        with self.assertRaisesRegex(ValueError,'Box/area mismatch'):validate(d)
    def test_tampered_split(self):
        d=self.root/'badsplit';shutil.copytree(self.a,d);m=json.loads((d/'manifest.json').read_text());m['records'][0]['split']='TRAIN';dump(d/'manifest.json',m)
        with self.assertRaisesRegex(ValueError,'regression only'):validate(d)
    def test_tampered_blob(self):
        d=self.root/'badblob';shutil.copytree(self.a,d);p=next((d/'blobs').glob('*.png'));p.write_bytes(b'corrupt')
        with self.assertRaisesRegex(ValueError,'Blob digest mismatch'):validate(d)
if __name__=='__main__':unittest.main()
