# ROADMAP — Yol Haritası

> Ne zaman, hangi sırayla? INTENT (ne), DESIGN (nasıl görünür) ve TRD (nasıl yapılır) belgelerinin ~2 günlük uygulama planı.
> Durum: **ONAYLANDI v1.1** (v1.1: Faz 7B model revizyonu eklendi; teslim 7 gün uzadı) · Kaynak: INTENT v1.1, DESIGN v1.4, CLAUDE v1.2, MEMORY v1.0, TRD v1.1

**Kurallar**
- **8 durak:** Faz 1–8, MEMORY karnesindeki 8 durağa birebir karşılık gelir (K-30). Faz 0 hazırlık aşamasıdır.
- **Sıra:** Fazlar sırayla yapılır. Bir faz, **doğrulaması geçmeden** bitmiş sayılmaz: `pytest` yeşil, `uvicorn` hatasız ayağa kalkar (CLAUDE.md).
- **Faz sonu:** Her faz `MEMORY.md` güncellemesi ve **Git kontrol noktasıyla** biter. Kontrol noktası: asistan commit mesajını ve dosya listesini gösterir, kullanıcı "evet" demeden push yapılmaz.
- **Dağıtım:** Render, `main` dalına yapılan her push'ta otomatik dağıtır. Bu yüzden her push aynı zamanda bir canlı test adımıdır.
- **Süreler:** Tahminidir. Bir faz tahminin 1,5 katını aşarsa durulur ve **kesme listesine** bakılır.

## Zaman çizelgesi

| Gün | Faz | Tahmini süre | Çıktı |
|---|---|---|---|
| — | 0 · Belgeleme | ✅ bitti | 6 belge |
| **Gün 1** | 1 · Kurulum + iskelet dağıtım | 1,5 sa | Render'da canlı `/api/health` |
| Gün 1 | 2 · Veri yükleme + EDA | 2,5 sa | Saat farkı, kategori eşlemesi |
| Gün 1 | 3 · Pencereler + özellikler | 3 sa | Sızıntısız eğitim/test pencereleri |
| Gün 1 | 4 · GMM + doğrulama | 3 sa | `model.joblib`, BIC, kararlılık ≥ 0,80 |
| **Gün 2** | 5 · What-If + API | 3 sa | Tüm uç noktalar canlıda < 500 ms |
| Gün 2 | 6 · Arayüz: Canlı Akış + Sandbox | 5 sa | İki demo modu çalışır |
| Gün 2 | 7 · Model sekmesi + cila | 2 sa | Üçüncü sekme, durumlar, Türkçe tarama |
| Ek süre | 7B · Model revizyonu | 1 gün | Sandbox davranış testleri yeşil |
| Gün 2 | 8 · Final dağıtım + teslim | 2 sa | Jüri linki, README, jüri deposu |

---

## Faz 0 — Belgeleme ✅

**Görevler**
- [x] INTENT, DESIGN, CLAUDE, MEMORY, TRD ve ROADMAP yazıldı.
- [x] `CLAUDE.md` belge tablosundaki ⏳ işaretleri ✅ yapıldı (CLAUDE v1.1).

**Doğrulama:** Belgelerde `[?]` kalmaz. Belgeler arasında çelişki yoktur.

**Git kontrol noktası:** `docs: ROADMAP.md v1.0` → onay → push.

## Faz 1 — Kurulum + iskelet dağıtım (Gün 1, ilk iş)

En riskli dış bağımlılık (Render ve Docker) en başta denenir. Yerelde Docker olmadığı için (K-37) imajın derlenip derlenmediği ancak Render'da görülebilir.

**Görevler**
- [ ] `pytest` paketi `dijital` ortamına kurulur. `requirements.txt` (sunucu, sürümleri sabit; K-42) ve `requirements-dev.txt` yazılır.
- [ ] TRD'deki klasör yapısı kurulur ve `config.py` iskeleti yazılır (seed, pencere, eşik, ufuk).
- [ ] `app/main.py` yazılır: `/api/health` uç noktası ve `web/index.html`'i sunan boş bir sayfa. Sayfada DESIGN token'ları CSS değişkeni olarak tanımlanır ve "Yükleniyor…" yazar.
- [ ] Chart.js indirilir: `web/vendor/chart.umd.min.js` (**indirme için onay**; K-38).
- [ ] `Dockerfile` (`python:3.12-slim`, tek aşama) ve `.dockerignore` yazılır. `LSApp-main/`, PDF/DOCX dosyaları, `pipeline/`, `notebooks/` ve `tests/` imaja girmez.
- [ ] `tests/test_api.py` yazılır: `/api/health` 200 döner.
- [ ] **Kullanıcı (asistan adım adım tarif eder):** Render hesabı açılır (henüz yok; GitHub ile giriş). Ardından GitHub deposu bağlanır ve Web Service oluşturulur (ortam: Docker, dal: `main`, sağlık kontrolü: `/api/health`, ücretsiz plan).

**Doğrulama**
- `pytest` yeşil. Yerelde `uvicorn app.main:app` çalışır ve `/` adresi sayfayı açar.
- Render derlemesi başarılı. Canlı URL'de `/api/health` 200 döner.
- Soğuk başlangıç süresi ölçülür ve MEMORY'ye yazılır.

**Git kontrol noktası:** `chore: proje iskeleti, Dockerfile ve sağlık kontrolü` → onay → push → Render'ın ilk dağıtımı.

**Erken uyarılar**
- **Paket sürümü bulunamazsa** (Linux'ta `scikit-learn==1.9.1` veya `numpy==2.5.4` wheel'i yoksa): yerel ortam ve sunucu ortak bir sürüme sabitlenir. Model henüz eğitilmediği için kayıp olmaz.
- **Port hatası:** `$PORT` değişkeni kullanılır.

## Faz 2 — Veri yükleme + EDA (Gün 1)

**Görevler**
- [ ] `pipeline/load.py` yazılır: tar/gz okuma → `Broken` olaylarını atma → sıralama → etkileşim birleştirme (60 dk kırpma) → oturumlaştırma (TRD 2, adım 1–4).
- [ ] `notebooks/eda.ipynb` hazırlanır:
  - saatlik dağılım → `TZ_OFFSET_HOURS` (K-35)
  - 87 uygulama → `config.APP_CATEGORY`
  - kayıt süreleri ve replay'e uygun test kullanıcısı sayısı
  - etkileşim süresi dağılımı (60 dk kırpma kontrolü)
- [ ] `tests/test_load.py` (slow) yazılır.

**Doğrulama**
- `test_load` geçer: 3.658.589 satır, 292 kullanıcı.
- Etkileşim sayısı notebook'taki ~599.635 değerine yakındır. Fark varsa nedeni MEMORY'ye yazılır.
- Kategori eşlemesi **87/87** uygulamayı kapsar.
- Saat farkı kararı, dağılım grafiğiyle gerekçelendirilir.

**Git kontrol noktası:** `feat: veri yükleme, etkileşim birleştirme ve EDA` → onay → push.

**MEMORY:** Saat farkı kararı (K-35'in sonucu) ve kategori eşlemesi kaydedilir.

## Faz 3 — Pencereler + 6 özellik (Gün 1)

**Görevler**
- [ ] `app/scoring.py` yazılır: 6 özelliğin hesabı (TRD tablosu). Pencere kenarı kırpma ve boş pencere kuralları dahil.
- [ ] `pipeline/build_windows.py` yazılır:
  - **önce** kullanıcı bazlı 80/20 bölme (`GroupShuffleSplit`, seed 42)
  - sonra saatlik çapalar, 24 saatlik ısınma dışlama ve kullanıcı başına en fazla 168 çapa (K-36)
- [ ] `tests/test_features.py` ve `tests/test_split.py` yazılır.

**Doğrulama**
- Testler yeşil. Eğitim ve test kullanıcıları kesişmez.
- Eğitim/test kullanıcı ve pencere sayıları MEMORY'ye yazılır.
- Bir pencerenin özellik hesabı **< 5 ms** sürer. What-If 49 nokta × 5 ms < 250 ms eder; 500 ms bütçesine sığar.

**Git kontrol noktası:** `feat: kullanıcı bazlı bölme, 24 saatlik pencereler ve 6 özellik` → onay → push.

## Faz 4 — GMM + doğrulama (Gün 1 sonu)

**Görevler**
- [ ] `pipeline/train.py` yazılır:
  - Yeo-Johnson dönüşümü ve %1–%99 kırpma (yalnızca eğitimle `fit`)
  - GMM `full`, K = 2–8, BIC ile seçim
  - yüksek risk bileşeni (z-indeks)
  - Jaccard kararlılığı (5 seed)
  - yedek plan: önce `diag`, sonra K − 1 (K-39)
- [ ] Dışa aktarma: `model.joblib`, `meta.json` (eğitim kullanıcıları), `model_summary.json`.
- [ ] `tests/test_model.py` yazılır.

**Doğrulama**
- Seçilen K, BIC minimumudur. Kararlılık **≥ 0,80**. Risk değerleri 0–100 aralığındadır.
- **Kullanıcı onayı:** Seçilen K, bileşen profilleri tablosu ve 3–4 cümlelik "yüksek risk" gerekçesi kullanıcıya gösterilir. Kullanıcı "evet" demeden Faz 5'e geçilmez (jüriye anlatılacak model hikâyesi erken netleşir).

**Git kontrol noktası:** `feat: GMM eğitimi, BIC seçimi ve kararlılık doğrulaması` → onay → push.

**Erken uyarı:** Kararlılık 0,80'in altında kalır ve yedek plan da işe yaramazsa durulur. Kullanıcıya seçenek sunulur; eşik sessizce düşürülmez.

## Faz 5 — What-If + API (Gün 2)

**Görevler**
- [ ] `app/scoring.py` içine What-If motoru eklenir: devam eden uygulama, 0–240 dk, 5 dk adım (K-40).
- [ ] `pipeline/export.py` yazılır: `live/<user_id>.json` (replay günü + önceki 24 sa, 10 dakikalık risk çizelgesi) ve `profiles.json` (Düşük / Orta / Yüksek gerçek pencereler). Bütün `artifacts/` klasörü **< 10 MB** olmalı.
- [ ] `app/artifacts.py` (açılışta yükleme), `app/schemas.py` ve `app/api.py` yazılır. TRD 4'teki 8 uç noktanın hepsi.
- [ ] `tests/test_whatif.py` yazılır ve `tests/test_api.py` genişletilir.

**Doğrulama**
- Testler yeşil. Sosyal medya/video uygulaması riski WhatsApp ve Chrome'dan daha hızlı artırır (K-16).
- Skor uç noktaları yerelde < 500 ms.
- Push sonrası **Render'da** skor uç noktaları ölçülür ve < 500 ms olmalı.

**Git kontrol noktası:** `feat: What-If motoru ve API uç noktaları` → onay → push → canlı ölçüm.

## Faz 6 — Arayüz: Canlı Akış + Sandbox (Gün 2)

**Görevler**
- [ ] `web/index.html` ve `web/styles.css` yazılır: sekmeler, ortak eşik kaydırıcısı (%50–%95), DESIGN token'ları; inline stil yok.
- [ ] **Canlı Akış:**
  - test kullanıcısı seçimi
  - Oynat / Durdur / Sıfırla düğmeleri; hız 60× / 360× / 720×
  - risk yüzdesi ve güvenli süre
  - 24 saatlik zaman çizelgesi (eşik çizgisiyle)
  - son 10 olay
  - 6 özellik kartı
- [ ] **Sandbox:**
  - profil seçimi
  - telefon çerçevesi (6 ikon ve kategori etiketleri)
  - +5 dk / +15 dk / +1 sa düğmeleri
  - What-If eğrisi
  - Uygulamayı kapat / Profili sıfırla düğmeleri
- [ ] Ortak durumlar: ısınma, dağılım dışı, yükleniyor, hata ve sabit alt bilgi.
- [ ] Güvenli süre ve renk bandı, eşik değişince **tarayıcıda** eğriden hesaplanır (K-41).

**Doğrulama** (DESIGN başarı ölçütleri; asistan tarayıcı panelinde kontrol eder)
- Canlı Akış ≤ 2 tıklamada oynar.
- Sandbox'ta ilk skor değişimine ≤ 3 tıklamada ulaşılır.
- Eşik değişince güncelleme ≤ 1 sn sürer.
- 1366×768 ekranda iki büyük sayı kaydırmadan görünür.

**Git kontrol noktası:** `feat: Canlı Akış ve Sandbox arayüzü` → onay → push.

## Faz 7 — Model sekmesi + cila (Gün 2)

**Görevler**
- [ ] Model sekmesi hazırlanır: BIC grafiği, küme profilleri tablosu (6 özellik), gerekçe metni, kararlılık sonucu, veri özeti.
- [ ] Türkçe tarama yapılır: arayüzde İngilizce etiket kalmamalı; yasak kelimeler ("bağımlı", "hastalık", "teşhis") geçmemeli.
- [ ] Kontrast ve WCAG AA kontrolü **elle** yapılır. Kullanılan her metin/arka plan çifti ≥ 4.5:1 olmalı. Google Labs linter'ı çalıştırılmaz: Node kurulu değil ve süre kısıtı var.

**Doğrulama:** Üç sekme de canlıda çalışır. DESIGN başarı ölçütlerinin hepsi karşılanır.

**Git kontrol noktası:** `feat: Model sekmesi ve son rötuşlar` → onay → push.

## Faz 7B — Model revizyonu: Sandbox davranışı (ek süre)

Sandbox'ta 15 dk kullanım riski %1'den %96'ya çıkarıyordu: "Düşük kullanım" profili aslında 349 dk'lık bir günün sessiz anıydı ve skor, son 1 saatlik aktiviteye bağlı keskin bir geçiş gibi çalışıyordu (K-78).

**Görevler**
- [ ] Belgeler: INTENT v1.1, TRD v1.1, DESIGN v1.4, ROADMAP v1.1, MEMORY kararları.
- [ ] 4 dakika tabanlı özellik (`app/scoring.py`), pencereler yeniden kurulur.
- [ ] `train.py`: aday ızgarası, eğitim kullanıcılarında davranış testleri, testi geçenlerde BIC; sıcaklıklı skor.
- [ ] `export.py`: kullanım miktarına göre profiller, canlı akış çizelgeleri.
- [ ] `tests/test_sandbox_behavior.py`: davranış testleri test kullanıcılarında.
- [ ] Arayüz: 4 özellik kartı, Model tablosunda 4 sütun ve seçim kuralı notu.

**Doğrulama:** `pytest` yeşil; 1366×768'de üç sekme kaydırmasız; "Düşük profil + 15 dk YouTube" senaryosu tarayıcıda ve canlıda denenir.

**Git kontrol noktası:** `feat: dakika tabanlı model ve Sandbox davranış testleri` → onay → push.

## Faz 8 — Final dağıtım + teslim (Gün 2 sonu)

**Görevler**
- [ ] Render'da uçtan uca deneme yapılır: 3 sekme, gecikme ölçümü, soğuk başlangıç.
- [ ] `README.md` yazılır (yaklaşık 1 sayfa, Türkçe): proje özeti, canlı link, belge haritası, yerelde çalıştırma ve pipeline'ı yeniden üretme komutları.
- [ ] Jüri deposu açıldıysa `jury` uzak deposu eklenir ve tüm geçmiş oraya push edilir (K-26, onayla).
- [ ] MEMORY karnesi güncellenir: 8 durak ✅.
- [ ] Demodan önce `/api/health` açılarak servis uyandırılır.

**Doğrulama:** INTENT başarı kriterlerinin 8'i de karşılanır ve her biri için kanıt MEMORY'ye yazılır.

**Git kontrol noktası:** `docs: README ve teslim` → onay → push (`origin` ve varsa `jury`).

---

## Kesme listesi (süre yetmezse)

Zaman aşılırsa aşağıdaki sırayla sadeleştirilir. **INTENT başarı kriterleri hiçbir zaman kesilmez.**

1. **Cila:** "Eşik aşıldı" nabız efekti ve 400 ms skor animasyonu kaldırılır; değerler doğrudan güncellenir.
2. **Model sekmesi detayı:** BIC grafiği yerine BIC tablosu; küme profilleri ve gerekçe kalır.
3. **Canlı Akış hız seçenekleri:** Yalnızca 720× kalır.

Kesilen her madde MEMORY'ye tarihli karar olarak yazılır.
