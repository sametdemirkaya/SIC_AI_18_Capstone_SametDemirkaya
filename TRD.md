# TRD — Teknik Gereksinimler

> Nasıl yapılacak? `INTENT.md` (ne ve neden) ile `DESIGN.md` (arayüz ve deneyim) kararlarının teknik karşılığı. Çelişkide teknik ayrıntıda **TRD.md** kazanır; kapsamda INTENT, arayüzde DESIGN kazanır (CLAUDE.md → Çelişki sırası).
> Durum: **ONAYLANDI v1.2** (v1.1: Faz 7B model revizyonu — 4 dakika tabanlı özellik, davranış testli seçim, sıcaklıklı skor, kullanım miktarına göre profiller; K-78–K-81. v1.2: gece özelliği çıktı, 3 özellik; adaylara varyans tabanı eklendi; YouTube geri düşüşü ≤ %1; K-84) · Kaynak: INTENT v1.2, DESIGN v1.5, CLAUDE v1.2, MEMORY v1.0

## 1. Sistem Mimarisi

**İlke:** Ağır iş çevrimdışı yapılır, sunucu yalnızca hazır modeli kullanır. Sunucuda ham veri ve eğitim kodu bulunmaz.

```
[Çevrimdışı, geliştirici bilgisayarı]                         [Render, tek Docker servisi]
LSApp-main/lsapp.tsv.gz                                       FastAPI (uvicorn)
   │  pipeline/  (yükle → birleştir → oturum → böl → özellik   ├── /            → web/index.html
   │              → dönüştür → GMM → doğrula → dışa aktar)    ├── /static/*    → web/ (CSS, JS, Chart.js)
   ▼                                                          ├── /api/*       → app/api.py
artifacts/  (model, özet, test pencereleri; repoya commit) ──► └── açılışta artifacts/ belleğe yüklenir
```

- **Tek servis:** FastAPI hem `/api/*` JSON uç noktalarını hem `web/` klasöründeki statik arayüzü sunar. CORS gerekmez, derleme adımı yoktur.
- **Durumsuz sunucu:** Sunucu oturum tutmaz. Canlı Akış bir zaman noktası sorar. Sandbox'ın durumu (seçilen profil ve eklenen kullanım adımları) tarayıcıda tutulur ve her istekte gönderilir. Bu sayede Render ücretsiz planda yeniden başlasa da hiçbir şey kaybolmaz.
- **Ortak kod:** Özellik hesabı ve What-If motoru `app/scoring.py` dosyasında durur. `pipeline/` aynı modülü içe aktarır. Böylece eğitimde ve sunucuda **aynı formül** çalışır.
- **Frontend:** `web/index.html`, `web/styles.css` ve `web/app.js` dosyalarından oluşur. Sekme değişimi JS ile yapılır, tek sayfadır. DESIGN token'ları `styles.css` içinde CSS değişkeni olarak tanımlanır. Grafikler Chart.js ile çizilir. Chart.js **repoya dahil edilir** (`web/vendor/chart.umd.min.js`, tek dosya); demo bir CDN'e bağlı kalmaz. Dosya kodlama başlarken kullanıcı onayıyla bir kez indirilir.

**Klasör yapısı**

```
app/            main.py (uygulama, statik dosyalar) · api.py (uç noktalar) · schemas.py (pydantic)
                scoring.py (özellikler, risk, What-If) · artifacts.py (açılışta yükleme)
web/            index.html · styles.css · app.js · vendor/chart.umd.min.js
pipeline/       load.py · build_windows.py · train.py · export.py      ← sunucuya gitmez
artifacts/      model.joblib · meta.json · model_summary.json · live/<user_id>.json · profiles.json
notebooks/      eda.ipynb                                               ← sunucuya gitmez
tests/          test_*.py
config.py       sabitler (pencere, eşik, ufuk, seed, saat farkı, kategori eşlemesi)
Dockerfile · .dockerignore · requirements.txt (sunucu) · requirements-dev.txt
```

## 2. Veri Pipeline'ı (LSApp)

| Adım | Ne yapılır | Çıktı |
|---|---|---|
| 1. Yükle | `tarfile.open(..., "r:gz")` ile `lsapp.tsv` arşiv üyesi doğrudan okunur. Böylece tar başlığı ve sondaki boş dolgu satırı sorunu ortadan kalkar. Beklenen: 3.658.589 satır, 292 kullanıcı | olay tablosu |
| 2. Temizle | `Broken` olayları atılır. `timestamp` tarihe çevrilir. Tablo `user_id`, sonra `timestamp` sırasına göre sıralanır (sıralama kararlı: eşitlikte sıra bozulmaz) | |
| 3. Etkileşim birleştir | `data_prep.ipynb` kuralı uygulanır. Yeni etkileşim başlar: (≥ 1 dk boşluk ve `Opened`) veya uygulama değişimi veya kullanıcı değişimi. Süre = son olay − ilk olay. 60 dk'yı aşan süreler 60 dk'ya kırpılır (kapanış kaydı eksik varsayımı). Süresi 0 olan etkileşimler uygulama geçişi olarak sayılır ama dakika eklemez | ~600 bin etkileşim |
| 4. Oturumlaştır | ≥ 5 dk boşluk ve `Opened` olunca yeni oturum başlar (notebook kuralı) | ~33 bin oturum |
| 5. Saat dilimi | EDA'da tüm verinin saatlik dağılımı, tipik insan ritmiyle karşılaştırılır (en düşük kullanım ~04:00 yerel saat). Bulunan **tek bir sabit saat farkı** (`config.TZ_OFFSET_HOURS`) bütün zaman damgalarına uygulanır. Karar ve gerekçesi MEMORY'ye yazılır | yerel saat |
| 6. Kategori | 87 uygulamanın her biri `config.APP_CATEGORY` içinde `social_video`, `messaging`, `browser` veya `other` olarak etiketlenir. Sandbox'taki 6 uygulama: YouTube, Instagram, Facebook ve Twitter → `social_video`; WhatsApp → `messaging`; Chrome → `browser` | |
| 7. Böl | `GroupShuffleSplit(test_size=0.2, random_state=42)` **kullanıcı** bazında yapılır. Kullanıcı listeleri `meta.json` dosyasına yazılır. **Bu adım her `fit` işleminden önce gelir** | 80 / 20 kullanıcı |
| 8. Pencereler | Her kullanıcı için **saatlik çapalar** kurulur. Bir çapada son 24 saatin etkileşimleri alınır. Çapa ancak kullanıcının ilk kaydından ≥ 24 saat sonraysa kullanılır (ısınma dışlanır). Kullanıcı başına en fazla **168 çapa (7 gün)** alınır; fazlası `random_state=42` ile rastgele örneklenir. Böylece uzun kayıtlı birkaç kullanıcı modeli domine etmez | pencere × özellik |

**Özellikler** (çapa anı `t`, pencere `[t − 24 sa, t)`; `app/scoring.py` içinde tek fonksiyon)

| Ad | Tanım | Birim |
|---|---|---|
| `total_min_24h` | Penceredeki toplam kullanım dakikası. "Güvenli ekran süresi" kavramıyla doğrudan bağlantılı | dk |
| `social_video_min` | `social_video` kategorisindeki kullanım dakikası (K-16) | dk |
| `mean_session_min` | Penceredeki oturumların ortalama süresi | dk |

- **Dakika, oran değil (K-78):** Eklenen kullanım diğer özellikleri seyreltmez (oranda, ör. gece oranı, her yeni dakika değeri düşürüyordu) ve kesintisiz kullanımda toplam azalmaz. Oranlar ve son 1 saatlik aktivite, birkaç dakikalık kullanımla skoru keskin sıçratıyordu; Faz 7B'de modelden çıkarıldı.
- **Gece dakikası yok (K-84):** Eğitim pencerelerinin %34'ünde gece kullanımı 0'dı. Bir bileşen bu sıfır değerine yapışıyor, gece başlarken skor 0'dan 91'e sıçrıyordu. Ayrıca gece kullanımı 0 olan yoğun sosyal medya günleri düşük riskli çıkıyordu.
- Pencerede hiç kullanım yoksa bütün özellikler 0'dır.
- Pencerenin kenarına taşan etkileşimlerin yalnızca pencere içinde kalan kısmı sayılır.

**Sızıntı önlemleri:**
- `PowerTransformer(method="yeo-johnson")`, kırpma sınırları ve GMM **yalnızca eğitim kullanıcılarının pencereleriyle** eğitilir.
- Test kullanıcılarının verisi yalnızca `transform` ve `predict_proba` ile kullanılır.
- `meta.json` dosyası, eğitimde kullanılan kullanıcı kimliklerini saklar. Testler bunu doğrular.

## 3. Modelleme ve What-If Motoru

**Ön işleme:** Özellikler Yeo-Johnson dönüşümünden geçer ve standartlaştırılır (`standardize=True`). Ardından eğitim dağılımının %1 ve %99 yüzdelik değerlerine kırpılır. Kırpılan bir özellik varsa yanıtta `ood=true` döner ve arayüzde "dağılım dışı" uyarısı gösterilir.

**GMM eğitimi ve seçim (K-79):**
- Adaylar: `GaussianMixture(covariance_type ∈ {"full", "diag"}, reg_covar ∈ {1e-6, 0.05, 0.1}, K = 2 … 8, n_init=5, random_state=42)`. Varyans tabanı (`reg_covar`), bir bileşenin tek bir değere yapışmasını engelleyen seçenektir (K-84).
- Her aday önce **davranış testlerinden** geçer (aşağıda). Testler yalnızca **eğitim kullanıcılarının** pencerelerinde çalışır: kullanıcı başına en fazla 4 rastgele çapa (`random_state=42`).
- Testleri geçen adaylar arasında **BIC'i en düşük** olan seçilir. Seçilen kovaryans türü ve varyans tabanının bütün K değerleri için BIC, Model sekmesine gönderilir.
- Hiçbir aday geçmezse eğitim durur ve adayların sonuçları kullanıcıya sunulur.

**Davranış testleri** (her çapada devam eden uygulama YouTube ve WhatsApp için 49 noktalı What-If eğrisi; eşik %70):
1. **Hafif gün** (toplam < 60 dk): +15 dk YouTube riski ortalama ≤ 5 puan, +60 dk ≤ 15 puan artırır.
2. **Geri düşüş:** Risk, önceki en yüksek değerinin 5 puandan fazla altına inmez. YouTube'da bu, eğrilerin ≤ %1'inde (K-84), WhatsApp'ta ≤ %10'unda olabilir (K-80).
3. **Uygulama farkı:** 120. dakikada YouTube riski WhatsApp'tan ortalama ≥ 10 puan yüksektir.
4. **Gün yoğunluğu:** Sıradan günlerin (120–240 dk) ≥ %90'ı başlangıçta %70'in altındadır. Yoğun günlerde (> 360 dk) 2 saat YouTube sonrası ortalama risk ≥ %70'tir. 5 dakikalık adımdaki en büyük sıçramanın %95'lik dilimi ≤ 15 puandır.

**Yüksek risk bileşeni:**
- Her bileşenin ortalaması (standart ölçekte) alınır.
- Bileşenin **risk indeksi** = 3 özelliğin z-ortalamalarının ortalaması.
- İndeksi en yüksek bileşen "yüksek risk" sayılır.
- Gerekçe metni ve bileşen profilleri (ham birimde ortalamalar ve pencere payı) `model_summary.json` dosyasına yazılır.

**Risk skoru (K-79):** Olasılıklar sıcaklıkla yumuşatılır: `p_k ∝ predict_proba(x)_k^(1/T)`, `T = 2`. `risk = 100 × p_high`, 0–100 arası. Yumuşatma bileşen sırasını değiştirmez; yalnızca sınırdaki geçişi dakikalar yerine onlarca dakikaya yayar.

**Kararlılık (≥ %80):**
- Seçilen K ile 5 seed (0–4) için model yeniden eğitilir ve her modelde yüksek risk bileşeni aynı kuralla bulunur.
- Eğitim pencerelerinde "yüksek risk" kümesi, yumuşatılmış `p_high ≥ 0,5` koşulunu sağlayan pencerelerdir.
- Kararlılık skoru: 5 seed'in 10 çifti için hesaplanan **Jaccard benzerliğinin** (|A ∩ B| / |A ∪ B|) ortalaması. Bu ölçüt iki yönlü uyumsuzluğu da cezalandırır.
- Sonuç Model sekmesinde gösterilir. **< 0,80 çıkarsa** davranış testlerini geçen bir sonraki aday (BIC sırasıyla) denenir. Bu deneme MEMORY'ye yazılır.

**What-If ve güvenli süre:**
1. Girdiler: `t` anındaki pencere etkileşimleri, **devam eden uygulama** ve eşik `θ`.
   - Devam eden uygulama, Sandbox'ta açık olan uygulamadır.
   - Canlı Akış'ta son kullanılan uygulamadır.
2. `m = 0, 5, 10, … , 240 dk` için (**4 saatlik ufuk, 5 dakikalık adım, 49 nokta**), devam eden uygulamanın `t` anından itibaren `m` dakika daha kesintisiz kullanıldığı varsayılır. Pencere `t + m` anına kaydırılır, özellikler yeniden hesaplanır, risk bulunur.
3. **Güvenli süre** = riskin `θ` değerine **ilk kez** ulaştığı `m`:
   - `risk(0) ≥ θ` ise **0**.
   - Ufuk boyunca hiç ulaşmazsa `null` döner; arayüz "> 4 sa" gösterir.
4. Eğri (`m` → risk) yanıtta döner. Eşik kaydırıcısı değişince güvenli süre **tarayıcıda** aynı eğriden yeniden bulunur; yeni istek gerekmez (DESIGN: ≤ 1 sn).

**Profiller ve canlı akış verisi (çevrimdışı hazırlanır):**
- **Canlı Akış:** Her test kullanıcısının **replay günü** belirlenir: veri süresi ≥ 48 sa ise ikinci 24 saat (pencere dolu olur), değilse ilk 24 saat (ısınma rozetiyle). Uygunluk şartı: veri süresi ≥ 24 sa. `live/<user_id>.json` dosyasında şunlar saklanır:
  - replay gününün ve ondan önceki 24 saatin etkileşimleri (başlangıç, bitiş, uygulama)
  - 10 dakikalık adımlarla önceden hesaplanmış risk zaman çizelgesi
- **Sandbox profilleri (K-81):** Test pencereleri arasından, **kullanım miktarına** (son 24 saatteki toplam) göre 4 **gerçek** pencere seçilir:
  - Düşük kullanım: < 60 dk
  - Orta kullanım: 120–240 dk
  - Yoğun kullanım, sosyal medya az: > 360 dk ve sosyal medya + video < 30 dk
  - Yoğun kullanım, sosyal medya ağırlıklı: > 360 dk ve sosyal medya + video > 200 dk
  - Her gruptan, 4 özelliğin medyanına (modelin standart ölçeğinde) en yakın pencere alınır. Başlangıç riski ne çıkarsa o gösterilir. Yoğun günler ikiye ayrılır, çünkü yaklaşık yarısında sosyal medya yok (risk ≈ %0), yarısında ağırlıklı (risk ≈ %95). Etkileşimleri `profiles.json` dosyasına yazılır. Bir test kullanıcısı da replay gününün sonundaki penceresiyle profil olarak seçilebilir.

## 4. API Tasarımı

**Ortak kurallar:**
- Tüm uç noktalar `/api` öneki altında JSON döner.
- Skor dönen uç noktaların hedefi Render'da **< 500 ms** (INTENT 7).
- Hata gövdesi: `{"detail": "<Türkçe, kibar, eyleme yönelik mesaj>"}`.

| Metot ve yol | Sekme | Girdi | Çıktı |
|---|---|---|---|
| `GET /api/health` | — | — | `{"status":"ok"}`. Render sağlık kontrolü ve uyandırma için |
| `GET /api/meta` | Hepsi | — | Eşik (varsayılan 70, aralık 50–95), What-If ufku ve adımı, 6 uygulama ve kategorileri, renk bandı kuralı |
| `GET /api/live/users` | Canlı Akış | — | Test kullanıcıları: `user_id`, replay günü, `warmup` bayrağı, olay sayısı |
| `GET /api/live/{user_id}` | Canlı Akış | — | Replay günü etkileşimleri (olay akışı için) ve 10 dakikalık risk zaman çizelgesi |
| `GET /api/live/{user_id}/score?t=<ISO>` | Canlı Akış | Zaman | **Skor yanıtı** |
| `GET /api/sandbox/profiles` | Sandbox | — | 4 hazır profil (+ test kullanıcıları): kimlik, etiket, kısa ad, başlangıç riski |
| `POST /api/sandbox/score` | Sandbox | `{"profile_id", "steps":[{"app":"YouTube","minutes":15}, …]}` | **Skor yanıtı**. Simüle saat, profilin bitişi + Σ dakika olarak hesaplanır |
| `GET /api/model/summary` | Model | — | Her K için BIC, seçilen K, bileşen profilleri, yüksek risk bileşeni ve gerekçesi, kararlılık skoru, veri özeti |

**Skor yanıtı** (hem Canlı Akış hem Sandbox için aynı şema):

```json
{
  "time": "2018-01-17T21:40:00", "risk": 63.4,
  "features": {"total_min_24h": 312.0, "social_video_min": 221.5,
               "mean_session_min": 6.4},
  "whatif": {"step_min": 5, "curve": [63.4, 65.0, 67.8, 70.6, ...]},
  "warmup": false, "ood": false, "current_app": "Instagram"
}
```

- Renk bandı ve güvenli süre, yanıttaki eğri ve eşikten **tarayıcıda** hesaplanır. Böylece eşik değişince sunucuya istek gitmez.
- `features` alanında **3 özellik** bulunur.

## 5. Paketleme ve Canlıya Alma

- **Docker imajı:** `python:3.12-slim` temel alınır.
  - Kurulum: `pip install --no-cache-dir -r requirements.txt`
  - Kopyalanan klasörler: `app/`, `web/`, `artifacts/`, `config.py`
  - Başlatma komutu: `CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}`
- **Sunucu bağımlılıkları** (`requirements.txt`): fastapi, uvicorn, numpy, scikit-learn, joblib. scipy, scikit-learn'in bağımlılığı olarak gelir. **pandas, matplotlib ve seaborn sunucuya girmez.** İmaj hafif kalır ve 512 MB RAM'e sığar.
- **Sürüm sabitleme:** `scikit-learn==1.9.1` ve `numpy==2.5.4`, `dijital` ortamıyla birebir aynı olmalı. Aksi halde `model.joblib` dosyası yüklenemez. Geliştirme bağımlılıkları (pandas, matplotlib, seaborn, pytest) `requirements-dev.txt` dosyasında durur.
- **`.dockerignore`:** `LSApp-main/`, `pipeline/`, `notebooks/`, `tests/`, `*.pdf`, `*.docx`, `.git/`. **Ham veri imaja girmez** (CLAUDE → Yapma).
- **Artefaktlar:** `artifacts/` yerelde `pipeline/` ile üretilir ve **repoya commit edilir**. Docker derlemesinde eğitim yapılmaz. Hedef boyut < 10 MB.
- **Render ayarları:**
  - Web Service, ortam: Docker. Kaynak: `sametdemirkaya/SIC_AI_18_Capstone_SametDemirkaya`, dal `main`, otomatik dağıtım açık.
  - Sağlık kontrolü: `/api/health`. Ücretsiz plan.
  - Ücretsiz planda 15 dk hareketsizlikten sonra uyku ve ~1 dk soğuk başlangıç var. Demodan önce `/api/health` açılarak servis uyandırılır.
- **Yerel Docker testi yok:** Docker Desktop kurulmaz.
  - Yerelde uygulama `uvicorn` ile test edilir.
  - İmaj yalnızca Render'da derlenir. Dockerfile hataları, 1. gün çıkacak iskelet sürümle erken yakalanır.
  - Bu yüzden Dockerfile en basit haliyle tutulur: tek aşama, sistem paketi yok.
- **Zamanlama:** 1. günün sonunda iskelet sürüm (sağlık kontrolü + boş sayfa) Render'a çıkar (INTENT riskleri).

## 6. Test Stratejisi

**Genel:**
- Çalıştırma: `pytest -q`, `dijital` ortamında, `OMP_NUM_THREADS=2` ile.
- Hızlı birim testleri küçük, elle yazılmış verilerle çalışır.
- Ham veriyle çalışan yavaş testler `@pytest.mark.slow` ile işaretlenir.

| Dosya | Neyi doğrular |
|---|---|
| `test_split.py` | Eğitim ve test kullanıcı kümeleri **kesişmez**. `meta.json` içindeki eğitim kullanıcıları, dönüştürücü ve GMM'nin eğitildiği pencerelerin kullanıcılarıyla birebir aynıdır (**0 sızıntı**) |
| `test_load.py` (slow) | Tar ve gz okuması: 3.658.589 satır, 292 kullanıcı, ilk satır `0 · 1 · 2018-01-16 06:01:05 · Minesweeper…`; Broken olayları atılır |
| `test_features.py` | Elle kurulmuş etkileşimlerle her özellik beklenen değeri verir. Pencere kenarındaki kırpma, boş pencere (0) ve 60 dk kırpma doğru çalışır; eklenen kullanım diğer özellikleri seyreltmez; What-If boyunca toplam azalmaz |
| `test_whatif.py` | `risk(0) ≥ θ` ise 0; ilk eşik geçişi doğru `m`; hiç ulaşılmazsa `null`; eşik değişince sonuç tutarlı; sosyal medya/video uygulaması riski WhatsApp ve Chrome'dan **daha hızlı** artırır (K-16) |
| `test_model.py` | Risk 0–100 aralığında; seçilen aday, davranış testlerini geçenler arasında BIC minimumu; kararlılık ≥ 0,80; artefaktlar yüklenebiliyor |
| `test_sandbox_behavior.py` | §3'teki 4 davranış testi, **test kullanıcılarının** replay günlerinde (saatlik çapalar) geçer; hazır profiller kullanım aralıklarına düşer |
| `test_api.py` | Tüm uç noktalar `TestClient` ile 200 döner ve şemaya uyar; geçersiz kullanıcı veya uygulama için Türkçe 404/422 döner; skor uç noktaları yerelde < 500 ms |

**Bitti tanımı (CLAUDE.md):**
- `pytest` yeşil.
- `uvicorn` hatasız ayağa kalkıyor.
- Render'da `/api/health` 200 dönüyor.
