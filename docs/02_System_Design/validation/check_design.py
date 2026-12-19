"""Validate design artifacts (not software acceptance tests). Requires jsonschema."""
from pathlib import Path
import json, re, sqlite3, xml.etree.ElementTree as ET
from jsonschema import Draft202012Validator, FormatChecker
D = Path(__file__).resolve().parents[1]
B = D.parent / '01_Business_Analysis'
counts = {}
for prefix, file, expected in [('FR','01_Requirements.md',37),('NFR','01_Requirements.md',18),('BR','02_Use_Cases.md',22),('UC','02_Use_Cases.md',16),('AC','03_Acceptance_Criteria.md',65),('CR','04_Change_Register.md',40)]:
    ids = re.findall(r'^\| ('+prefix+r'-\d+)',(B/file).read_text(encoding='utf-8'),re.M)
    assert len(ids)==expected and len(set(ids))==expected,(prefix,ids)
    trace=(D/'08_Traceability.md').read_text(encoding='utf-8')
    for id_ in ids: assert re.search(r'^\| '+id_+r'(?:\s|\|)',trace,re.M),id_
    counts[prefix]=expected
print('Baseline IDs covered:',counts)
for schema_path in sorted((D/'contracts').glob('*.schema.json')):
    schema=json.loads(schema_path.read_text(encoding='utf-8'))
    Draft202012Validator.check_schema(schema)
    v=Draft202012Validator(schema,format_checker=FormatChecker())
    example=json.loads((D/'examples'/schema_path.name.replace('.schema.json','.example.json')).read_text(encoding='utf-8'))
    v.validate(example)
    # Unknown top-level fields rejected (strict serving contracts).
    example['unexpected_ground_truth']='not allowed'
    assert not v.is_valid(example),schema_path.name
    print('Schema + example + unknown field rejection:',schema_path.name)
for path in sorted((D/'diagrams').glob('*.drawio')):
    tree=ET.parse(path); cells=tree.findall('.//mxCell'); ids={x.get('id') for x in cells}
    assert len(ids)==len(cells)
    for x in cells:
        if x.get('edge')=='1': assert x.get('source') in ids and x.get('target') in ids
    ET.parse(path.with_suffix('.svg'))
    print('Diagram XML + edge references + SVG:',path.name)
con=sqlite3.connect(':memory:'); con.executescript((D/'contracts/schema.sql').read_text(encoding='utf-8'))
assert con.execute('PRAGMA foreign_keys').fetchone()[0]==1
assert con.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
assert not con.execute('PRAGMA foreign_key_check').fetchall()
con.execute('INSERT INTO blob VALUES (?,?,?)',('0'*64,0,'application/octet-stream'))
con.execute('INSERT INTO model_release VALUES (?,?,?,?,?)',('candidate','0'*64,None,'CANDIDATE','{}'))
try: con.execute('INSERT INTO active_profile VALUES (?,?)',('default','candidate'))
except sqlite3.IntegrityError: pass
else: raise AssertionError('Unapproved candidate was accepted')
con.execute("UPDATE model_release SET status='APPROVED' WHERE id='candidate'")
con.execute('INSERT INTO active_profile VALUES (?,?)',('default','candidate'))
try: con.execute("UPDATE model_release SET status='REJECTED' WHERE id='candidate'")
except sqlite3.IntegrityError: pass
else: raise AssertionError('Active model was rejected in place')
print('SQLite DDL, integrity, candidate activation guard, active model guard: PASS')
for path in D.rglob('*.md'):
    for dest in re.findall(r'\[[^\]]+\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
        if '://' in dest or dest.startswith('#'): continue
        assert (path.parent/dest.split('#')[0]).exists(),(path,dest)
print('Markdown relative links: PASS')
print('Design artifact validation: PASS (no application or ML performance tests run)')
