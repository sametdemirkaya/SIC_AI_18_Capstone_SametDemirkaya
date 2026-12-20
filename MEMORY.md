# MEMORY — Yol Günlüğü

> Hangi adımda ne yaptık, hangi kararı niye verdik, sıradaki ne: hepsi tarih sırasıyla burada. Model günler sonra geri dönse bile bu dosyayı okuyarak kaldığı yerden devam edebilir.
>
> **Kurallar**
> - Yalnızca ekle. Eski satır silinmez. Değişen bir karar için yeni satır yazılır ("K-xx'in yerine geçer").
> - Her satır tarihlidir (YYYY-AA-GG). Varsa geri dönülebilir iz olarak commit kısa hash'i yazılır.
> - Karar defterindeki karar tartışılmaz; değiştirmek için yeni karar satırı açılır.
> - **Görev bazlı:** Tamamlanan her görev, karar ve bulgu için tek satır yazılır. Komut düzeyinde ayrıntı yazılmaz.
> - **Asistan otomatik ekler:** Kayıt aynı görev içinde yapılır ve o görevin commit'ine girer. Kullanıcı satırları push onayı sırasında görür.
> - Bu dosya her görevin sonunda güncellenir (bkz. CLAUDE.md → Kurallar).
>
> Durum: **ONAYLANDI v1.0** · `⏳` = henüz oluşturulmamış belge

## Yol günlüğü — Ne yaptık?

| Tarih | Ne yaptık | İz |
|---|---|---|
| 2026-12-07 | Öneri PDF'i (TR), LSApp README'si, `data_prep.ipynb` ve `lsapp.tsv.gz` incelendi; verinin temel istatistikleri çıkarıldı | — |
| 2026-12-07 | Anaconda bulundu: `C:\Users\UKB\anaconda3` (PATH'te değil; base ortamında Python 3.14.6) | — |
| 2026-12-07 | `dijital` conda ortamı kuruldu. GMM ve FastAPI deneme (smoke) testleri geçti. Sürümler: Python 3.12.16 · pandas 3.1.0 · numpy 2.5.4 · scikit-learn 1.9.1 · scipy 1.18.1 · joblib 1.6.0 · fastapi 0.138.0 · uvicorn 0.52.4 · matplotlib 3.11.2 · seaborn 0.13.2 | — |
| 2026-12-14 | `INTENT.md` v1.0 yazıldı (EN öneri PDF'i ve intent slaytı esas alındı; 3 tur soru-cevap) | `c6e2080` |
| 2026-12-14 | `DESIGN.md` v1.0 yazıldı (slayttaki 5 bölüm ve Google Labs `design.md` alpha formatı; 2 tur soru-cevap) | `c6e2080` |
| 2026-12-14 | `CLAUDE.md` v1.0 yazıldı (slayttaki 4 bölüm ve Karpathy'nin 4 ilkesi; 3 tur soru-cevap) | `c6e2080` |
| 2026-12-14 | Git for Windows 2.56.1 winget ile kuruldu (kurulum dosyasının hash'i doğrulandı; Git Credential Manager 3.1.0 etkin). Global git kimliği: `Samet Demirkaya` ve GitHub noreply e-postası; varsayılan dal `main` | — |
| 2026-12-14 | Kullanıcı private depo açtı: `github.com/sametdemirkaya/SIC_AI_18_Capstone_SametDemirkaya`. Yerelde `git init`, `.gitignore` ve `origin` kuruldu; ilk commit kullanıcı onayıyla push edildi | `c6e2080` |
| 2026-12-14 | `MEMORY.md` v1.0 yazıldı (memory slaytı esas alındı; 1 tur soru-cevap) | `a11524c` |
| 2026-12-14 | `TRD.md` v1.0 yazıldı (6 ana başlık; 2 tur soru-cevap). `DESIGN.md` v1.1'e güncellendi: 6 özellik kartı | `a49fd99` |
| 2026-12-14 | `ROADMAP.md` v1.0 yazıldı (Faz 0 ve Faz 1–8; 2 tur soru-cevap). `DESIGN.md` v1.2: linter yerine elle kontrol. `CLAUDE.md` v1.1: ⏳ işaretleri kaldırıldı. **Belgeleme aşaması bitti** | `0b90d06` |
| 2026-12-14 | `CLAUDE.md` v1.2: "Oturum ve faz başlangıcı" kuralı eklendi (K-50) | `2614194` |
| 2026-12-14 | **Faz 1 kodu:** `pytest` 9.1.1 kuruldu. Eklenenler: `requirements.txt` ve `requirements-dev.txt` (sürümler sabit), `config.py`, `app/main.py` (`/api/health`, `/`, `/static`), `web/index.html` ve `web/styles.css` (DESIGN token'ları), Chart.js 4.6.3, `Dockerfile`, `.dockerignore`, `pytest.ini`, `tests/test_api.py`. Yerelde 4 test geçti; `uvicorn` ve tarayıcı kontrolü tamam | `3abdab4` |
| 2026-12-14 | **Faz 1 tamam:** Render Web Service `dijital-risk-paneli` (Docker, Frankfurt, Free, `main`, sağlık kontrolü `/api/health`, otomatik dağıtım) canlı: https://dijital-risk-paneli.onrender.com. GitHub uygulaması yalnızca bu depoya yetkili. Canlıda `/`, `/static/*` ve `/api/health` 200 | `d7fb518` |
| 2026-12-14 | **Faz 2 tamam:** `pipeline/load.py` (tar okuma → Broken atma → kararlı sıralama → etkileşim birleştirme `>` 1 dk, 60 dk kırpma → oturum `>` 5 dk → UTC−5 → kategori), `tests/test_load.py` (hızlı + slow; 13 test yeşil), `notebooks/eda.ipynb` (4 bölüm, çalıştırılmış). Saat farkı ve kategori tablosu kullanıcı onayıyla `config.py`'ye yazıldı | `5c03d7d` |
| 2026-12-14 | **Faz 3 tamam:** `app/scoring.py` (6 özellik, yalnızca numpy; oturumlar da burada hesaplanır), `pipeline/build_windows.py` (önce 80/20 kullanıcı bölmesi, sonra saatlik çapalar, ısınma dışlama, eğitimde ≤ 168 çapa, `cache/windows.csv.gz`), `tests/test_features.py` ve `tests/test_split.py`. 21 test yeşil | `2d15284` |
| 2026-12-14 | **Faz 4 tamam:** `pipeline/train.py` (Yeo-Johnson + %1–%99 kırpma, GMM K = 2–8 BIC taraması, yüksek risk bileşeni, 5 seed Jaccard, yedek plan), `app/scoring.py`'ye `predict_risk`, `artifacts/` (model.joblib 7 KB, meta.json, model_summary.json), `tests/test_model.py` ve `test_split`'e meta.json sızıntı testi. 29 test yeşil. Model özeti kullanıcı onaylı (K-45) | `564aa1a` |
| 2026-12-14 | **Faz 5 kodu:** `app/scoring.py` (What-If 49 nokta, `safe_minutes`), `pipeline/export.py` (53 canlı akış kullanıcısı, 3 profil), `app/artifacts.py`, `app/schemas.py`, `app/api.py` (8 uç nokta, Türkçe 404/422), `app/main.py` (router, açılışta yükleme, Türkçe doğrulama hatası), Dockerfile'a `COPY artifacts/`, `config.SANDBOX_APPS`. `test_whatif.py` ve genişletilmiş `test_api.py`; 39 test yeşil. Render ölçümü push'tan sonra | `4e84966` |
| 2026-12-14 | **Faz 5 tamam:** Render yeni imajı (artefaktlar + API) derledi; canlıda 8 uç nokta çalışıyor | `c50876c` |
| 2026-12-14 | **Ekran taslağı:** Canlı Akış ve Sandbox, gerçek API verisiyle tasarım tuvalinde çizildi ve onaylandı (depoya girmedi) | Faz 6 planının parçası |
| 2026-12-14 | **Faz 6 kodu:** `web/index.html`, `styles.css`, `app.js`; Canlı Akış (oynatma, zaman çizelgesi, olay akışı, 6 kart) ve Sandbox (profil, telefon, adımlar, What-If); dört ortak durum; yazı tipleri depoda; DESIGN v1.3; 43 test | `34391d8` |
| 2026-12-14 | **Faz 6 tamam:** Render'daki `app.js` commit'le aynı (sha256); canlıda oynatma, Sandbox adımı (72 ms, %56 → %93) ve yazı tipleri çalışıyor; 1366×768'de kaydırma yok | `d7b0835` |
| 2026-12-14 | **Faz 7 kodu:** Model sekmesi (BIC grafiği ve aralık notu, kararlılık %83 ve 10 çiftin aralığı, veri özeti, 8 bileşenli profil tablosu + genel ortalama, gerekçe); gerekçe metninin son cümlesi kaldırıldı; boş olay metni düzeltildi; 44 test | `1c7bcec` |
| 2026-12-14 | **Faz 7 tamam:** canlıda üç sekme çalışıyor (oynatma, Sandbox %56 → %93, Model %83 ve 9 tablo satırı); üçü de 1366×768'de kaydırmasız; konsolda hata yok; canlı gerekçe metninde "teşhis" yok | bu commit |
| 2026-12-14 | **Faz 7B kodu:** 4 dakika tabanlı özellik; `pipeline/behavior.py` (davranış testleri); `train.py` aday ızgarası (14 aday) → eğitim kullanıcılarında (799 çapa) testleri geçen tek aday diag K = 8, kararlılık 0,988, T = 2; 4 profil; arayüz 4 kart, 2×2 profil düğmesi; 56 test. Test kullanıcılarında (984 çapa): hafif gün +15 dk 0,0 / +60 dk 0,1 puan, YouTube düşüşü %0, WhatsApp %7,5, 120. dk farkı 19,1, sıradan gün eşik altı %100, yoğun gün 2 sa %82, 5 dk sıçrama p95 14,1 | bu commit |
| 2026-12-14 | **Faz 7B tarayıcıda (yerel, 1366×768):** Düşük + 15 dk YouTube → %0, "> 4 sa" (eskiden %1 → %96); Yoğun · az sosyal + 1 sa YouTube → %1 → %77, açıklama "Sosyal medya + video: 6 → 66 dk"; üç sekme kaydırmasız, konsolda hata yok | DESIGN Başarı 1 |
| 2026-12-14 | **Faz 7B canlıda:** push sonrası Render 30 sn'de güncellendi; `/static/app.js` commit'le aynı (sha256); Sandbox skoru 191–206 ms; Düşük + 15 dk YouTube → %0, Yoğun · az sosyal + 1 sa YouTube → %77; konsolda hata yok | `6cd6f4b` |
| 2026-12-20 | **Gece özelliği çıktı (K-84):** 3 özellik; adaylara varyans tabanı {1e-6, 0,05, 0,1} eklendi (42 aday). Eğitimde seçilen: diag, taban 1e-06, K = 6, kararlılık 0,971. Test kullanıcılarında (984 çapa): hafif gün +15 dk 0,0 / +60 dk 0,2 puan, YouTube düşüşü %0,1 (1 eğri), WhatsApp %9,1, 120. dk farkı 25,8, sıradan gün eşik altı %100, yoğun gün 2 sa %94,7, sıçrama p95 10,3. Canlı çizelgelerde en büyük 10 dk adımı 20,7 (eskiden 91); 56 test | bu commit |
| 2026-12-20 | **Gecesiz model tarayıcıda (yerel, 1366×768):** varsayılan kullanıcı 5 (%95, uyarısız); Düşük + 15 dk YouTube → %0, güvenli süre 195 dk; Model sekmesinde 6 bileşen, 3 sütun; konsolda hata yok | DESIGN Başarı 1 |
| 2026-12-20 | **Gecesiz model canlıda:** push sonrası Render 50 sn'de güncellendi; `/static/app.js` ve `styles.css` commit'le aynı (sha256); model özeti diag, 1e-06, K = 6; varsayılan kullanıcı 5, 3 kart, kaydırmasız; Düşük + 15 dk YouTube → %0; Sandbox skoru 102–160 ms; konsolda hata yok | `d7046c0` |
| 2026-12-20 | **Faz 8:** README 3 özellik, seçim kuralı, 4 profil ve K = 6 / %97 ile güncellendi; kanıt tablosu 6. ve 7. satırlar yenilendi, test adları doğrulandı; 56 test. Render 21 dk boşta bekledikten sonra soğuk başlangıç 22,8 s (ilk `/api/health`), ardından sayfa 0,45 s, profiller 0,31 s | bu commit |
| 2026-12-14 | **Türkçe tarama:** üç sekmenin görünür metni, `aria-label` ve `title` değerleri tarandı. Kalan İngilizce: Sandbox ve What-If (ürün terimi, K-76), BIC (kısaltma), uygulama adları (veri) | DESIGN Başarı 5 |
| 2026-12-14 | **Kontrast (Model sekmesi):** yeni renk çifti yok; tablo vurgusu `on-surface` / `surface-raised` 13,58:1, rozet `on-risk` / `risk-high` 5,18:1 | DESIGN Başarı 4 |

### Bulgular ve öğrenimler

| Tarih | Bulgu | Sonuç / ne yapılacak |
|---|---|---|
| 2026-12-07 | **Veri boyutu:** 3.658.589 satır, 292 kullanıcı, 87 uygulama, 76.247 orijinal oturum. Notebook'taki birleştirme sonrası: 599.635 etkileşim, 33.220 oturum | Öneri PDF'indeki sayılar doğru |
| 2026-12-07 | **Olay tipleri:** Opened 1.673.261 · Closed 1.667.014 · User Interaction 313.829 · Broken 4.485 | Gürültülü olaylar temizlenecek |
| 2026-12-07 | **Kayıt süresi çok değişken:** ortalama 15,7 gün, medyan 4,8 gün; 32 kullanıcıda < 1 gün, 116 kullanıcıda < 3 gün; en uzun ~220 gün | Test kullanıcısında ≥ 24 saat şartı; "ısınma" rozeti |
| 2026-12-07 | **Saat dağılımı:** 00–03 yoğun, 09 en düşük, 20–21 en yüksek. Zaman damgaları UTC olabilir | **Açık:** EDA'da doğrulanacak; gece özelliği buna göre tanımlanacak |
| 2026-12-07 | **Dosya biçimi:** `lsapp.tsv.gz` içinde tar arşivi var. İlk satıra tar başlığı, sona boş dolgu satırı karışıyor | Veri okunurken ayıklanacak |
| 2026-12-07 | **Bellek sızıntısı:** scikit-learn, Windows + MKL ortamında KMeans için bellek sızıntısı uyarısı veriyor (GMM başlangıçta KMeans kullanır) | `OMP_NUM_THREADS=2` |
| 2026-12-07 | **PowerShell 5.1 tırnak sorunu:** Python'a `-c` ile verilen koddaki çift tırnaklar bozuluyor | Python kodu dosyaya yazılıp öyle çalıştırılır |
| 2026-12-07 | **conda kullanım şartları:** Ortam kurulurken conda, kanalların kullanım şartlarını kendi ayarıyla otomatik kabul etti | Bilgi |
| 2026-12-14 | **Eksik özellik:** Öneride tanımlanan 4 özellik uygulamanın türünü içermiyor. Bu haliyle Sandbox'taki 6 uygulama riski aynı şekilde etkilerdi | K-16 |
| 2026-12-14 | **git ve PATH:** Asistanın kabuğunda `git` PATH'te değil | Tam yol kullanılır: `C:\Program Files\Git\cmd\git.exe` |
| 2026-12-14 | **Etkileşimsiz kabuk:** Asistanın kabuğu GitHub giriş penceresini açamıyor ("terminal prompts disabled") | İlk push kullanıcının Terminal panelinde yapıldı. Kimlik artık Windows'ta kayıtlı |
| 2026-12-14 | **Eksik araçlar:** Docker ve Node kurulu değil; `dijital` ortamında pytest yok, httpx var | Docker yerelde test edilmez (K-37); pytest kodlama başlarken kurulur |
| 2026-12-14 | **Sürüm bağımlılığı:** `model.joblib`, aynı scikit-learn sürümüyle yüklenmek zorunda | Sunucuda `scikit-learn==1.9.1` ve `numpy==2.5.4` sabitlenir (K-42) |
| 2026-12-14 | **Linux kuru çözümleme:** Sunucu bağımlılıkları `manylinux` + Python 3.12 için çözüldü; `scikit-learn==1.9.1` ve `numpy==2.5.4` wheel'leri mevcut. Sunucuda starlette 1.10.0 ve pydantic 2.14.4 gelir (yerelde 1.3.1 ve 2.14.3) | Bunlar model dosyasına girmediği için sorun yok |
| 2026-12-14 | **Etkileşim sayısı:** Broken atılınca 599.607 etkileşim / 33.225 oturum. Broken dahil edilince notebook'la **birebir** 599.635 / 33.220 | Fark yalnızca 4.485 Broken olayının atılmasından |
| 2026-12-14 | **Sıfır süreli etkileşimler:** etkileşimlerin %59,3'ü 0 dk (aynı saniyede aç-kapa). 60 dk'da kırpılanlar %0,22 ama toplam dakikanın %14,3'ü | Faz 3: `switch_rate` geçiş sayar, dakika özellikleri bunlardan etkilenmez; kırpma toplamı belirgin etkiler |
| 2026-12-14 | **Saatlik dağılım:** ham veride en düşük 09:00 (%1,5), en yoğun 17–21. UTC−5 ile en düşük 04:00. Uygulamalar (Verizon, Walmart, Robinhood, PCH) ABD'yi işaret ediyor | K-58 |
| 2026-12-14 | **Kayıt süreleri:** 292 kullanıcının 259'u ≥ 24 sa, 201'i ≥ 48 sa; medyan 113 sa, en uzun 220 gün | Test kullanıcısı sayısı Faz 3'te ayrımdan sonra |
| 2026-12-14 | **Kategori dakika payları:** messaging %39,7 · social_video %29,6 · browser %17,2 · other %13,5 | |
| 2026-12-14 | **Bölme ve pencereler:** eğitim 233 / test 59 kullanıcı. Pencere: eğitim 19.974 (215 kullanıcı; medyan 92/kullanıcı; 81 kullanıcı 168'e kırpıldı), test 12.884 (55 kullanıcı). Kısa kayıt nedeniyle 18 eğitim ve 4 test kullanıcısının penceresi yok | Faz 4 bu tabloyla eğitilir |
| 2026-12-14 | **Replay'e uygun test kullanıcısı:** kaydı ≥ 24 sa olan 53, ≥ 48 sa olan 41 | Canlı Akış kullanıcı listesi için yeterli |
| 2026-12-14 | **Boş pencereler:** 46.012 boş çapa atıldı (çoğu uzun kayıtlardaki boşluklar). Yalnızca süresi 0 etkileşimleri olan 293 pencere (%0,9) kaldı; `total_min_24h = 0` | K-62 tanımı: hiç etkileşim yoksa boş |
| 2026-12-14 | **Özellik dağılımı:** `switch_rate` 99. yüzdelik 104,7, en büyük 431 (372 pencere > 100); `mean_session_min` en büyük 239 dk | Aykırı değerler Faz 4'te Yeo-Johnson ve %1–%99 kırpma ile ele alınır |
| 2026-12-14 | **Süre:** pencere başına özellik hesabı **0,11 ms** (hedef < 5 ms); bütün pencereler 11,5 s | What-If 49 nokta ≈ 5 ms; 500 ms bütçesine rahat sığar |
| 2026-12-14 | **Model:** `full`, **K = 8**, yüksek risk bileşeni 6 (eğitim pencerelerinin %20,8'i; risk indeksi 0,70; 6 özelliğin hepsi ortalamanın üstünde, en belirgin son 1 saat 26 dk / 24 sa 345 dk / saatte 27 geçiş). **Kararlılık 0,834** (çiftler 0,72–0,92); yedek plana gerek kalmadı. Eğitim 32 s | K-65 |
| 2026-12-14 | **BIC aralık sınırında:** 2 → 8 arası sürekli düşüyor (164.078 → 22.492); K = 8 aralığın üst sınırı | Model sekmesinde not olarak gösterilir (K-67) |
| 2026-12-14 | **Sıfır yığılması gerçekleşti:** 4 bileşende son 1 saat = 0, 3'ünde gece oranı = 0, 3'ünde sosyal oran = 0. Yüksek risk bileşenini etkilemiyor; düşük riskli tarafı parçalıyor | Önceden öngörülmüştü; kullanıcıyla değerlendirildi |
| 2026-12-14 | **Keskin olasılıklar:** test pencerelerinde risk < 30: 10.554 · 45–65: **147** (%1,1) · ≥ 75: 1.972. Yüksek risk payı eğitim %20,8 / test %17,1; ood eğitim %5,4 / test %7,1 | Faz 5: What-If eğrisi ve gösterge sıçrayabilir; eğriler görülünce yeniden değerlendirilecek |
| 2026-12-14 | **What-If keşfi (150 test penceresi):** ortalama risk 240 dk'da sosyal 71 / WhatsApp-Chrome 56; eşiğe ulaşan %66 / %48. Pencere bazında 60. dk'da %57 eşit, %20'sinde WhatsApp yüksek. Eşiği aşan eğriler ~10 dk'da aşıyor (sıfır yığılması: 10 dk kullanım "son 1 saat = 0" bileşenlerini düşürüyor); güvenli süre çoğunlukla 5–15 dk ya da > 4 sa | K-68 |
| 2026-12-14 | **`reg_covar` denendi, reddedildi:** 0,01'de sıçrama 18 → 2,8 ve kararlılık 0,99, ama risk uzun kullanımda düşüyor (45 → 36) ve sosyal/diğer farkı kayboluyor (44/42). 0,05–0,2'de WhatsApp bazen daha hızlı | Güvenli süre kavramıyla çelişir; model değiştirilmedi |
| 2026-12-14 | **Canlı akış ve profiller:** 53 kullanıcı (12'si ısınmalı, tek günlük). Profiller: Düşük risk 0,0 (bant 10.554), Orta 56,2 (bant 147), Yüksek 94,9 (bant 1.972). `artifacts/` 760 KB | < 10 MB |
| 2026-12-14 | **K-16 canlı akış kullanıcılarında:** günün sonundaki pencerelerde ortalama eğri 60/120/240 dk: sosyal 52,8 / 60,3 / 62,7 · WhatsApp-Chrome 51,2 / 55,1 / 55,3. 60. dk'da fark küçük (1,6) | Test ortalama düzeyde geçiyor (K-68) |
| 2026-12-14 | **Yerel süre:** skor uç noktaları HTTP üzerinden 9–29 ms (What-If dahil) | Hedef < 500 ms |
| 2026-12-14 | **Render süreleri (sıcak, Frankfurt):** canlı skor 105–128 ms, Sandbox skoru 102–182 ms, diğer uç noktalar ~100–110 ms | INTENT 7 (< 500 ms) sağlandı |
| 2026-12-14 | **JS güvenli süre:** tarayıcıdaki `safeMinutes`, 53 kullanıcı × 5 eşikte (265 durum) Python `safe_minutes` ile birebir aynı | K-73 |
| 2026-12-14 | **Eşik kaydırıcısı:** güvenli süre, bant ve eşik çizgisi 1,8 ms'de güncelleniyor; sunucuya istek gitmiyor | DESIGN Başarı 3 (≤ 1 sn) |
| 2026-12-14 | **Kontrast:** kullanılan 11 metin/arka plan çiftinin en düşüğü 5,18:1 (`on-risk` / `risk-high`) | DESIGN Başarı 4 (≥ 4,5:1) |
| 2026-12-14 | **Gerçek dağılım dışı durum:** kullanıcı 101'in günü başında ve Yüksek profil + 1 sa Instagram senaryosunda `ood=true`; şerit sayfayı kaydırmadan sığıyor | DESIGN Başarı 6 |
| 2026-12-14 | **Grafik tuzağı:** Chart.js kapsayıcısı esnek yükseklikte olunca sütunu uzatıp sayfayı kaydırıyor | Grafik yükseklikleri CSS'te sabit (200 / 190 px) |
| 2026-12-14 | **Render ölçümleri:** sıcak `/api/health` ~0,10 s (Frankfurt). 18 dk boşta bekledikten sonra **soğuk başlangıç 17,4 s**; hemen ardından 0,18 s | Demodan en az 1 dk önce `/api/health` açılarak servis uyandırılır |
| 2026-12-14 | **pytest uyarıları:** starlette TestClient için `httpx` ve anyio kullanımdan kalkma uyarıları veriyor | Kütüphane içi uyarı; testleri etkilemiyor |
| 2026-12-14 | **127.0.0.1 sayfası:** Git Credential Manager'ın tarayıcı akışında açılan beyaz `127.0.0.1` sayfası normaldir; yetki yerel olarak teslim edilir | Kullanıcıya açıklandı |

| 2026-12-14 | **Sandbox sıçraması (kullanıcı bildirdi):** Düşük profil + 15 dk YouTube → %1 → %96. Test pencerelerinde risk–son 1 saat r = 0,72, risk–toplam r = 0,49; ara değer (%45–65) pencerelerin %1,2'si. "Düşük kullanım" profili 349 dk'lık bir günün 01:00'i | K-78, K-81 |
| 2026-12-14 | **Prototipler (59 test kullanıcısı, 984 çapa):** yumuşak beklenen puan, son 1 saatsiz 5 özellik, dakika tabanlı (C1, C2), K × kovaryans × üst bileşen ızgarası, sıcaklık. Yalnızca diag K = 8, T = 2 geri düşüş dışındaki bütün testleri geçti; düşüşün tamamı WhatsApp eğrilerinde (%7,5, en büyük 79 puan), YouTube %0 | K-79, K-80 |
| 2026-12-14 | **Render ölçümü (16,5 dk beklemeden sonra):** ilk `/api/health` 210 ms, ilk sayfa 184 ms; 5 canlı skor 97–121 ms, 5 Sandbox skoru 106–117 ms, model özeti 107 ms. Servis uykuya geçmemiş görünüyor; soğuk başlangıç bu kez ölçülemedi (Faz 1'de 17,4 s) | INTENT kriter 7 |
| 2026-12-14 | **Dağılım dışı (yeni model):** test pencerelerinde %8 (eski %7,1). Varsayılan Canlı Akış kullanıcısı 5, gece kullanımı 171 dk sınırını aştığı için oynatmanın %47'sinde uyarılı | K-83 |
| 2026-12-20 | **Gece dakikası sıfır yığılmalı:** eğitim pencerelerinin %34,4'ünde gece = 0; diag GMM'nin bir bileşeni bu değere yapıştı. Kullanıcı 158'de 00:07'de risk 0 → 91. Geçerlilik sorunu: yoğun + sosyal > 150 dk test pencerelerinde gece = 0 olan 38'inin risk medyanı %0, gece > 0 olan 789'unun %95. Varyans tabanı 4 özellikle sorunu çözmedi | K-84 |
| 2026-12-20 | **YouTube geri düşüşü (gecesiz model):** test kullanıcılarında 984 eğrinin 1'i; kullanıcı 33, 12:00, ilk 5 dk %29 → %23 (5,2 puan), sonra %93'e çıkıyor. Eğitimde %0 | K-84 |
| 2026-12-20 | **Dağılım dışı (gecesiz model):** test pencerelerinde %7,1 | — |

## Karar defteri — Niye böyle?

| ID | Tarih | Karar | Gerekçe | Nerede |
|---|---|---|---|---|
| K-01 | 2026-12-07 | Ayrı conda ortamı `dijital`, Python 3.12 | `base` ortamını korumak; 3.14 çok yeni; ortam tekrar kurulabilir olsun | CLAUDE.md Stack |
| K-02 | 2026-12-14 | Birincil kullanıcı **jüri ve eğitmenler** | Eğitim projesi; amaç ikna edici bir canlı demo | INTENT Kullanıcı |
| K-03 | 2026-12-14 | Teslim süresi **~2 gün**; öncelik "demoda çalışan uçtan uca akış" | Kullanıcının kısıtı | INTENT Bağlam |
| K-04 | 2026-12-14 | **Doğrulama:** BIC + yorumlanabilirlik + kararlılık (5 seed, ≥ %80). Vekil etiket ve AUC yok | Veride etiket yok; dürüst ve gösterilebilir ölçüt | INTENT 6 |
| K-05 | 2026-12-14 | İki mod da (Canlı Akış ve Sandbox) **zorunlu** | Aynı model ve backend'i kullandıkları için ek maliyet sınırlı | INTENT 8 |
| K-06 | 2026-12-14 | Risk eşiği **ayarlanabilir**: varsayılan %70, aralık %50–%95 | Etkisi demoda jüriye gösterilebilsin | INTENT 2, DESIGN |
| K-07 | 2026-12-14 | **Bulutta herkese açık link** | Jüri kurulum yapmadan erişsin | INTENT 8 |
| K-08 | 2026-12-14 | Sandbox'ta 6 uygulama: YouTube, Instagram, Facebook, Twitter, WhatsApp, Chrome | Hepsi LSApp'te var ve tanıdık | INTENT 5 |
| K-09 | 2026-12-14 | API yanıt süresi **< 500 ms**; kararlılık eşiği ≥ %80 (önce 200 ms ve %90 önerilmişti, gevşetildi) | Ücretsiz bulut planı ve 2 günlük süre | INTENT 6–7 |
| K-10 | 2026-12-14 | Arayüz dili **Türkçe** | Kullanıcı tercihi | INTENT 8, DESIGN |
| K-11 | 2026-12-14 | Sandbox **gerçek profil pencereleriyle** başlar (düşük, orta, yüksek ya da bir test kullanıcısı); sentetik profil yok | Veri gerçek kalsın | INTENT 5, DESIGN B |
| K-12 | 2026-12-14 | **Koyu tema**, tek yeşil vurgu rengi | Projeksiyonda kontrast; risk rengi öne çıksın | DESIGN Overview |
| K-13 | 2026-12-14 | Canlı Akış hızı **60× / 360× / 720×** (varsayılan 720×, yani 24 sa ≈ 2 dk) | Demoda hızlı geçilsin, ilginç anlarda yavaşlatılabilsin | DESIGN A |
| K-14 | 2026-12-14 | Renk bantları **eşiğe göre kayar** (eşik − 20 / eşik) | Eşik değişince anlam tutarlı kalsın | DESIGN Colors |
| K-15 | 2026-12-14 | Üçüncü sekme **Model**: BIC grafiği, küme profilleri, gerekçe, kararlılık | K-04'teki doğrulamayı jüriye doğrudan göstermek | DESIGN C |
| K-16 | 2026-12-14 | **5. özellik: "sosyal medya + video oranı"** (öneri PDF'inden sapma) | Bu özellik olmadan 6 uygulama riski aynı şekilde etkilerdi | DESIGN B, TRD ⏳ |
| K-17 | 2026-12-14 | Sandbox'ta zaman **+5 dk / +15 dk / +1 sa** düğmeleriyle ilerler; her basış tek API çağrısı | Kontrollü ve net adımlı demo | DESIGN B |
| K-18 | 2026-12-14 | Yalnızca masaüstü, en küçük ekran **1366×768**; mobil kapsam dışı | Laptop ve projeksiyon; süre kısıtı | DESIGN Layout |
| K-19 | 2026-12-14 | DESIGN.md **Google Labs `design.md` (alpha)** formatında; bölüm başlıkları İngilizce, içerik Türkçe | Slayttaki "açık format" kuralı; ayrıştırıcı başlıkları tanısın | DESIGN |
| K-20 | 2026-12-14 | Frontend **vanilla HTML/CSS/JS + Chart.js**, FastAPI tarafından sunulur | Derleme adımı yok, tek servis, tek dağıtım | CLAUDE Stack |
| K-21 | 2026-12-14 | Dağıtım **Render** (ücretsiz plan) | GitHub'dan otomatik dağıtım; FastAPI için basit | CLAUDE Stack |
| K-22 | 2026-12-14 | **pytest**; kod tanımlayıcıları İngilizce, yorumlar Türkçe | Kritik kısımlar (sızıntı, özellik, What-If, API) test edilsin | CLAUDE Kurallar |
| K-23 | 2026-12-14 | **Çelişki sırası:** kapsamda INTENT, arayüzde DESIGN, teknikte TRD kazanır; CLAUDE hiçbirini geçersiz kılamaz | Slayttaki "çelişkide DESIGN kazanır" kuralının genelleştirilmesi | CLAUDE Kurallar |
| K-24 | 2026-12-14 | `random_state=42`; `OMP_NUM_THREADS=2` | Tekrarlanabilirlik; Windows bellek sızıntısı | CLAUDE Kurallar |
| K-25 | 2026-12-14 | **Git düzeni:** tek dal `main`; Conventional Commits; **her push'tan önce kullanıcı onayı**; `--force` yasak | Hız ve güvenlik; jüri deposu temiz kalsın | CLAUDE Kurallar |
| K-26 | 2026-12-14 | Şimdilik kendi hesapta **private geçici depo**. Jüri deposu açılınca (beklenen: `github.com/edasaruhan/SIC_AI_18_Capstone_SametDemirkaya`) `jury` adıyla eklenir ve geçmiş oraya push edilir | Render 1. gün test edilebilsin; jüri deposuna Render bağlanamayabilir; yedek | CLAUDE Stack |
| K-27 | 2026-12-14 | Depo **boş ve SHA-1** olarak açıldı (README, .gitignore ve lisans yok) | Geçmiş birleştirmesi gerekmesin; jüri deposu ve araçlarla uyum | CLAUDE Stack |
| K-28 | 2026-12-14 | Ham veri (`lsapp.tsv.gz`) ve öneri dosyaları (PDF/DOCX) **depoda** | Jüri her şeyi tek yerde görsün ve sonuçları yeniden üretebilsin | CLAUDE Stack |
| K-29 | 2026-12-14 | Commit e-postası **GitHub noreply** (`…+sametdemirkaya@users.noreply.github.com`) | Gerçek e-posta herkese açık geçmişte görünmesin | git global config |
| K-30 | 2026-12-14 | ROADMAP **tam 8 kilometre taşı** (durak) olarak yazılır; karne bu 8 durağı izler | Memory slaytındaki "sekiz duraklı yolculuk" | MEMORY Karne, ROADMAP ⏳ |
| K-31 | 2026-12-14 | MEMORY kayıtları **görev bazlı**, tek satır | Dosya kısa ve okunur kalsın; ara kararlar kaybolmasın | MEMORY Kurallar |
| K-32 | 2026-12-14 | Kararları **asistan otomatik ekler**; kullanıcı push onayında görür | Hız; "yeni kararı hemen ekle" ilkesi | MEMORY Kurallar |
| K-33 | 2026-12-14 | Belgeleme aşamasında **her belge 10/10 olunca** ayrı bir `docs:` commit'i atılır; push öncesi onay alınır | Geri dönülebilir iz; küçük ve okunur commit'ler | MEMORY, CLAUDE Kurallar |
| K-34 | 2026-12-14 | **6. özellik: `total_min_24h`** (öneriden ikinci sapma). DESIGN'da 6 özellik kartı (v1.1) | Hiçbir özellik toplam kullanımı doğrudan ölçmüyordu; "güvenli ekran süresi" ile doğrudan ilgili | TRD 2, DESIGN A/C |
| K-35 | 2026-12-14 | **Saat dilimi:** EDA'da saatlik dağılımdan tek bir sabit fark (`TZ_OFFSET_HOURS`) belirlenir ve bütün veriye uygulanır | Gece oranı doğru saate göre hesaplansın | TRD 2 |
| K-36 | 2026-12-14 | Eğitimde kullanıcı başına **en fazla 168 saatlik çapa** (7 gün); fazlası seed 42 ile örneklenir | Uzun kayıtlı birkaç kullanıcı modeli domine etmesin | TRD 2 |
| K-37 | 2026-12-14 | **Docker:** `python:3.12-slim`, tek aşama. Docker Desktop kurulmaz; imaj yalnızca Render'da derlenir. Render ortam tipi Docker (K-21'i ayrıntılandırır) | Kurulum maliyeti; 1. gün iskelet sürümle Render'da erken test | TRD 5 |
| K-38 | 2026-12-14 | **Chart.js repoya dahil** (`web/vendor/chart.umd.min.js`); indirme kullanıcı onayıyla | Demo bir CDN'e bağlı kalmasın | TRD 1 |
| K-39 | 2026-12-14 | **Kararlılık ölçütü Jaccard**: 5 seed, 10 çift, ortalama ≥ 0,80; tutmazsa önce `diag` kovaryans, sonra K − 1 denenir | Daha sıkı ve savunması kolay | TRD 3 |
| K-40 | 2026-12-14 | **What-If ufku 240 dk, adım 5 dk** (49 nokta); ulaşılmazsa `null`, arayüzde "> 4 sa" | < 500 ms hedefine sığar | TRD 3 |
| K-41 | 2026-12-14 | **Mimari:** çevrimdışı pipeline → `artifacts/` (repoya commit, < 10 MB) → durumsuz FastAPI. Sandbox durumu tarayıcıda tutulur. Güvenli süre ve renk bandı tarayıcıda What-If eğrisinden hesaplanır. Özellik kodu `app/scoring.py` içinde ortak | Render yeniden başlasa da durum kaybolmasın; eşik değişimi ≤ 1 sn; eğitim ve sunucu aynı formülü kullansın | TRD 1, 4 |
| K-42 | 2026-12-14 | Sunucu bağımlılıkları yalnızca fastapi, uvicorn, numpy, scikit-learn ve joblib (pandas yok); `scikit-learn==1.9.1` ve `numpy==2.5.4` sabit | 512 MB RAM'e sığsın; model dosyası yüklenebilsin | TRD 5 |
| K-43 | 2026-12-14 | **TRD teknik varsayılanları:** 60 dk'yı aşan etkileşim kırpılır; GMM `full`, K = 2–8, `n_init=5`; yüksek risk bileşeni = en yüksek z-ortalama indeksi; özellikler %1–%99'a kırpılır (kırpılınca `ood`); profil aralıkları < 30 / 45–65 / ≥ 75; replay günü veri ≥ 48 sa ise ikinci gün | Sade, açıklanabilir ve test edilebilir başlangıç; EDA ve eğitimde gerekirse yeni kararla değişir | TRD 2–3 |
| K-44 | 2026-12-14 | **Kesme sırası** (süre yetmezse): 1) animasyon ve nabız efekti, 2) Model sekmesinde BIC grafiği yerine tablo, 3) Canlı Akış'ta yalnızca 720×. INTENT kriterleri asla kesilmez | Demo akışını bozmadan zaman kazanmak | ROADMAP |
| K-45 | 2026-12-14 | Faz 4 sonunda **model sonuçları kullanıcı onayına** sunulur (K, profiller, gerekçe); onay gelmeden Faz 5'e geçilmez | Jüriye anlatılacak model hikâyesi erken netleşsin | ROADMAP Faz 4 |
| K-46 | 2026-12-14 | Render hesabını **kullanıcı Faz 1'de açar** ve depoyu bağlar; asistan adım adım tarif eder | Hesap açma kullanıcıya ait | ROADMAP Faz 1 |
| K-47 | 2026-12-14 | **DESIGN linter'ı çalıştırılmaz**; kontrast elle kontrol edilir (≥ 4.5:1). DESIGN v1.2 | Node yok; 2 günlük süre; kontrastlar zaten hesaplandı | DESIGN Başarı 4, ROADMAP Faz 7 |
| K-48 | 2026-12-14 | Faz 8'de kısa Türkçe **README.md** yazılır | Jüri deposuna giriş noktası | ROADMAP Faz 8 |
| K-49 | 2026-12-14 | Plan: Gün 1'de Faz 1–4, Gün 2'de Faz 5–8 (~22 sa). İskelet dağıtım Gün 1'in ilk işi. Faz, tahminin 1,5 katını aşarsa kesme listesine bakılır | Render ve Docker riskini en başta yakalamak | ROADMAP |
| K-50 | 2026-12-14 | **Oturum ve faz başlangıcı kuralı** (CLAUDE v1.2): Kod yazmadan önce MEMORY Devamlılık → ROADMAP'teki faz → ilgili TRD ve DESIGN bölümleri okunur. Kullanıcıya belge referanslı bir `adım → doğrula` planı gösterilir; onay gelmeden kod yazılmaz | CLAUDE.md her oturumda otomatik yüklenir ama diğer belgeler yüklenmez; yeni oturumlarda ve uzun konuşmalarda kurallara uyum güvenceye alınsın | CLAUDE Kurallar |
| K-51 | 2026-12-14 | Klasörler **kendi fazında** açılır (`pipeline/`, `notebooks/` ve `artifacts/` sonra gelecek). Dockerfile'daki `COPY artifacts/` satırı **Faz 5'te** eklenir | Git boş klasör tutmaz; olmayan klasörü kopyalamak Render derlemesini kırar | Dockerfile, ROADMAP Faz 5 |
| K-52 | 2026-12-14 | **Chart.js 4.6.3** (MIT) sabitlendi. Dosya jsDelivr'den indirildi ve npm paketiyle (sha512 bütünlük kontrolü) birebir aynı olduğu doğrulandı | Tekrarlanabilirlik ve güvenli kaynak | `web/vendor/` |
| K-53 | 2026-12-14 | Yazı tipleri şimdilik **yedek yığınla** tanımlı (Inter → system-ui; JetBrains Mono → Consolas). Font dosyalarının kaynağı **Faz 6**'da kararlaştırılır | Faz 1'de indirme ve dış bağımlılık yok | `web/styles.css` |
| K-54 | 2026-12-14 | `.claude/launch.json` (yerel önizleme ayarı) repoya girmez; `.gitignore`'a eklendi | Yerel yollar içeriyor | `.gitignore` |
| K-55 | 2026-12-14 | Render bölgesi **Frankfurt (EU Central)**, plan **Free**, servis adı `dijital-risk-paneli` | Türkiye'ye en düşük gecikme (< 500 ms hedefi); bölge sonradan değiştirilemez; URL addan türer | Render |
| K-56 | 2026-12-14 | Etkileşim birleştirmede notebook'taki **`>` 1 dk** kuralı kullanılır (TRD'deki "≥" yazımı yerine; kullanıcı onayı) | TRD "data_prep.ipynb kuralı uygulanır" diyor; ~599.635 ile karşılaştırma anlamlı olsun | `pipeline/load.py` |
| K-57 | 2026-12-14 | EDA için `ipykernel` ve `nbconvert` geliştirme bağımlılığı olarak eklenir (kullanıcı onayı) | `notebooks/eda.ipynb` çalıştırılabilsin; sunucuya gitmez | `requirements-dev.txt` |
| K-58 | 2026-12-14 | **Saat farkı = UTC−5** (`config.TZ_OFFSET_HOURS = -5`; K-35'in sonucu, kullanıcı onayı). Tüm zaman damgalarına `clean_events` içinde uygulanır | En düşük kullanım 09:00 → yerel 04:00; ABD Doğu saati (Ocak 2018). Kısıt: tek sabit, diğer ABD dilimlerinde 1–3 sa kayma | `config.py`, `pipeline/load.py`, EDA §a |
| K-59 | 2026-12-14 | **Kategori eşlemesi 87/87** (kullanıcı onayı): social_video 15, messaging 22, browser 5, other 45. E-posta ve telefon görüşmeleri → messaging; müzik/podcast ve oyunlar → other; Google arama uygulaması → browser; Discord → messaging; Quora ve Badoo → social_video | İletişim tek kategoride; K-16 yalnızca sosyal medya ve videoyu kapsar | `config.APP_CATEGORY`, EDA §b |
| K-60 | 2026-12-14 | **`switch_rate` = uygulama değişimi / aktif saat**; aktif saat = penceredeki 24 saatten en az bir etkileşim olan saat sayısı (1–24) (kullanıcı onayı, seçenek A) | Etkileşimlerin %59'u 0 dk; dakikaya bölmek kısa pencerelerde değeri patlatır | `app/scoring.py` |
| K-61 | 2026-12-14 | **Oturum süresi = ilk başlangıçtan son bitişe** (pencereye kırpılmış; ≤ 5 dk aralar dahil). Oturumlar `scoring.py` içinde etkileşimlerden kurulur: önceki bitişten > 5 dk sonra başlayan etkileşim yeni oturum açar (kullanıcı onayı) | Adına uygun tanım; dakika toplamı `total_min_24h`'yi tekrarlardı. Sandbox'ta eklenen etkileşimler de aynı kuralla oturumlanır | `app/scoring.py` |
| K-62 | 2026-12-14 | **Boş pencereler** (hiç etkileşim yok) eğitimden ve test pencerelerinden çıkarılır; sunucuda boş pencere yine 0 hesaplanır (kullanıcı onayı) | Kayıt boşlukları GMM'de yapay bir sıfır kümesi oluşturmasın | `pipeline/build_windows.py` |
| K-63 | 2026-12-14 | Pencere tablosu **`cache/windows.csv.gz`** önbelleğine yazılır; `.gitignore` ve `.dockerignore`'da (kullanıcı onayı) | Faz 4'te tekrarlı eğitimde yeniden hesaplanmasın; repoya ve sunucuya girmez | `.gitignore`, `.dockerignore` |
| K-64 | 2026-12-14 | 168 çapa sınırı **yalnızca eğitim** kullanıcılarına uygulanır; test kullanıcılarının bütün (boş olmayan) pencereleri tutulur | TRD "eğitimde" diyor; testler `fit` edilmez, Faz 5'te profil ve replay için gerekir | `pipeline/build_windows.py` |
| K-65 | 2026-12-14 | **Model onaylandı** (K-45): GMM `full`, K = 8, seed 42, `n_init=5`; yüksek risk bileşeni 6; kararlılık 0,834 | Kurala uygun (BIC minimumu, ≥ 0,80); yüksek risk bileşeni tutarlı ve anlatılabilir | `artifacts/`, `pipeline/train.py` |
| K-66 | 2026-12-14 | **Faz 4 yorumları** (kullanıcı onayı): yedek plan sırası full → diag (BIC ile K) → diag K − 1, olmazsa dur; profiller pencerelerin en olası bileşene atanmasıyla ham birimde; model dosyaları `train.py`'den, `export.py` (live, profiles) Faz 5'te; test pencereleri yalnızca `predict` ile raporlanır; `predict_risk` `app/scoring.py`'de (aynı formül) | TRD'deki boşlukları kapatmak | `pipeline/train.py`, `app/scoring.py` |
| K-67 | 2026-12-14 | **Gerekçe metni** kullanıcı onaylı Türkçe şablonla üretilir (ondalıksız, birimli; z-değeri en yüksek 3 özellik) ve `model_summary.json`'a yazılır; K aralık sınırındaysa **`bic_note`** de yazılır ve Model sekmesinde gösterilir | Jüriye dürüst ve anlaşılır anlatım | `model_summary.json`, DESIGN Akış C |
| K-68 | 2026-12-14 | **K-16 ortalama düzeyde** sınanır (kullanıcı onayı, seçenek A): onaylı model aynen kalır; sosyal medya/video uygulamalarının ortalama What-If eğrisi 60/120/240 dk'da WhatsApp ve Chrome'un üstünde olmalı. Pencere bazında fark garanti değil; güvenli süre iki uçta toplanır. Jüriye: "Model aktif ve yoğun oturumu çabuk tanıyor" | Sosyal oran zayıf ayırt edici (z 0,35); `reg_covar` eğrileri bozuyor; özellik yeniden tasarımı süreye sığmaz | `tests/test_whatif.py` |
| K-69 | 2026-12-14 | **Faz 5 yorumları** (kullanıcı onayı): Sandbox adımında `app: null` = uygulama kapalı, zaman kullanımsız ilerler; adım yoksa devam eden uygulama profilin son kullandığı uygulama; replay günü ilk kayıttan 24 sa sonra başlar (gece yarısına hizalanmaz). API'de 6 uygulama kısa adla (WhatsApp, Chrome), diğerleri LSApp adıyla | DESIGN B.6; Canlı Akış kuralıyla tutarlılık; TRD §3 | `app/api.py`, `config.SANDBOX_APPS` |
| K-70 | 2026-12-14 | **Yazı tipleri depoda** (K-53 kapandı): Inter 4.1 (`InterVariable.woff2`, 352 KB) ve JetBrains Mono 2.304 (`JetBrainsMono-Regular.woff2`, 92 KB), resmi GitHub sürümlerinden; OFL lisans metinleriyle `web/vendor/fonts/` altında | Demo CDN'e bağlı kalmaz (Chart.js ile aynı ilke) | `web/vendor/fonts/` |
| K-71 | 2026-12-14 | **Sıçrama açıklaması:** risk iki skor arasında ≥ 20 puan değişirse risk kartının altında gri satır (saat, eski → yeni risk, göreli en çok değişen özellik); değişen kartlarda ▲/▼. Satır bir sonraki sıçramaya ya da sıfırlamaya kadar kalır. Turuncu şerit yalnızca dağılım dışı için | Keskin olasılıkların (K-68) jüriye açıklanması; 720×'te 1 sn'lik satır okunamaz | DESIGN v1.3 Components |
| K-72 | 2026-12-14 | **Alt bilgi metni:** "Bu skor, kullanım davranışından üretilen bir tahmindir; kesin bir yargı değildir." | DESIGN'daki eski metin "teşhis" kelimesini içeriyordu (CLAUDE Yapma) | DESIGN v1.3 |
| K-73 | 2026-12-14 | **JS testi:** Node olmadığı için JS birim testi yok. `safeMinutes` tarayıcıda Python ile karşılaştırıldı (265/265); pytest statik kontroller yapar: inline stil yok, CSS'te token dışı renk yok, yasak kelime yok, dosyalar sunuluyor | Yeni bağımlılık eklemeden doğrulama | `tests/test_web.py` |
| K-74 | 2026-12-14 | **Oynatma temposu:** gerçek zamanda saniyede 1 adım; adım = hız × 1 sn (720× → 12 dk). Önceki istek sürüyorsa adım atlanır. Canlı Akış ilk ısınmasız kullanıcıyla, Sandbox Orta profille açılır | Bir gün ≈ 2 dk; Oynat 1 tıklama; Sandbox'ta ilk skor değişimi 2 tıklama | `web/app.js` |
| K-75 | 2026-12-14 | **Gerekçe metninin son cümlesi kaldırıldı** ("Skor davranışsal bir göstergedir, tıbbi teşhis değildir."): `train.py` şablonundan ve `model_summary.json`'dan; model yeniden eğitilmedi. Test, dosyadaki metnin şablon çıktısıyla aynı olduğunu doğrular | Yasak kelime; alt bilgi aynı uyarıyı zaten her sekmede gösteriyor (K-72) | `pipeline/train.py`, `tests/test_model.py` |
| K-76 | 2026-12-14 | **"Sandbox" ve "What-If" ürün terimi olarak kalır**; Türkçe tarama bunların dışındaki İngilizceyi arar | DESIGN'da tanımlı adlar; arayüzde DESIGN kazanır | DESIGN Akış B |
| K-77 | 2026-12-14 | **Model sekmesi yerleşimi:** 12 sütunun 5'i sol (BIC, kararlılık, veri özeti), 7'si sağ (tablo, gerekçe). Tabloda bileşenler risk indeksine göre sıralı ve 1'den numaralı (dosyadaki bileşen 6 → arayüzde 7); başlıklar kısa, tam ad `title`'da. Kararlılık sayısı `headline` boyutunda (`display` yalnızca iki büyük sayı için) | 1366×768'e kaydırmasız sığması; DESIGN Typography | `web/` |
| K-78 | 2026-12-14 | **Dakika tabanlı 4 özellik:** `total_min_24h`, `social_video_min`, `night_min`, `mean_session_min`. `switch_rate`, `last_hour_min` ve oranlar modelden çıktı; arayüz yalnızca bu 4 kartı gösterir (kullanıcı onayı) | Sandbox'ta 15 dk riski %1 → %96 çıkarıyordu: risk ~ son 1 saat (r = 0,72), 10–15 dk'da %0 → %53 yüksek risk payı. Dakika özellikleri kullanıma devam edince azalmaz | TRD §2, DESIGN Akış A |
| K-79 | 2026-12-14 | **Seçim kuralı ve sıcaklık:** adaylar {full, diag} × K 2–8; önce eğitim kullanıcılarında Sandbox davranış testleri, geçenlerde BIC minimumu. Risk = sıcaklıklı olasılık, T = 2 (kullanıcı onayı) | Yalnızca BIC, full K = 8'i seçiyordu: eğrilerin %27'sinde geri düşüş, 25 puanlık 5 dk sıçrama. Prototipte diag K = 8, T = 2 bütün testleri geçti; Jaccard 0,988. Seçim test kullanıcılarında yapılsaydı sızıntı olurdu | INTENT kriter 6, TRD §3 |
| K-80 | 2026-12-14 | **WhatsApp geri düşüşü kabul edilir:** "geri düşmez" testi YouTube'da kesin, WhatsApp'ta eğrilerin ≤ %10'u (kullanıcı onayı) | Mesajlaşma toplamı artırır ama sosyal medya süresini artırmaz; pencere "yoğun sosyal medya" örüntüsünden uzaklaşır (prototipte %7,5) | TRD §3, DESIGN Akış B |
| K-81 | 2026-12-14 | **Profiller kullanım miktarına göre, 4 profil:** Düşük < 60, Orta 120–240 dk; yoğun (> 360 dk) günler ikiye: sosyal medya < 30 dk ve > 200 dk. Her gruptan 4 özelliğin medyanına en yakın gerçek test penceresi (kullanıcı onayı, iki tur) | Eski "Düşük kullanım" risk < 30'a göre seçilmişti; aslında 349 dk'lık bir günün 01:00'i. Yalnızca toplama göre seçilen "Yüksek" 467 dk ama sosyal medyası 6 dk çıktı (risk %0,7): yoğun günlerin 767'sinde sosyal < 30 dk (risk medyanı %0,2), 761'inde > 200 dk (%95,4) | TRD §3, DESIGN Akış B |
| K-82 | 2026-12-14 | **Teslim 7 gün uzadı** (kullanıcı); Faz 8'den önce Faz 7B eklendi | Sandbox modelin ve projenin çalışabilirliğini göstermek için kritik (kullanıcı) | ROADMAP v1.1 |
| K-83 | 2026-12-20 | **Canlı Akış varsayılan kullanıcısı:** ısınmasız, dağılım dışı payı 0 ve riski eşiği geçen ilk kullanıcı; yoksa ısınmasız ilk kullanıcı. Canlı JSON'a `ood_share`, kullanıcı listesine `ood_share` ve `peak_risk` eklendi (kullanıcı onayı) | Eski varsayılan 5, oynatmanın %47'sinde dağılım dışı uyarısı gösteriyordu. Gecesiz modelde kural yine 5'i seçiyor (%95, uyarısız) | DESIGN Akış A |
| K-84 | 2026-12-20 | **Gece özelliği çıktı, 3 özellik:** `total_min_24h`, `social_video_min`, `mean_session_min`. Adaylara varyans tabanı (`reg_covar` ∈ {1e-6, 0,05, 0,1}) eklendi. YouTube geri düşüş sınırı kesin 0 yerine eğrilerin ≤ %1'i (kullanıcı onayı, iki karar) | Gece dakikası sıfır yığılmalı, skor 0 → 91 sıçrıyordu. Sınır, test sonucu (1/984) görüldükten sonra gevşetildi; bu dürüstçe kayıtlı. Eğitimdeki seçim değişmedi (diag, 1e-06, K = 6; daha düşük BIC'li diag K = 8 eğitimde de > %1 düştü). Alternatif (sınır kesin, sonraki aday) test verisini seçime karıştırırdı | TRD §2, §3; DESIGN Akış A |

## Teslim kanıtı — INTENT başarı kriterleri (2026-12-14, güncelleme 2026-12-20)

| # | Kriter (INTENT) | Durum | Kanıt |
|---|---|---|---|
| 1 | Risk 0–100 sürekli, her yeni kullanımdan sonra güncellenir | ✅ | Risk = 100 × GMM olasılığı (`test_risk_is_bounded_and_orders_profiles`). API herhangi bir an için skor hesaplar; Canlı Akış her oynatma adımında (60×'te 1, 720×'te 12 simüle dk), Sandbox her adımda günceller. Not: Canlı Akış tek tek olaylarda değil, adımlarda güncellenir |
| 2 | Güvenli süre dk olarak; eşik ayarlanabilir (vars. %70); aşıldıysa 0 | ✅ | `test_safe_minutes_rules`, `test_threshold_change_is_consistent`; kaydırıcı %50–%95, güncelleme 1,8 ms; JS = Python 265/265 (K-73) |
| 3 | Kullanıcı bazlı %80/%20, 0 sızıntı | ✅ | 233 / 59 kullanıcı; `test_split_is_disjoint_complete_and_deterministic`, `test_meta_fit_users_are_training_users_only` |
| 4 | Canlı Akış görülmemiş test kullanıcısının 24 saatini oynatır | ✅ | 53 test kullanıcısı (12'si ısınma rozetli); `test_live_users_and_replay_day`; canlıda oynatma kontrol edildi (Faz 6–7) |
| 5 | Sandbox: başlangıç profili + 6 uygulama + zaman; her tıklamada skor | ✅ | Gerçek test pencerelerinden 4 profil (K-81) + 53 kullanıcı; `test_sandbox_profiles_and_score_latency`; davranış testleri test kullanıcılarında (`test_sandbox_behavior.py`, Faz 7B) |
| 6 | BIC + yorumlanabilirlik + kararlılık ≥ %80 | ✅ | Davranış testlerini geçen adaylarda BIC minimumu: diag, taban 1e-06, K = 6 (`test_chosen_candidate_is_bic_minimum_among_passing`, K-79, K-84); gerekçe metni (`test_rationale_matches_template_and_language`); kararlılık %97, 10 çiftte %95–%100 (`test_stability_meets_threshold`); hepsi Model sekmesinde |
| 7 | Tek tahmin + What-If bulutta < 500 ms | ✅ | Render (Frankfurt, sıcak): Faz 5'te canlı skor 105–128 ms, Sandbox 102–182 ms. Faz 8 (2026-12-20, gecesiz model): tarayıcıda Sandbox 102–160 ms; curl ile her istekte yeni TLS bağlantısıyla canlı skor 276–333 ms. Soğuk başlangıç (21 dk boşta) 22,8 s; ardından ~0,3 s |
| 8 | İki mod teslimde çalışır, herkese açık link, Türkçe arayüz | ✅ | https://dijital-risk-paneli.onrender.com (kurulumsuz); üç sekme canlıda kontrol edildi; Türkçe tarama (Faz 7). Not: GitHub deposu private; kod jüri deposuyla paylaşılacak |

## Devamlılık — Kaldığımız yer

**Şu an:**
- Aşama: **Faz 7B tamam**, ek düzeltme: gece özelliği çıktı (K-84) ve varsayılan kullanıcı kuralı (K-83); 56 test; `d7046c0` canlıda kontrol edildi. **Faz 8 tamam** (README, kanıt tablosu, canlı ölçümler); yalnızca jüri deposu bekliyor.
- Kod: `app/` (main, api, schemas, artifacts, scoring), `pipeline/` (load, build_windows, train, export), `web/` (index, styles, app.js, vendor: Chart.js + yazı tipleri), `tests/` (56 test), `artifacts/` (model, live/, profiles). Yeniden üretim: `build_windows` → `train` → `export`.

**Sıradaki:**
- Jüri deposu açılınca: `jury` uzak deposu eklenir, tüm geçmiş push edilir (K-26, onayla).
- Demodan en az 1 dk önce `/api/health` açılarak servis uyandırılır (soğuk başlangıç ~23 s).
- Kullanıcı her belgeyi ayrı bir turda ve bir slayt görseliyle ister. Kodlamaya ancak açıkça izin verince geçilir.

**Çalışma şekli (kullanıcı tercihi):**
- Her belge, gönderilen görseldeki standarda birebir uyarak yazılır.
- Belge yazıldıktan sonra kendine 10 üzerinden puan verilir.
- Puan 10/10 olana kadar seçenekli kısa sorular sorulur; belge cevaplara göre güncellenir.

**Bekleyen işler:**
- [x] TRD'ye taşınacaklar: özellik formülleri, kategori eşlemesi kuralı, klasör yapısı, API sözleşmesi, Render ayarları (2026-12-14, TRD v1.0).
- [x] Saat farkı UTC−5 olarak belirlendi (K-58).
- [x] 87/87 kategori eşlemesi `config.APP_CATEGORY`'de (K-59).
- [x] `pytest` 9.1.1, `dijital` ortamına kuruldu.
- [x] Chart.js 4.6.3 indirildi ve doğrulandı (K-52).
- [x] `CLAUDE.md` belge tablosundaki ⏳ işaretleri kaldırıldı (CLAUDE v1.1).
- [x] DESIGN linter'ı: çalıştırılmayacak, elle kontrol yapılacak (K-47).
- [x] Render servisi kuruldu ve canlı; soğuk başlangıç 17,4 s (K-46, K-55).
- [x] Yazı tipleri depoya eklendi (K-70).
- [x] Keskin olasılıkların What-If'e etkisi değerlendirildi; model aynı, K-16 ortalama düzeyde (K-68).
- [x] `MEMORY.md` commit'i push edildi (`a11524c`).
- [ ] Jüri deposu henüz açılmadı.
- [ ] Kullanıcıya GitHub'da "Keep my email addresses private" ayarını açması önerildi; kullanıcıda bekliyor.

**Hızlı başvuru:**
- Python: `C:\Users\UKB\anaconda3\envs\dijital\python.exe` (kullanıcı için: `conda activate dijital`)
- Git: `C:\Program Files\Git\cmd\git.exe` · uzak depo: `origin` → `sametdemirkaya/SIC_AI_18_Capstone_SametDemirkaya`
- Push, asistanın kabuğunda giriş isteyebilir. Sorun çıkarsa kullanıcının Terminal panelinde çalıştırılır.
- Canlı: https://dijital-risk-paneli.onrender.com (Render, Frankfurt, Free; soğuk başlangıç 17–23 s)

## İlerleme gözlemi — Karne

**Belgeler**

| Belge | Durum | Sürüm | Tarih | Kanıt |
|---|---|---|---|---|
| INTENT.md | ✅ | v1.0 | 2026-12-14 | `c6e2080` |
| DESIGN.md | ✅ | v1.2 | 2026-12-14 | `c6e2080` → `a49fd99` → `0b90d06` |
| CLAUDE.md | ✅ | v1.2 | 2026-12-14 | `c6e2080` → `0b90d06` → bu commit |
| MEMORY.md | ✅ | v1.0 | 2026-12-14 | `a11524c` |
| TRD.md | ✅ | v1.0 | 2026-12-14 | `a49fd99` |
| ROADMAP.md | ✅ | v1.0 | 2026-12-14 | `0b90d06` |

**Yolculuğun durakları**

| Durak | Ne | Durum | Tarih | Kanıt |
|---|---|---|---|---|
| 0 | Hazırlık: ortam, Git ve belgeler | ✅ (6/6 belge) | 2026-12-07 → 2026-12-14 | `0b90d06` |
| 1 | Kurulum + iskelet dağıtım (Render'da `/api/health`) | ✅ | 2026-12-14 | `3abdab4` + bu commit; canlı `/api/health` 200 |
| 2 | Veri yükleme + EDA (saat farkı, kategori eşlemesi) | ✅ | 2026-12-14 | bu commit; 13 test yeşil, etkileşim sayısı notebook'la birebir |
| 3 | Pencereler + 6 özellik (sızıntısız bölme) | ✅ | 2026-12-14 | bu commit; 21 test yeşil, 0,11 ms/pencere |
| 4 | GMM + doğrulama (BIC, Jaccard ≥ 0,80, kullanıcı onayı) | ✅ | 2026-12-14 | bu commit; K = 8, kararlılık 0,834, kullanıcı onaylı |
| 5 | What-If + API (canlıda < 500 ms) | ✅ | 2026-12-14 | `4e84966` + bu commit; 39 test yeşil, Render'da skor 102–182 ms |
| 6 | Arayüz: Canlı Akış + Sandbox | ✅ | 2026-12-14 | `34391d8` + bu commit; 43 test yeşil, canlıda kontrol edildi |
| 7 | Model sekmesi + cila | ✅ | 2026-12-14 | `1c7bcec` + bu commit; 44 test yeşil, üç sekme canlıda kontrol edildi |
| 7B | Model revizyonu: Sandbox davranışı (K-78–K-84) | ✅ | 2026-12-14 → 2026-12-20 | `6cd6f4b` + `d7046c0` (gece özelliği çıktı, canlıda kontrol edildi); 56 test yeşil, davranış testleri test kullanıcılarında geçti |
| 8 | Final dağıtım + teslim (README, jüri deposu) | ✅ (jüri deposu bekliyor) | 2026-12-20 | bu commit; README 3 özelliğe göre, 8 kriterin kanıtı tabloda, canlı ölçümler; jüri deposu açılınca push edilecek |
