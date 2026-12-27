param([string]$Mode="kur")
$ErrorActionPreference='Stop'
[Console]::OutputEncoding=[System.Text.Encoding]::UTF8
Set-Location -LiteralPath $PSScriptRoot
$env:PYTHONUTF8="1"
$root=$PSScriptRoot
$python=Join-Path $root '.venv\Scripts\python.exe'
$script=Join-Path $root 'is-basvuru\scripts'
$data=Join-Path $root 'veri'
$bridge=Join-Path $script 'kopru.py'
$task="eyupgulcu-Is-0330-"+$env:USERNAME
$codex=Get-Command codex.cmd,codex.exe -ErrorAction SilentlyContinue | Select-Object -First 1
$claude=Get-Command claude.exe,claude.cmd -ErrorAction SilentlyContinue | Select-Object -First 1
function Invoke-Checked([string]$exe,[string[]]$parameters) {
    & $exe @parameters
    if($LASTEXITCODE -ne 0){throw "İşlem tamamlanamadı ($LASTEXITCODE) $exe"}
}
function Register-BasvuruTask([string]$name,[string]$exe,[string]$file) {
    $action=New-ScheduledTaskAction -Execute $exe -Argument ('-X utf8 "'+$file+'" gece') -WorkingDirectory $root
    $trigger=New-ScheduledTaskTrigger -Daily -At '03:30'
    $settings=New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 2) -MultipleInstances IgnoreNew
    $who=[System.Security.Principal.WindowsIdentity]::GetCurrent().Name
    $principal=New-ScheduledTaskPrincipal -UserId $who -LogonType Interactive -RunLevel Limited
    Register-ScheduledTask -Action $action -Trigger $trigger -Settings $settings -Principal $principal -TaskName $name -Description "eyupgulcu yerel iş taraması" -Force | Out-Null
}
if($Mode -eq 'kaldir'){
    $existing=Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue
    if($existing -and $existing.Actions.WorkingDirectory -eq $root){Unregister-ScheduledTask -TaskName $task -Confirm:$false}
    if($codex -and (Test-Path "$data\codex.ok")){& $codex.Source mcp remove eyupgulcu-is}
    if($claude -and (Test-Path "$data\claude.ok")){& $claude.Source mcp remove -s user eyupgulcu-is}
    Write-Host "Görev ve erişilebilen bağlantılar kaldırıldı. Kişisel dosyalar ve skill klasörleri korunuyor. Bkz. BASLA.txt"
    exit
}
function Start-Asistan {
    $agent=if($claude -and (Test-Path "$data\claude.ok")){$claude}elseif($codex -and (Test-Path "$data\codex.ok")){$codex}
    if(!$agent){throw "Bağlı Claude Code veya Codex bulunamadı. Önce KUR.cmd dosyasını açıp 1, 2 veya 3 seçin."}
    & $agent.Source "eyupgulcu-is skillini kullan ve beni adim adim yonlendir"
}
if($Mode -eq 'basla'){Start-Asistan;exit}
if($Mode -eq 'tara'){Invoke-Checked $python @("$script\baslat.py","elle");exit}
if($Mode -eq 'test'){Invoke-Checked $python @("$script\kopru.py","--test");Invoke-Checked $python @("$script\tarama.py","--demo");exit}
Write-Host "eyupgulcu | İş başvuru sistemi" -ForegroundColor Magenta
Write-Host "Bu klasör kalıcı olmalı. Kendi Python ortamı, tarayıcı profili ve gece görevi kurulur."
Write-Host "Gece görevi ilan arar. Başvuru göndermez. Kullanım şartlarına uygun kaynakları seçin."
if((Read-Host "Devam edilsin mi? E/H") -ne 'e'){exit}
$uv=Get-Command uv.exe -ErrorAction SilentlyContinue
if(!$uv){
    if(!(Get-Command winget.exe -ErrorAction SilentlyContinue)){throw 'Önce uv kurun. BASLA.txt dosyasına bakın.'}
    Invoke-Checked "winget.exe" @("install","--id","astral-sh.uv","-e","--scope","user","--source","winget")
    $env:Path+=";$env:LOCALAPPDATA\Microsoft\WinGet\Links"
    $uv=Get-Command uv.exe -ErrorAction SilentlyContinue
    if(!$uv){throw "Pencereyi kapatıp KUR.cmd dosyasını yeniden açın."}
}
if(!(Test-Path $python)){Invoke-Checked $uv.Source @("venv","--python","3.12",".venv")}
Invoke-Checked $uv.Source @("pip","sync","--python",$python,"requirements.txt")
New-Item -Force -ItemType Directory $data | Out-Null
if(!(Test-Path "$data\facts.md")){Copy-Item "$root\profil.md" "$data\facts.md"}
$targets=Read-Host "1 Claude Code, 2 Codex, 3 ikisi, 0 sadece tarama"
if($targets -notin '0','1','2','3'){throw '0, 1, 2 veya 3 seçin'}
if($targets -ne '0'){
    # Şehir ve rolleri asistan ilk sohbette CV'den ve cevaplardan yazar.
    if(!(Test-Path "$data\ayarlar.json")){
        @{sehir="İstanbul";roller=@("AI engineer","junior software developer");bolumler="AB";saat_araligi=30;sorgu_siniri=30;gemini=""} | ConvertTo-Json | Set-Content -Encoding UTF8 "$data\ayarlar.json"
    }
}elseif(!(Test-Path "$data\ayarlar.json") -or (Read-Host "Ayarları yeniden seç? E/H") -eq 'e'){
    $city=Read-Host "Türkiye içi hedef şehir (Enter = İstanbul)"
    if(!$city){$city="İstanbul"}
    $roles=Read-Host "Virgülle ayırarak roller (Enter = AI engineer, junior software developer)"
    if(!$roles){$roles="AI engineer,junior software developer"}
    $sections=Read-Host "A Türkiye, B uzaktan, C Avrupa, E Himalayas ve ATS. Örnek ABCE (Enter = AB)"
    if(!$sections){$sections="AB"}
    if($sections -notmatch '^[ABCE]+$'){throw "Bölümler ABCE harfleriyle seçilir"}
    $list=@($roles.Split(',') | ForEach-Object {$_.Trim()} | Where-Object {$_})
    if(!$list.Count){throw "Rol girilmeli"}
    $gemini=Read-Host "İsteğe bağlı Gemini API model kodu (Enter = yalnız yerel puanlama)"
    @{sehir=$city;roller=$list;bolumler=$sections.ToUpper();saat_araligi=30;sorgu_siniri=30;gemini=$gemini} | ConvertTo-Json | Set-Content -Encoding UTF8 "$data\ayarlar.json"
}
if(!(Test-Path "$env:ProgramFiles\Google\Chrome\Application\chrome.exe") -and !(Test-Path "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe")){
    Invoke-Checked $python @("-m","playwright","install","chromium")
}
Invoke-Checked $python @("$script\kopru.py","--test")
Invoke-Checked $python @("$script\tarama.py","--demo")
$missing=@()
if($targets -in '1','3' -and !$claude){$missing+='@anthropic-ai/claude-code'}
if($targets -in '2','3' -and !$codex){$missing+='@openai/codex'}
if($missing.Count -gt 0 -and (Read-Host "Eksik CLI paketleri ($missing) npm ile, gerekirse Node.js LTS de WinGet ile kurulsun mu? E/H") -eq 'e'){
    if(!(Get-Command npm.cmd -ErrorAction SilentlyContinue)){
        Invoke-Checked "winget.exe" @("install","--id","OpenJS.NodeJS.LTS","-e","--source","winget")
        $env:Path+=";$env:ProgramFiles\nodejs"
    }
    foreach($pkg in $missing){Invoke-Checked "npm.cmd" @("install","-g",$pkg)}
    $env:Path+=";$env:APPDATA\npm"
    $codex=Get-Command codex.cmd,codex.exe -ErrorAction SilentlyContinue | Select-Object -First 1
    $claude=Get-Command claude.exe,claude.cmd -ErrorAction SilentlyContinue | Select-Object -First 1
}
if($targets -in '2','3'){
    $codexPath=if($env:CODEX_HOME){$env:CODEX_HOME}else{Join-Path $HOME '.codex'}
    New-Item -ItemType Directory -Force -Path $codexPath | Out-Null
}
function Install-LocalSkill([string]$folder){
    $dest=Join-Path $folder 'eyupgulcu-is'
    if((Test-Path $dest) -and !(Test-Path "$dest\eyupgulcu-kurulum.txt")){throw "Aynı adlı başka skill var. $dest"}
    New-Item -ItemType Directory -Force $dest | Out-Null
    $root | Set-Content -Encoding utf8 "$dest\eyupgulcu-kurulum.txt"
    Copy-Item "$root\is-basvuru\SKILL.md" $dest -Force
    Copy-Item "$root\is-basvuru\references" $dest -Recurse -Force
}
if($targets -in '1','3'){
    Install-LocalSkill "$HOME\.claude\skills"
    if($claude){
        if(!(Test-Path "$data\claude.ok")){
            Invoke-Checked $claude.Source @("mcp","add","--scope","user","eyupgulcu-is","--",$python,$bridge)
            'ok' | Set-Content "$data\claude.ok"
        }
    }else{Write-Warning "Claude Code CLI bulunamadı. Kurup KUR.cmd dosyasını tekrar açın."}
}
if($targets -in '2','3'){
    Install-LocalSkill "$HOME\.agents\skills"
    if($codex){
        if(!(Test-Path "$data\codex.ok")){
            Invoke-Checked $codex.Source @("mcp","add","eyupgulcu-is","--",$python,$bridge)
            'ok' | Set-Content "$data\codex.ok"
        }
    }else{Write-Warning "Codex CLI bulunamadı. Kurup tekrar açın veya BASLA.txt dosyasına bakın."}
}
if((Read-Host "Her gün 03.30 taraması kurulsun mu? E/H") -eq 'e'){
    Register-BasvuruTask $task "$root\.venv\Scripts\pythonw.exe" "$script\baslat.py"
    Write-Host "Görev hazır: $task"
}
if(($targets -in '1','3' -and (Test-Path "$data\claude.ok")) -or ($targets -in '2','3' -and (Test-Path "$data\codex.ok"))){
    Write-Host "Kurulum bitti. Asistan önce CV'ni ister, sonra ilanları tarar. Daha sonra açmak için BASLAT.cmd"
    if((Read-Host "Asistan şimdi açılsın mı? E/H") -eq 'e'){Start-Asistan}
    exit
}
Write-Host "Test listesi veri\ornek.html."
if((Read-Host "Şimdi ilk taramayı yap? E/H") -eq 'e'){Invoke-Checked $python @("$script\baslat.py","elle")}
