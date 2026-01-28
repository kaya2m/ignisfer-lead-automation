# Ignisfer Lead Automation

## Proje Yapısı

```
ignisfer-lead-automation/
├── run.py                    # Ana çalıştırma scripti
├── requirements.txt           # Python bağımlılıkları
├── .env.example              # Ortam değişkenleri şablonu
├── README.md                 # Proje dokümantasyonu
├── alembic.ini               # Database migration konfigürasyonu
├── app/                      # Ana uygulama kodu
│   ├── cli.py               # CLI arayüzü
│   ├── config.py            # Konfigürasyon yönetimi
│   ├── db.py                # Database bağlantısı
│   ├── models.py            # SQLAlchemy modelleri
│   ├── api/                 # FastAPI endpoint'leri
│   │   ├── main.py         # API uygulaması
│   │   └── routes.py       # API route'ları
│   ├── repositories/        # Veri erişim katmanı
│   │   ├── base_repository.py
│   │   └── lead_repository.py
│   ├── services/            # İş mantığı katmanı
│   │   ├── discovery/       # İşletme keşfi
│   │   │   ├── base_discovery.py
│   │   │   ├── google_places.py
│   │   │   └── web_search.py
│   │   ├── enrichment/      # Bilgi zenginleştirme
│   │   │   ├── base_enrichment.py
│   │   │   ├── email_extractor.py
│   │   │   └── contact_info.py
│   │   └── email/           # E-posta gönderimi
│   │       ├── base_email.py
│   │       ├── smtp_adapter.py
│   │       ├── resend_adapter.py
│   │       └── templates.py
│   └── utils/               # Yardımcı fonksiyonlar
│       ├── validators.py
│       ├── rate_limiter.py
│       └── helpers.py
├── tests/                   # Unit testler
├── templates/               # E-posta şablonları
└── alembic/                 # Database migration'ları
    ├── versions/
    │   └── 001_initial_migration.py
    └── script.py.mako
```

## Hızlı Başlangıç

1. **Kurulum**
```bash
cd ignisfer-lead-automation
pip install -r requirements.txt
cp .env.example .env  # ve .env dosyasını düzenle
```

2. **Kullanım**
```bash
# İşletme keşfi
python run.py discover --cities "Istanbul,Ankara" --categories "kamping,karavan"

# Bilgi zenginleştirme
python run.py enrich --limit 100

# E-posta gönderimi
python run.py outreach --limit 50

# Durum gösterimi
python run.py status
```

3. **API Sunucusu**
```bash
uvicorn app.api.main:app --reload --port 8000
```

Proje tamamen kuruluma hazır!