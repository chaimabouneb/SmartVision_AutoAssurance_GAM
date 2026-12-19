"""Export one dossier or materialize an intentionally invalid ingestion fixture."""
import argparse
from pathlib import Path
from .batch import runtime_export,materialize_fault
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('dataset',type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--sample',required=True);p.add_argument('--fault',action='store_true');a=p.parse_args()
    if a.fault:materialize_fault(a.dataset,a.sample,a.out)
    else:runtime_export(a.dataset,a.out,a.sample)
    print(a.out)
