# macOS kurulumu

[Mac paketini indir](https://github.com/eyupgulcu/is-basvuru-asistani/releases/latest/download/is-basvuru-asistani-macos.zip). ZIP’i aç ve klasörü sakla. Önce `KUR.command` içeriğini incele. Kurulum kullanıcı hesabında çalışır. İnternet ve güncel bir macOS gerekir.

1. Terminal’i aç. `cd ` yazıp sonunda boşluk bırak, açtığın klasörü Terminal’e sürükle ve Enter’a bas.
2. `bash KUR.command` çalıştır. Homebrew varsa kurucu eksik uv aracını onayla kurabilir. İkisi de yoksa önce [uv kur](https://docs.astral.sh/uv/getting-started/installation/). Kurucu Python 3.12, paketler ve Playwright Chromium’u indirir. macOS bir izin uyarısı verirse yalnızca kaynağını doğruladığın işlemleri onayla.
3. Claude Code, Codex veya yalnız tarama için seçim yap. Claude Code veya Codex seçersen şehir ve rolleri asistan ilk sohbette sorar. 0 seçersen kurulum sorar, ilk seferde AB gir. A Türkiye, B uzaktan işler, C Avrupa, E Himalayas ve açık işveren panolarıdır. Yalnız izin verilen kaynakları kullan. Tarama başarısı kaynakların erişilebilirliğine bağlıdır.
4. Seçtiğin CLI eksikse kurucu npm ile yüklemeyi teklif eder. Node kurulu değilse Homebrew gerekebilir. Hesabında kendin oturum aç. Kurulumu tekrar çalıştırabilirsin.
5. İstersen günlük 03.30 yerel taramasına onay ver. Makine açık ve kullanıcı oturumu etkin olmalı. macOS uyku veya kapalı olma nedeniyle çalışmayı erteleyebilir veya kaçırabilir. Gece görevi asla form doldurmaz ve göndermez.
6. "Asistan şimdi açılsın mı?" sorusuna `E` de. Asistan önce CV’ni ister, yoksa sorular sorar, sonra ilanları tarayıp puanlar. Prompt yazman gerekmez. [İlk açılışta ne olur](README.md#ilk-açılışta-ne-olur). Yalnız tarama modunda açılan klasörde `son.html` dosyasına bak.

## Komutlar

ZIP’ten çıkan klasörde şu komutları çalıştırabilirsin.

- `bash BASLAT.command` asistanı açar ve kaldığın yerden yönlendirir.
- `bash SIMDI-TARA.command` hemen tarar.
- `bash TEST.command` örnek formu doldurur, PDF üretir ve sahte forma yükler. İşverene göndermez.
- `open "$HOME/Library/Application Support/eyupgulcu-is/veri"` profil ve raporlarını açar.
- `launchctl print "gui/$(id -u)/com.eyupgulcu.isbasvuru"` gece görevini gösterir.
- `bash KALDIR.command` zamanlamayı ve erişilebilen CLI bağlantılarını kaldırır. Kişisel dosyaları ve skill kopyalarını silmez.

Yerel çalışma klasörü `~/Library/Application Support/eyupgulcu-is`. Kaldırma sonrasında kendi belgelerini yedekleyip istersen bu klasörü, `~/.agents/skills/eyupgulcu-is` ve `~/.claude/skills/eyupgulcu-is` kopyalarını silebilirsin. Oturum bilgileri içerdiği için veri klasörünü paylaşma.

## Gemini

Varsayılan puanlama yereldir. Yalnız model adı ve EYUPGULCU_GEMINI_KEY ortam değişkeni varsa Gemini API kullanılır. Terminal ortam değişkenleri LaunchAgent’a otomatik aktarılmaz. Bu durumda gece raporu yerel puanlarla devam eder. Anahtarı depoya, ayar dosyasına veya plist içine yazma.

## Test sınırları

Otomatik test, yalıtılmış ortamda paket kurulumu, tarayıcı, örnek form, PDF ve görev tanımını kontrol eder. Oturum açma, gerçek bir işverenin formu, macOS onay penceresi ve gece saatinde çalışma kendi cihazında doğrulanmalıdır.
