# 🌤️ Bulut Tabanlı Çok Kullanıcılı Hava Durumu ve Kıyafet Öneri Botu

Türkiye'nin 81 ili için günlük sabah ve akşam hava tahminlerini analiz ederek kullanıcılara Telegram üzerinden kişiselleştirilmiş kıyafet önerileri gönderen, tamamen sunucusuz (serverless) ve otomatize edilmiş bildirim sistemi.

🔗 **Canlı Kayıt Sayfası (GitHub Pages):** `https://budakali.github.io/cloud-weather-bot/`

---

## 🏗️ Sistem Mimarisi ve Veri Akışı

Proje, geleneksel bir sunucu kiralamaya gerek duymadan bulut tabanlı servislerin entegrasyonu ile çalışır:

1. **Ön Yüz (GitHub Pages - `index.html`):** Kullanıcıların Telegram `Chat ID` bilgisini girip 81 il arasından tek bir şehir seçerek kayıt olduğu statik web arayüzü.
2. **Kayıt ve Veri Katmanı (Google Apps Script & Google Sheets):** Formdan `POST` isteği ile gelen kullanıcı kayıtlarını Google E-Tablo üzerine işler; bot çalıştığında `GET` isteği üzerinden güncel kullanıcı listesini JSON formatında sunar.
3. **Zamanlayıcı ve Çalıştırma Ortamı (GitHub Actions - `scheduler.yml`):** Her sabah Türkiye saati ile **07:30**'da (`cron: "30 4 * * *"`) otomatik olarak tetiklenir. Hassas anahtarları GitHub Repository Secrets üzerinden güvenle okuyarak Python betiğini çalıştırır.
4. **İş Mantığı ve Bildirim (Python `bot.py` & OpenWeatherMap & Telegram API):** Kayıtlı şehirlerin sabah ve akşam sıcaklık farkı ile yağış ihtimalini değerlendirir, kural tabanlı kıyafet önerisi üretir ve Telegram Bot API üzerinden ilgili kullanıcıya iletir.

### Kullanılan Teknolojiler
* **Ön Yüz:** HTML5, CSS3, JavaScript (`Fetch API`)
* **Arka Plan ve Otomasyon:** Python 3, `requests`, GitHub Actions
* **Veri ve Entegrasyon:** Google Apps Script, Google Sheets
* **Harici API'ler:** OpenWeatherMap 5-Day / 3-Hour Forecast API, Telegram Bot API

---

## 🚀 Kullanıcılar İçin Kullanım Adımları

Günlük hava durumu ve kıyafet bildirimi almak için aşağıdaki 3 adımı takip edin:

1. **Botu Başlatın:** Telegram uygulamasında `@KiyafetOneri_Bot` botunu açın ve **`/start`** komutunu gönderin *(Telegram güvenlik kuralları gereği botun size ilk mesajı atabilmesi için zorunludur)*.
2. **Chat ID Öğrenin:** Telegram'da `@userinfobot` hesabına herhangi bir mesaj göndererek size ait sayısal **Chat ID** numarasını alın.
3. **Kaydınızı Tamamlayın:** [Kayıt Formunu](https://<kullanici-adin>.github.io/<depo-adin>/) açın, **Chat ID** bilginizi girin, tahmin almak istediğiniz **ili** seçin ve kaydedin.

---

## 📂 Proje Dosya Yapısı

```text
├── index.html                      # GitHub Pages üzerinde yayınlanan kayıt formu
├── bot.py                          # Hava durumu verisini çeken ve Telegram bildirimi gönderen betik
├── .github/
│   └── workflows/
│       └── scheduler.yml           # Günlük cron zamanlayıcısı ve manuel tetikleme iş akışı
└── README.md                       # Proje dokümantasyonu
