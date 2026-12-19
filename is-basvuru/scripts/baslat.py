import sys,subprocess,datetime
from pathlib import Path
p=Path(__file__).resolve()
d=p.parents[2]/'veri'
with (d/'gece.log').open('a',encoding='utf8') as log:
    print(datetime.datetime.now(),'başladı',file=log,flush=True)
    code=subprocess.call([str(Path(sys.executable).with_name('python.exe')) if sys.platform=='win32' else sys.executable,'-X','utf8','-u',str(p.with_name('tarama.py'))],stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    print(datetime.datetime.now(),'sonuç',code,file=log)
if 'elle' in sys.argv:print('Sonuç kodu',code,'| veri/son.html ve veri/gece.log')
sys.exit(code)
