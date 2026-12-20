# Dijital Risk Paneli

Telefon kullanım kayıtlarından **anlık risk skoru** (%) ve eşiğe kadar kalan **güvenli ekran süresi** (dk) üreten, GMM tabanlı bir MVP. Samsung Innovation Campus (SIC AI 18) bitirme projesi.

**Hazırlayan:** Samet Demirkaya

**Canlı demo:** https://dijital-risk-paneli.onrender.com (kurulum gerekmez)

> Ücretsiz sunucu 15 dk kullanılmayınca uyur; ilk açılış 20–60 sn sürebilir. Demodan birkaç dakika önce sayfayı bir kez aç.

## Ne yapar?

| Sekme | İçerik |
|---|---|
| **Canlı Akış** | Eğitimde hiç görülmemiş bir test kullanıcısının 24 saatlik gerçek kaydını oynatır (60× / 360× / 720×). Risk, güvenli süre, zaman çizelgesi, son 10 olay ve modelin 3 özelliği anlık güncellenir. |
| **Sandbox** | 4 profilden (Düşük, Orta, Yoğun · az sosyal, Yoğun · sosyal) ya da bir test kullanıcısından başlarsın. Profiller test setinden seçilmiş gerçek 24 saatlik pencerelerdir. Telefondaki 6 uygulamadan birini açıp süre eklersin; skor ve "devam edersen" (What-If) eğrisi her adımda yenilenir. |
| **Model** | Bileşen seçimi (davranış testleri ve BIC), küme profilleri, "yüksek risk" bileşeninin gerekçesi, kararlılık sonucu ve veri özeti. |

Üst çubuktaki **risk eşiği** (%50–%95, varsayılan %70) iki demoda da ortaktır.

**Skor nedir?** Son 24 saatlik kullanımın, veriden öğrenilen yoğun kullanım örüntüsüne ait olma olasılığıdır. Etiketli veri yoktur; skor bir farkındalık göstergesi ve tahmindir, kesin bir yargı değildir.

## Nasıl çalışır?

1. **Veri:** [LSApp](LSApp-main/README.md), 292 kişinin 599.635 uygulama kullanım kaydı (Aliannejadi vd., ACM TOIS 2021).
2. **Ayrım:** Kullanıcılar %80 eğitim / %20 test olarak ayrılır (233 / 59). Test kullanıcılarıyla hiçbir şey eğitilmez.
3. **Özellikler:** Her an için son 24 saatlik pencereden 3 özellik çıkarılır, hepsi dakika cinsinden: toplam kullanım, sosyal medya + video süresi, ortalama oturum süresi. Oran ve son 1 saat gibi özellikler, birkaç dakikalık kullanımla skoru keskin sıçrattığı için çıkarıldı.
4. **Model:** Yeo-Johnson dönüşümü ve `GaussianMixture`. Adaylar (kovaryans türü × varyans tabanı × K = 2–8) önce eğitim kullanıcılarında Sandbox davranış testlerinden geçer: hafif günde 15 dk skoru zıplatmaz, YouTube WhatsApp'tan hızlı artırır, kullanıma devam edince skor geri düşmez. Geçenler arasında BIC'i en düşük olan seçilir (diag, K = 6). Skor, yüksek risk bileşeninin yumuşatılmış olasılığıdır (sıcaklık T = 2). Kararlılık 5 farklı başlangıçta %97 (hedef ≥ %80).
5. **What-If:** Açık uygulamaya 0–240 dk devam edilirse risk 5 dk adımlarla yeniden hesaplanır. Güvenli süre, eğrinin eşiği ilk geçtiği dakikadır.
6. **Sunum:** FastAPI hem API'yi hem tek sayfalık arayüzü (HTML/CSS/JS + Chart.js) sunar. Render'da Docker ile çalışır; sunucu ham veri değil, yalnızca eğitilmiş modeli ve hazır test pencerelerini taşır.

## Belgeler

| Belge | Rolü |
|---|---|
| [INTENT.md](INTENT.md) | Ne ve neden: hedef, başarı kriterleri, kapsam dışı |
| [DESIGN.md](DESIGN.md) | Arayüz ve deneyim: akışlar, renk ve yazı token'ları, bileşenler |
| [TRD.md](TRD.md) | Teknik gereksinimler: mimari, özellik formülleri, API, dağıtım, testler |
| [ROADMAP.md](ROADMAP.md) | 8 fazlık iş planı ve kontrol noktaları |
| [MEMORY.md](MEMORY.md) | Tarihli karar ve öğrenim günlüğü, ölçümler, ilerleme karnesi |
| [CLAUDE.md](CLAUDE.md) | Projede çalışan yapay zekâ asistanının kuralları |
| [notebooks/eda.ipynb](notebooks/eda.ipynb) | Keşifsel veri analizi |

## Yerelde çalıştırma

Gereken: Anaconda ve Python 3.12. Komutlar proje klasöründe çalıştırılır.

```powershell
conda create -n dijital python=3.12 -y
conda activate dijital
pip install -r requirements-dev.txt
$env:OMP_NUM_THREADS = "2"
```

Uygulamayı başlat ve http://localhost:8000 adresini aç:

```powershell
uvicorn app.main:app --port 8000
```

Testleri çalıştır:

```powershell
pytest -q
```

Modeli ve hazır pencereleri baştan üret (sırayla; `artifacts/` klasörünün üzerine yazar):

```powershell
python -m pipeline.build_windows
python -m pipeline.train
python -m pipeline.export
```

## Klasörler

```
app/        FastAPI: API uç noktaları, skor ve What-If hesabı
web/        Arayüz: index.html, styles.css, app.js, Chart.js ve yazı tipleri
pipeline/   Çevrimdışı hazırlık: veri yükleme, pencereler, davranış testleri, eğitim, dışa aktarma
artifacts/  Eğitilmiş model, model özeti, Canlı Akış ve Sandbox verileri
tests/      pytest testleri (sızıntı, özellikler, What-If, model, Sandbox davranışı, API, arayüz)
LSApp-main/ Ham veri seti (değiştirilmez)
```
