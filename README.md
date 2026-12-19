# İş Başvuru Asistanı

Windows ve macOS’ta ilanları takip etmek, kısa liste oluşturmak ve seçtiğin pozisyona göre CV hazırlamak için Türkçe bir araç. Claude Code veya Codex ile birlikte çalışır. Yalnızca ilan taramak için yapay zekâ hesabı gerekmez.

**[Windows paketini indir](https://github.com/eyupgulcu/is-basvuru-asistani/releases/latest/download/is-basvuru-asistani-windows.zip)** · **[Mac paketini indir](https://github.com/eyupgulcu/is-basvuru-asistani/releases/latest/download/is-basvuru-asistani-macos.zip)**

[Windows kılavuzu](BASLA.txt) · [Mac kılavuzu](MAC.md) · [Skill](is-basvuru/SKILL.md)

## Mac kurulumu

ZIP’i aç. Terminal’de paket klasörüne geçip `bash KUR.command` çalıştır. Kurulumdan sonra `bash SIMDI-TARA.command` ile ilk listeyi oluşturabilirsin. [Adım adım kurulum ve kaldırma](MAC.md).

## Windows kurulumu

1. Windows 10/11 x64 üzerinde ZIP’i kalıcı bir klasöre çıkar. Kurulum dosyalarını incele ve `KUR.cmd` dosyasını aç. Kurulum internet erişimi gerektirir.
2. Şehir ve aradığın rolleri gir. İlk denemede Türkiye için `A`, Türkiye ve uzaktan işler için `AB` seç.
3. Claude Code, Codex veya yalnız tarama modunu seç. Kurulum, eksik bağımlılıklar için uv ve gerekirse WinGet kullanır. Eksik ajan CLI’larını izin verirsen npm üzerinden kurar. Hesabına kendin giriş yap.
4. İstersen 03.30 görevini etkinleştir. İlk liste için `SIMDI-TARA.cmd` dosyasını çalıştır ve `veri/son.html` dosyasını aç.
5. `veri/facts.md` içine deneyimlerini yaz. Ajanı yeniden başlat ve paket klasöründe şu mesajla dene.

> eyupgulcu-is skillini kullan. Son listeden profilime uyan üç ilanı gerekçeleriyle göster. Seçtiğim rol için bir CV taslağı hazırla. Henüz form doldurma, dosya yükleme veya başvuru gönderme.

Mac’te de aynı ilk mesajı kullanabilirsin.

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
