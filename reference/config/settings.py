import os,re
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent
SECRET_KEY=os.environ.get('DJANGO_SECRET_KEY','offline-fefo-key'); DEBUG=False; ALLOWED_HOSTS=['*']
INSTALLED_APPS=['django.contrib.auth','django.contrib.contenttypes','rest_framework','wms','reservations']; MIDDLEWARE=[]; ROOT_URLCONF='config.urls'; TEMPLATES=[]; WSGI_APPLICATION='config.wsgi.application'
DATABASE_URL=os.environ.get('DATABASE_URL','postgresql://wms:wms@127.0.0.1:55432/wms')
if os.environ.get('USE_SQLITE')=='1': DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':str(BASE_DIR/'sqlite-test.db')}}
else:
 m=re.match(r'postgres(?:ql)?://([^:@]+)(?::([^@]*))?@([^/:]+)(?::(\d+))?/([^?]+)',DATABASE_URL)
 if not m: raise RuntimeError('DATABASE_URL must be postgresql://...')
 user,password,host,port,name=m.groups(); DATABASES={'default':{'ENGINE':'django.db.backends.postgresql','NAME':name,'USER':user,'PASSWORD':password,'HOST':host,'PORT':port or '5432','CONN_MAX_AGE':0,'OPTIONS':{'application_name':'fefo-18717'}}}
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'; USE_TZ=True; TIME_ZONE='UTC'; REST_FRAMEWORK={'UNAUTHENTICATED_USER':None}
