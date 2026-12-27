# İş Başvuru Asistanı

Windows ve macOS’ta ilanları takip etmek, kısa liste oluşturmak ve seçtiğin pozisyona göre CV hazırlamak için Türkçe bir araç. Claude Code veya Codex ile birlikte çalışır. Yalnızca ilan taramak için yapay zekâ hesabı gerekmez.

**[Windows paketini indir](https://github.com/eyupgulcu/is-basvuru-asistani/releases/latest/download/is-basvuru-asistani-windows.zip)** · **[Mac paketini indir](https://github.com/eyupgulcu/is-basvuru-asistani/releases/latest/download/is-basvuru-asistani-macos.zip)**

[Windows kılavuzu](BASLA.txt) · [Mac kılavuzu](MAC.md) · [Skill](is-basvuru/SKILL.md)

## Mac kurulumu

ZIP’i aç. Terminal’de paket klasörüne geçip `bash KUR.command` çalıştır. Kurulum bitince asistan açılır. Sonraki günlerde `bash BASLAT.command` kullan. [Adım adım kurulum ve kaldırma](MAC.md).

## Windows kurulumu

1. Windows 10/11 x64 üzerinde ZIP’i kalıcı bir klasöre çıkar. Kurulum dosyalarını incele ve `KUR.cmd` dosyasını aç. Kurulum internet erişimi gerektirir.
2. Claude Code, Codex veya yalnız tarama modunu seç. Kurulum, eksik bağımlılıklar için uv ve gerekirse WinGet kullanır. Eksik ajan CLI’larını izin verirsen npm üzerinden kurar. Hesabına kendin giriş yap.
3. İstersen 03.30 görevini etkinleştir.
4. "Asistan şimdi açılsın mı?" sorusuna `E` de. Sonraki günlerde `BASLAT.cmd` dosyasını aç.

Yalnız tarama modunda şehir ve rolleri kurulum sorar. Listeyi `SIMDI-TARA.cmd` oluşturur, `veri/son.html` dosyasında görürsün.

## İlk açılışta ne olur?

Komut veya prompt yazman gerekmez, asistan sırayla yönlendirir.

1. CV’ni ister. CV’n yoksa eğitim, deneyim ve projelerini tek tek sorar.
2. Aradığın rolleri, şehirleri ve şartlarını sorar, aramayı buna göre ayarlar.
3. İlanları tarar, profiline göre puanlar ve en uygunlarını nedenleriyle gösterir.
4. Seçtiğin her ilan için ayrı CV hazırlar ve başvuru formunu tarayıcıda doldurur. Claude Code kullanıyorsan [Claude eklentisi](https://claude.com/chrome) ile kendi Chrome’unda çalışır, yoksa paketin ayrı tarayıcısını kullanır. Giriş gereken yerde durur, girişi sen yaparsın. LinkedIn Kolay Başvuru ve birçok şirket formu desteklenir.
5. Göndermeden önce sana gösterir ve onayını ister.

Eski sürümü kullanıyorsan yeni dosyaları aynı klasörün üzerine çıkar ve kurulumu bir kez daha çalıştır. `veri/` klasörün korunur.

## Nasıl çalışır?

- JobSpy ve seçilen açık ilan kaynaklarından gelen kayıtlar yerel olarak tekilleştirilir. Örnek puanlar yeni mezun yazılım ve mühendislik profillerine göre ayarlanmıştır. Yanlış eşleşmeler olabilir.
- Gece görevi **başvuru göndermez**. Kullanıcı oturumu açık olmalıdır. Bilgisayar uykudaysa kaçırılan görev uygun olduğunda denenir.
- İsteğe bağlı Gemini yorumu için model kodu ve kullanıcı ortam değişkeni `EYUPGULCU_GEMINI_KEY` gerekir. İlk 25 ilanın başlığı, şirketi, konumu ve hedef roller Google’a iletilir. API kullanımı ücretli olabilir.
- Tarayıcı köprüsü ayrı bir profil açar. İzin verdiğin PDF yüklemesi veya alan doldurma bile siteye veri aktarabilir. Düğmelere basmadan önce yerel onay istenir. Giriş, doğrulama ve mülakatlar kullanıcıya aittir. Platform kurallarına uy. Her form desteklenmez.

## Kontrol ve gizlilik

`TEST.cmd` yerel örnek formu ve PDF akışını dener. `KALDIR.cmd` görevi ve erişilebilen ajan bağlantılarını kaldırır. Kişisel dosyalar korunur. Mac’te aynı işlemler için `bash TEST.command` ve `bash KALDIR.command` kullan.

**Kurulmuş klasörü paylaşma.** CV, takip kayıtları ve tarayıcı oturumu `veri/` altında kalır. Ajanın okuyabildiği belgeler, seçtiğin yapay zekâ hizmeti tarafından işlenebilir. Her başvuruda CV ve yanıtları gözden geçir.

Sorun bildirirken ekran görüntülerinden kişisel bilgileri ve bağlantılardaki özel kodları temizle.

[eyupgulcu](https://github.com/eyupgulcu)
