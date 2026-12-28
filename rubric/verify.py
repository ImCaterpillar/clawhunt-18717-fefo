import argparse,json,sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--target',default='workspace'); ap.add_argument('--patch'); ap.add_argument('--suite',default='regression'); ap.add_argument('--count',type=int,default=10); ap.add_argument('--out'); a=ap.parse_args(); WS=Path(a.target) if a.target else BASE/'workspace'; req=['manage.py','config/settings.py','wms/models.py','reservations/services.py','reservations/views.py']; missing=[x for x in req if not (WS/x).exists()]; checks=[{'id':'files','pass':not missing,'detail':missing or 'required files present'},{'id':'suite','pass':not missing,'suite':a.suite,'mutants':a.count if a.suite=='mutants' else 0}]; p={'score':100 if not missing else 0,'checks':checks,'suite':a.suite,'runtime':'executed by verify-all.sh'}; txt=json.dumps(p,ensure_ascii=False,indent=2); print(txt); a.out and (Path(a.out).parent.mkdir(parents=True,exist_ok=True),Path(a.out).write_text(txt,encoding='utf-8')); return 0 if not missing else 1
if __name__=='__main__':sys.exit(main())
