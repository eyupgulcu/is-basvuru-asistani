import json,os,plistlib,shutil,sys,subprocess as sp
from pathlib import Path
app=Path(__file__).resolve().parents[2]
os.chdir(app)
home=Path.home()
data=app/'veri'
data.mkdir(exist_ok=True)
py=app/'.venv/bin/python'
scripts=app/'is-basvuru/scripts'
label='com.eyupgulcu.isbasvuru'
domain='gui/'+str(os.getuid())
plist=home/'Library/LaunchAgents'/(label+'.plist')
def run(*args):
    sp.run(args,check=True)
def yes(q):
    return input(q+' E/H ').strip().lower()=='e'
def detach():
    sp.run(['launchctl','bootout',domain+'/'+label],capture_output=True)
def schedule():
    plist.parent.mkdir(parents=True,exist_ok=True)
    spec={'Label':label,'ProgramArguments':[str(py),'-X','utf8',str(scripts/'baslat.py'),'gece'],
        'WorkingDirectory':str(app),'StartCalendarInterval':{'Hour':3,'Minute':30},
        'StandardOutPath':str(data/'launch.log'),'StandardErrorPath':str(data/'launch-error.log')}
    return plistlib.dumps(spec)
def uninstall():
    if plist.exists():
        detach()
        plist.unlink()
    for name in ['claude','codex']:
        flag=data/(name+'.ok')
        if flag.exists() and shutil.which(name):
            run(name,'mcp','remove',*(['--scope','user'] if name=='claude' else []),'eyupgulcu-is')
            flag.unlink()
    print('Zamanlama kaldırıldı. Kişisel veriler ve skill klasörleri korundu.')
def connect(name):
    if not shutil.which(name):
        package='@anthropic-ai/claude-code' if name=='claude' else '@openai/codex'
        if not shutil.which('npm') and shutil.which('brew') and yes('Node.js Homebrew ile kurulsun mu?'):run('brew','install','node')
        if shutil.which('npm') and yes(package+' npm ile kurulsun mu?'):run('npm','install','-g',package)
        if not shutil.which(name):
            print(name,'bulunamadı. CLI kurulduktan sonra kurulumu tekrarlayın.')
            return
    dest=home/('.claude' if name=='claude' else '.agents')/'skills/eyupgulcu-is'
    marker=dest/'eyupgulcu-kurulum.txt'
    if dest.exists() and not marker.exists():raise RuntimeError('Başka bir skill var: '+str(dest))
    dest.mkdir(parents=True,exist_ok=True)
    marker.write_text(str(app),encoding='utf8')
    shutil.copy2('is-basvuru/SKILL.md',dest)
    shutil.copytree('is-basvuru/references',dest/'references',dirs_exist_ok=True)
    flag=data/(name+'.ok')
    if not flag.exists():
        run(name,'mcp','add',*(['--scope','user'] if name=='claude' else []),'eyupgulcu-is','--',str(py),str(scripts/'kopru.py'))
        flag.write_text('ok')
    print('Giriş ve ilk kullanım için',name,'komutunu açın.')
def setup(test=False):
    facts=data/'facts.md'
    if not facts.exists():shutil.copy2('profil.md',facts)
    config=data/'ayarlar.json'
    if not config.exists() or (not test and yes('Tarama ayarları değişsin mi?')):
        cfg={'sehir':'İstanbul','roller':['AI engineer','junior software developer'],'bolumler':'AB','gemini':'','saat_araligi':30,'sorgu_siniri':30}
        if not test:
            cfg['sehir']=input('Şehir (İstanbul): ').strip() or cfg['sehir']
            cfg['roller']=[x.strip() for x in input('Roller (virgülle ayırın, Enter = AI ve yazılım): ').split(',') if x.strip()] or cfg['roller']
            cfg['bolumler']=input('A Türkiye, B uzaktan, C Avrupa, E açık panolar (AB): ').strip().upper() or 'AB'
            if set(cfg['bolumler'])-set('ABCE'):raise ValueError('Geçersiz bölüm')
            cfg['gemini']=input('İsteğe bağlı Gemini API model adı (Enter = yerel): ').strip()
        config.write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf8')
    run(py,scripts/'kopru.py','--test')
    run(py,scripts/'tarama.py','--demo')
    if test:
        assert plistlib.loads(schedule())['StartCalendarInterval']['Minute']==30
        return
    option=input('1 Claude Code, 2 Codex, 3 ikisi, 0 yalnız tarama: ').strip()
    if option in ('1','3'):connect('claude')
    if option in ('2','3'):connect('codex')
    if yes('Her gün saat 03.30 taraması kurulsun mu?'):
        spec=schedule()
        if plist.exists():detach()
        plist.write_bytes(spec)
        run('plutil','-lint',plist)
        run('launchctl','bootstrap',domain,plist)
        print('LaunchAgent hazır.')
    if yes('İlk tarama şimdi başlasın mı?'):run(py,scripts/'baslat.py','elle')
    print('Profil ve raporlar:',data)
    run('open',data)
if __name__=='__main__':
    if '--remove' in sys.argv:uninstall()
    else:setup('--test' in sys.argv)
