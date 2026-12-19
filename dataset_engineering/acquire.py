"""Import an authorized local ZIP or folder into a new, quarantined version."""
import argparse, hashlib, json, shutil, stat, tempfile, zipfile, re
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

REGISTRY=json.loads(Path(__file__).with_name('registry.json').read_text(encoding='utf-8'))
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def safe_name(name):
    p=PurePosixPath(name.replace('\\','/'))
    if p.is_absolute() or not p.parts or any(x in ('..','.') or ':' in x or x.endswith(('.', ' ')) or re.match(r'^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\.|$)',x,re.I) for x in p.parts):
        raise ValueError(f'Unsafe archive path: {name}')
    return p

def extract(src,dst,limit=20*1024**3):
    count=0; seen=set()
    with zipfile.ZipFile(src) as z:
        entries=z.infolist()
        if len(entries)>200000 or sum(x.file_size for x in entries)>limit: raise ValueError('Archive size/count limit exceeded')
        for x in entries:
            p=safe_name(x.filename); key=str(p).casefold()
            if key in seen or stat.S_ISLNK(x.external_attr>>16): raise ValueError('Duplicate path or symlink in archive')
            seen.add(key)
            target=dst.joinpath(*p.parts)
            if x.is_dir(): target.mkdir(parents=True,exist_ok=True); continue
            target.parent.mkdir(parents=True,exist_ok=True)
            with z.open(x) as inp,target.open('xb') as out: shutil.copyfileobj(inp,out)
            count+=1
    return count

def ingest(source,src,out,reviewed=False,permission=None):
    record=REGISTRY[source]; src=Path(src).resolve(); out=Path(out).resolve()
    if not reviewed: raise ValueError('Review source license and provenance, then use --license-reviewed')
    if record['gate']=='written_permission' and (not permission or not Path(permission).is_file()): raise ValueError('Written permission evidence required')
    if out.exists(): raise FileExistsError(out)
    if src==out or src in out.parents: raise ValueError('Output must not be within input')
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix='.intake-',dir=out.parent))
    try:
        raw=tmp/'raw'; raw.mkdir()
        if src.is_dir():
            for p in src.rglob('*'):
                if p.is_symlink(): raise ValueError('Symlink in source')
                if p.is_file():
                    rel=p.relative_to(src); safe_name(rel.as_posix()); dst=raw/rel; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,dst)
        elif src.is_file() and zipfile.is_zipfile(src): extract(src,raw)
        else: raise ValueError('Expected a directory or ZIP archive')
        files=[{'path':p.relative_to(raw).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(raw.rglob('*')) if p.is_file()]
        if not files: raise ValueError('No files imported')
        receipt={'source_id':source,'source':record,'status':'QUARANTINED_NOT_TRAINING_APPROVED','imported_at':datetime.now(timezone.utc).isoformat(),'archive_sha256':sha(src) if src.is_file() else None,'permission_evidence_sha256':sha(Path(permission)) if permission else None,'files':files}
        (tmp/'receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
        if out.exists(): raise FileExistsError(out)
        tmp.rename(out)
    except BaseException:
        shutil.rmtree(tmp,ignore_errors=True); raise
    return receipt

def main():
    p=argparse.ArgumentParser(); p.add_argument('source',choices=REGISTRY); p.add_argument('input',type=Path); p.add_argument('--out',type=Path,required=True); p.add_argument('--license-reviewed',action='store_true'); p.add_argument('--permission',type=Path); a=p.parse_args()
    r=ingest(a.source,a.input,a.out,a.license_reviewed,a.permission); print(f"{len(r['files'])} files imported to {a.out}; QUARANTINED")
if __name__=='__main__': main()
