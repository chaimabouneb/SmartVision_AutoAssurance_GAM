import hashlib,json,shutil,tempfile,unittest
from pathlib import Path
from synthetic_data.generate import ROOT,generate,export_runtime,digest
from synthetic_data.validate import validate,validate_schema
from jsonschema import ValidationError

class TestPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.root=Path(cls.tmp.name);cls.config=ROOT/'synthetic_data/configs/pilot.json';cls.a=generate(cls.root/'a',cls.config)
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def test_expected_counts(self):
        s=validate(self.a);self.assertEqual(s['photos'],12);self.assertEqual(s['physical_tracks'],4);self.assertEqual(s['occluded_instances'],1);self.assertEqual(s['hidden_component_fixtures'],2)
        for k in ['NEW','AGGRAVATED','PREEXISTING_STABLE','INDETERMINATE']:self.assertEqual(s['expected_'+k],1)
    def test_deterministic(self):
        b=generate(self.root/'b',self.config); a_files={p.relative_to(self.a):digest(p) for p in self.a.rglob('*') if p.is_file()};b_files={p.relative_to(b):digest(p) for p in b.rglob('*') if p.is_file()};self.assertEqual(a_files,b_files)
    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):generate(self.a,self.config)
    def test_export_runtime_allowlist(self):
        d=self.root/'runtime';export_runtime(self.a,d);self.assertEqual({p.name for p in d.iterdir()},{'serving','documents','blobs'});self.assertFalse(any('private' in p.name for p in d.rglob('*')))
        for p in d.rglob('*'):
            if p.is_file():self.assertEqual(digest(p),digest(self.a/p.relative_to(d)))
    def test_schema_rejects_private_field(self):
        s=json.loads(next((self.a/'serving').glob('*.json')).read_text());s['hidden_damage_truth']=[]
        with self.assertRaises(ValidationError):validate_schema(s,'claim_snapshot')
    def test_schema_rejects_invalid_time(self):
        s=json.loads(next((self.a/'serving').glob('*.json')).read_text());s['declared_at']='invalid'
        with self.assertRaises(ValidationError):validate_schema(s,'claim_snapshot')
    def test_detects_corrupted_blob(self):
        d=self.root/'tampered';shutil.copytree(self.a,d);p=next((d/'blobs').glob('*.png'));p.write_bytes(b'corrupt')
        with self.assertRaisesRegex(ValueError,'Blob digest mismatch'):validate(d)
    def test_detects_bbox_tampering_even_if_label_digest_updated(self):
        d=self.root/'tampered_label';shutil.copytree(self.a,d);m=json.loads((d/'manifest.json').read_text());p=d/m['records'][0]['label_private_ref'];l=json.loads(p.read_text());a=next(a for im in l['images'] for a in im['instances'] if a['bbox_xyxy_px']);a['bbox_xyxy_px'][0]+=1;p.write_text(json.dumps(l));m['records'][0]['label_digest']=digest(p);(d/'manifest.json').write_text(json.dumps(m));
        with self.assertRaisesRegex(ValueError,'Box/area mismatch'):validate(d)
    def test_hidden_truth_not_in_runtime(self):
        l=json.loads(next((self.a/'labels_private').glob('*.json')).read_text()); ids=[x['track_id'] for x in l['physical_tracks']];text=''.join(p.read_text(encoding='utf-8') for name in ['serving','documents'] for p in (self.a/name).rglob('*') if p.is_file());self.assertTrue(all(t not in text for t in ids));self.assertNotIn('simulated_damage',text);self.assertNotIn('expected_temporal',text)

if __name__=='__main__':unittest.main()
