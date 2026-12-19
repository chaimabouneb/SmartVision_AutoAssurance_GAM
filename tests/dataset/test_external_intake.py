import json, tempfile, unittest, zipfile
from pathlib import Path
from PIL import Image
from dataset_engineering.acquire import ingest
from dataset_engineering.inspect import audit

class TestExternalIntake(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.p=Path(self.tmp.name); self.src=self.p/'src'; self.src.mkdir(); self.out=self.p/'intake'; self.report=self.p/'report'
    def image(self,name):
        p=self.src/name; p.parent.mkdir(parents=True,exist_ok=True); Image.new('RGB',(100,80),'blue').save(p)
    def write(self,name,obj):
        p=self.src/name; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(obj) if not isinstance(obj,str) else obj,encoding='utf-8')
    def do_audit(self,source,permission=None):
        ingest(source,self.src,self.out,True,permission); return audit(self.out,self.report)
    def test_yolo_two_tasks(self):
        self.image('images/a.png'); self.write('data_damage.yaml','names: [scratch]'); self.write('data_parts.yaml','names: [left door]'); self.write('labels_damage/a.txt','0 0.5 0.5 0.2 0.2'); self.write('labels_parts/a.txt','0 0.1 0.1 0.8 0.1 0.8 0.8'); r=self.do_audit('syndcar'); self.assertEqual(len(r['class_counts']),2); self.assertEqual(r['issue_counts'],{})
    def test_bad_yolo_and_unlabeled(self):
        self.image('images/a.png'); self.image('images/b.png'); self.write('data_damage.yaml','names: [scratch]'); self.write('data_parts.yaml','names: [door]'); self.write('labels_damage/a.txt','0 0.9 0.5 0.8 0.2'); r=self.do_audit('syndcar'); self.assertEqual(r['issue_counts']['INVALID_YOLO_ROW'],1); self.assertEqual(r['issue_counts']['NO_RESOLVED_TASK_LABEL'],1)
    def test_supervisely_mixed_not_both(self):
        self.image('File1/img/a.png'); self.write('File1/ann/a.png.json',{'size':{'width':100,'height':80},'objects':[{'classTitle':'Scratch','geometryType':'polygon','points':{'exterior':[[1,1],[10,1],[10,5]],'interior':[]}}]}); r=self.do_audit('hitl'); self.assertEqual(r['class_counts'][0]['task'],'damage'); self.assertEqual(r['issue_counts'],{}); self.assertIn(',damage', (self.report/'images.csv').read_text())
    def test_coco(self):
        self.image('images/a.png'); self.write('annotations.json',{'images':[{'id':1,'file_name':'a.png','width':100,'height':80}],'annotations':[{'id':1,'image_id':1,'category_id':1,'bbox':[2,2,4,5],'segmentation':[[2,2,6,2,6,7]]}],'categories':[{'id':1,'name':'dent'}]}); permission=self.p/'permission.txt'; permission.write_text('test fixture only'); r=self.do_audit('cardd',permission); self.assertEqual(r['class_counts'][0]['geometry'],'polygon'); self.assertFalse(r['issue_counts'])
    def test_license_gate(self):
        self.image('a.png'); self.assertRaises(ValueError,ingest,'hitl',self.src,self.out); self.assertRaises(ValueError,ingest,'cardd',self.src,self.out,True)
    def test_zip_traversal(self):
        z=self.p/'bad.zip'
        with zipfile.ZipFile(z,'w') as f: f.writestr('../escape.txt','bad')
        self.assertRaises(ValueError,ingest,'hitl',z,self.out,True); self.assertFalse(self.out.exists())
    def test_zip_import_no_overwrite(self):
        self.image('a.png'); z=self.p/'ok.zip'
        with zipfile.ZipFile(z,'w') as f: f.write(self.src/'a.png','nested/a.png')
        ingest('hitl',z,self.out,True); self.assertTrue((self.out/'raw/nested/a.png').exists()); self.assertRaises(FileExistsError,ingest,'hitl',z,self.out,True)
    def test_hash_tamper(self):
        self.image('a.png'); ingest('hitl',self.src,self.out,True); (self.out/'raw/a.png').write_bytes(b'bad'); self.assertRaises(ValueError,audit,self.out,self.report)
    def test_duplicates_and_corrupt(self):
        self.image('a.png'); self.image('b.png'); (self.src/'bad.jpg').write_bytes(b'bad'); r=self.do_audit('hitl'); self.assertEqual(r['duplicate_groups'],1); self.assertEqual(r['issue_counts']['UNREADABLE_IMAGE'],1)
