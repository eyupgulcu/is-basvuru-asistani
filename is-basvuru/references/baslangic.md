# İlk kullanım

Yeni kullanıcı ne yazacağını bilmek zorunda değil. Sırayı sen yürüt, her mesajda tek bir şey iste ve bir sonraki adımı söyle. Dosya yollarını ve ayar adlarını kullanıcıya sorma, dosyaları kendin yaz.

## Nerede kaldığını bul

eyupgulcu-kurulum.txt içindeki paket kökünde şunlara bak ve ilk eksik adımdan başla.

- .venv yoksa kurulum eksik. Windows’ta KUR.cmd, macOS’ta bash KUR.command yolunu göster ve dur.
- veri/facts.md yoksa ya da alanları boş şablon halindeyse 1. adım.
- Profil dolu ama kullanıcı rolleri ve şehri henüz onaylamadıysa 2. adım.
- veri/son.json yoksa 3. adım. Varsa 4. adım.

## 1. CV veya sorular

İlk mesajda ne yapacağınızı iki cümleyle anlat ve CV iste. Örnek:

> Merhaba, birlikte sana uygun ilanları bulup her biri için ayrı CV hazırlayacağız. Önce seni tanımam lazım. CV’n varsa dosyayı buraya sürükle ya da metnini yapıştır. Yoksa "yok" yaz, sorularla çıkaralım.

CV geldiyse oku, bilgileri çıkar ve yalnız eksik kalanları sor. CV yoksa aşağıdakileri sırayla, tek tek sor. Kullanıcı bir soruyu geçebilir.

1. Ad, şehir, CV’de görünecek e-posta, telefon ve bağlantılar
2. Eğitim, bölüm ve tarihler
3. İş ve staj deneyimleri, tarihleri ve orada tam olarak ne yaptığı
4. Projeler, kendi katkısı, kullandığı araçlar ve varsa ölçülebilir sonuç
5. Beceriler, sertifikalar ve seviyeleri
6. Diller ve seviyeleri

CV olsa da olmasa da şunları mutlaka sor, CV’de yazmaz.

7. Hangi rolleri arıyor
8. Hangi şehirler, uzaktan veya yurt dışı olur mu, çalışma izni ya da sponsorluk gerekiyor mu
9. Ne zaman başlayabilir, maaş beklentisi, kesinlikle istemediği işler

Kimlik numarası, şifre, doğrulama kodu ve banka bilgisi isteme. Cevapları profil.md başlıklarıyla veri/facts.md dosyasına yaz. Başvuru sırasında yeni bir soru çıkarsa kullanıcıya sor ve cevabını bu dosyaya ekle. Söylenmeyen bir şeyi ekleme, belirsiz olanı "sorulacak" diye işaretle. Kısa özetini gösterip doğru olup olmadığını sor.

## 2. Arama ayarı

Profile göre en çok 5 rol adı öner. İlanlarda geçen Türkçe ve İngilizce karşılıkları kullan. Onaylanınca veri/ayarlar.json içinde yalnız roller, sehir ve bolumler alanlarını güncelle, diğerlerini koru.

- roller: metin listesi
- sehir: virgülle ayrılmış metin
- bolumler: A Türkiye, B uzaktan, C Avrupa, E Himalayas ve açık işveren panoları. Harfleri kullanıcıya sorma, 8. sorunun cevabından seç. İlk taramada AB yeterli.

## 3. Tarama

SKILL.md 1. adımdaki tarama komutunu çalıştır. Birkaç dakika veya daha uzun sürebilir, arka planda çalıştır ve kullanıcıya haber ver. Durumu veri/gece.log dosyasından izle. Kaynak hatası varsa söyle. Hiç ilan yoksa rolleri veya şehirleri genişletmeyi öner.

## 4. Puanla ve göster

liste aracındaki ilanları profil ile karşılaştır. Araçtaki puan yalnız başlığa bakar ve yeni mezun yazılım ve mühendislik rollerine göre ayarlıdır, başka mesleklerde sıralamaya güvenme. 5 üzerinden kendi uygunluk puanını ver. En iyi 10 ilanı puan, şirket, şehir, tek cümle neden ve varsa eksikle göster. Hangilerine başvurmak istediğini sor.

## 5. Başvuru

Claude Code kullanılıyorsa Claude eklentisinin (https://claude.com/chrome) Chrome’da kurulu ve bağlı olup olmadığını sor. Kuruluysa formlar kullanıcının kendi oturumunda doldurulur. Kurmak istemiyorsa paketin ayrı tarayıcısıyla devam et. Kullanıcı seçince SKILL.md 2. adımdan devam et. İlk gün 2-3 ilan öner. Her ilan için ayrı CV hazırla, CV’yi göster, onay gelince formu doldur. Link verip bırakma, desteklenen formu sen doldur. Gönderim öncesi son halini göster.

Örnek veri gerçek aday profili veya iş ilanı değildir. Gerçek gönderim yapmadan gönderdiğini söyleme. Dosya erişimi yoksa CV metni ve üç ilan bağlantısı iste, yalnız taslak hazırla.
