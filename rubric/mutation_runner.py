import json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REF=ROOT/'reference'; SERVICE='reservations/services.py'
MUTATIONS=[
 ('remove_expiry_filter',"available_qty__gt=0,expires_at__gt=timezone.now()","available_qty__gt=0"),
 ('reverse_fefo',"order_by('expires_at','batch_code')","order_by('-expires_at','batch_code')"),
 ('skip_idempotency_replay','if existing:','if False and existing:'),
 ('disable_idempotency_conflict',"raise Conflict('idempotency key reused with different request')","return existing,False"),
 ('drop_tenant_sku_filter','filter(id=sku_id,tenant_id=tenant_id)','filter(id=sku_id)'),
 ('skip_release_accounting','line.released_qty+=take','line.released_qty+=0'),
 ('skip_fulfill_accounting','line.fulfilled_qty+=take','line.fulfilled_qty+=0'),
 ('allow_insufficient_inventory','if remaining: raise Conflict','if False and remaining: raise Conflict'),
 ('ignore_batch_available','take=min(remaining,b.available_qty)','take=remaining'),
 ('drop_outbox_event',"OutboxEvent.objects.create(reservation=r,event_type='reservation.created'","OutboxEvent.objects.create(reservation=r,event_type='reservation.created',payload={}) #"),
]
def main():
 out=[]
 for name,old,new in MUTATIONS:
  with tempfile.TemporaryDirectory(prefix='fefo-mutant-') as td:
   dst=Path(td); shutil.copytree(REF,dst/'reference'); f=dst/'reference'/SERVICE; s=f.read_text();
   if old not in s: out.append({'name':name,'replacement':False,'caught':False,'detail':'pattern missing'}); continue
   f.write_text(s.replace(old,new,1)); env=os.environ.copy(); env['PYTHONPATH']=str(dst/'reference'); env['DJANGO_SETTINGS_MODULE']='config.settings';
   r=subprocess.run([sys.executable,'manage.py','test','reservations.tests','-v','0'],cwd=dst/'reference',env=env,text=True,capture_output=True,timeout=120); caught=r.returncode!=0; out.append({'name':name,'replacement':True,'caught':caught,'returncode':r.returncode,'tail':'\n'.join((r.stdout+r.stderr).splitlines()[-3:])})
 print(json.dumps({'mutants':len(out),'caught':sum(x['caught'] for x in out),'results':out},ensure_ascii=False,indent=2)); return 0 if all(x['replacement'] and x['caught'] for x in out) else 1
if __name__=='__main__': sys.exit(main())
