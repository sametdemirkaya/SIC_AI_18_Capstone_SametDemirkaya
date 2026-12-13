# CLAUDE.md

Bu projede çalışan yapay zekâ asistanının kuralları. Kurallar açık yazılır, yasaklar açık yazılır, yeni karar hemen eklenir. Tek dosya, tek kaynak.

**Denge:** Bu kurallar hızdan çok dikkati önceler. Tek satırlık önemsiz işlerde sağduyunu kullan.

> Durum: **ONAYLANDI v1.2** (v1.1: belge tablosundaki yer tutucular kaldırıldı; v1.2: oturum ve faz başlangıcı kuralı eklendi)

## Proje

**Dijital Risk Paneli:** LSApp uygulama kullanım loglarından anlık **risk skoru** (%) ve eşiğe kadar kalan **güvenli ekran süresi** (dk) üreten GMM tabanlı bir MVP. Arayüz Türkçe ve üç sekmeli: Canlı Akış, Sandbox, Model. Hedef kitle jüri; teslim süresi yaklaşık **2 gün**.

| Belge | Rolü | Durum |
|---|---|---|
| `INTENT.md` | Ne ve neden: hedef, başarı kriteri, kapsam dışı | ✅ v1.0 |
| `DESIGN.md` | Arayüz ve deneyim: akışlar, token'lar, bileşenler | ✅ v1.2 |
| `TRD.md` | Teknik gereksinimler: mimari, API, özellikler, klasör yapısı | ✅ v1.0 |
| `ROADMAP.md` | Sıralı görevler ve kilometre taşları | ✅ v1.0 |
| `MEMORY.md` | Tarihli karar ve öğrenim günlüğü | ✅ v1.0 (her görevde güncellenir) |

## Stack

- **Ortam:** Conda `dijital` (Python 3.12). Çalıştırma yolu: `C:\Users\UKB\anaconda3\envs\dijital\python.exe`
- **Veri ve model:** pandas · numpy · scikit-learn (`GaussianMixture`, `PowerTransformer`) · scipy · joblib
- **Backend:** FastAPI · uvicorn
- **Grafikler (EDA ve Model sekmesi):** matplotlib · seaborn
- **Frontend:** Vanilla HTML/CSS/JS ve **Chart.js**. FastAPI tek sayfayı statik olarak sunar; derleme adımı yok. DESIGN token'ları CSS değişkeni olarak tanımlanır.
- **Dağıtım:** **Render** (ücretsiz plan, GitHub'dan otomatik dağıtım). Tek servis: API ve statik arayüz birlikte.
- **Test:** **pytest**. Kodlama başladığında `dijital` ortamına eklenir.
- **Sürüm kontrolü:** Git, tek dal (`main`). Depo adı: `SIC_AI_18_Capstone_SametDemirkaya`.
  - **Şimdilik:** Kullanıcının kendi hesabında **private** geçici depo: `github.com/sametdemirkaya/SIC_AI_18_Capstone_SametDemirkaya`. Depo boş açılır: README, .gitignore ve lisans yok; hash algoritması SHA-1. Depoyu kullanıcı GitHub'da açar, asistan yerel git'i bağlar. Render, 1. günün sonunda bu depodan dağıtım yapar ve kalıcı dağıtım kaynağı olarak kalır.
  - **Jüri deposu açılınca:** Beklenen adres `github.com/edasaruhan/SIC_AI_18_Capstone_SametDemirkaya`. Teslim deposu budur. `jury` adıyla ikinci uzak depo olarak eklenir; tüm commit geçmişi oraya push edilir. Sonraki her push iki uzak depoya da yapılır.
  - Depoya her şey girer: kod, `.md` belgeleri, `LSApp-main/` (ham veri dahil, yaklaşık 7 MB), öneri PDF ve DOCX dosyaları.
- **Veri:** `LSApp-main/lsapp.tsv.gz`. Salt okunur; gz içinde tar arşivi var.

## Kurallar

- **Oturum ve faz başlangıcı (kod yazmadan önce, her seferinde):**
  1. `MEMORY.md` → **Devamlılık** bölümünü oku: neredeyiz, sıradaki ne, bekleyen işler neler.
  2. `ROADMAP.md` → içinde bulunulan **fazın** görevlerini, doğrulamasını ve Git kontrol noktasını oku.
  3. Görevin ilgili olduğu `TRD.md` ve `DESIGN.md` bölümlerini oku. Kapsamda tereddüt varsa `INTENT.md` dosyasına bak.
  4. Kullanıcıya kısa bir `adım → doğrula` planı göster ve her adımın dayandığı belge bölümünü yaz. Plan onaylanmadan kod yazma.
- Her Python komutu `dijital` ortamında çalışır. `base` ortamına veya sisteme paket kurulmaz.
- Her görevin sonunda uygulama (`uvicorn`) hatasız ayağa kalkar ve testler geçer. Doğrulanmamış iş "bitti" sayılmaz.
- Görevler `ROADMAP.md` sırasıyla yapılır. Teknik ayrıntı (klasör yapısı, API sözleşmesi, özellik formülleri) `TRD.md` dosyasından alınır.
- Her yeni karar veya öğrenim aynı görev içinde `MEMORY.md` dosyasına tarihli tek satır olarak eklenir.
- **Çelişki sırası:**
  - Kapsam ve başarıda **INTENT.md** kazanır.
  - Arayüz ve deneyimde **DESIGN.md** kazanır.
  - Teknik ayrıntıda **TRD.md** kazanır.
  - CLAUDE.md bunların hiçbirini geçersiz kılamaz.
- **Sızıntı yok:**
  - Eğitim/test ayrımı **kullanıcı bazlı** yapılır ve her `fit` işleminden önce gelir.
  - Ölçekleyici, dönüştürücü ve GMM yalnızca eğitim kullanıcılarıyla eğitilir.
- Rastgelelik sabittir: `random_state=42`. Kararlılık testi 5 seed kullanır.
- Python çalıştırmadan önce `OMP_NUM_THREADS=2` ayarlanır. Bu, Windows'ta MKL ve KMeans kaynaklı bellek sızıntısını önler.
- **Dil:**
  - Arayüz metinleri %100 Türkçe olur ve `DESIGN.md` Voice bölümüne uyar.
  - Kod tanımlayıcıları (değişken, fonksiyon, dosya adları) **İngilizce** yazılır.
  - Yorumlar ve docstring'ler **Türkçe** yazılır.
- **Test zorunlu alanlar:** veri sızıntısı (kullanıcı ayrımı), özellik hesabı, What-If ve güvenli süre, API uç noktaları. Görev, `pytest` yeşil olmadan bitmez.
- **Commit ve push:**
  - Her kilometre taşında doğrudan `main` dalına, **Conventional Commits** formatında commit atılır (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).
  - **Her push'tan önce** kullanıcıya commit mesajı ve değişen dosyaların listesi gösterilir. Açık "evet" gelmeden push yapılmaz.
  - Jüri deposu boş değilse (README vb. varsa), geçmiş `--allow-unrelated-histories` ile birleştirilir. Asla `--force` kullanılmaz.

## Yapma

- `INTENT.md` kapsam dışı listesindeki hiçbir şeyi ekleme: derin öğrenme, hesap ve kimlik doğrulama, mobil uygulama, bildirim veya engelleme, LSApp dışı veri.
- `DESIGN.md` token'ları dışında renk, yazı tipi veya boşluk kullanma. Inline stil yazma.
- Test kullanıcılarının verisiyle hiçbir şeyi `fit` etme.
- `LSApp-main/` içindeki dosyaları değiştirme.
- Sunucuya ham veriyi gönderme. Yalnızca eğitilmiş modeli ve önceden hesaplanmış test pencerelerini gönder.
- Secret, `.env` veya kişisel bilgi commit etme.
- Onaysız push yapma, `--force` push yapma, `main` dışında dal açma.
- Onay almadan yeni bağımlılık ekleme.
- "Bağımlı", "hastalık", "teşhis" gibi yargılayıcı veya klinik dil kullanma.

## 1. Kodlamadan Önce Düşün

**Varsayma. Kafa karışıklığını saklama. Seçenekleri ortaya koy.**

Uygulamaya geçmeden önce:
- Varsayımlarını açıkça yaz. Emin değilsen sor.
- Birden fazla yorum varsa hepsini sun. Sessizce birini seçme.
- Daha basit bir yol varsa söyle. Gerekirse itiraz et.
- Bir şey belirsizse dur, neyin belirsiz olduğunu söyle ve sor.

## 2. Önce Sadelik

**Sorunu çözen en az kodu yaz. Spekülatif hiçbir şey ekleme.**

- İstenenin ötesinde özellik ekleme.
- Tek kullanımlık kod için soyutlama kurma.
- İstenmemiş "esneklik" veya "yapılandırılabilirlik" ekleme.
- İmkânsız senaryolar için hata yönetimi yazma.
- 200 satır 50 satır olabiliyorsa yeniden yaz.

Kendine sor: "Kıdemli bir mühendis buna aşırı karmaşık der mi?" Cevap evetse sadeleştir.

## 3. Cerrahi Değişiklikler

**Yalnızca gerekene dokun. Sadece kendi dağınıklığını temizle.**

Var olan kodu düzenlerken:
- Komşu kodu, yorumları veya biçimlendirmeyi "iyileştirme".
- Bozuk olmayanı yeniden düzenleme (refactor).
- Kendin farklı yazacak olsan bile mevcut stile uy.
- İlgisiz ölü kod görürsen söyle; silme.

Kendi değişikliğin bir şeyi sahipsiz bıraktıysa:
- Kendi değişikliğinin kullanılmaz hale getirdiği import, değişken ve fonksiyonları kaldır.
- Önceden var olan ölü kodu, istenmedikçe silme.

Test: Değişen her satır doğrudan kullanıcının isteğine bağlanabilmeli.

## 4. Hedef Odaklı Yürütme

**Başarı kriterini tanımla. Doğrulanana kadar döngüde kal.**

Görevi doğrulanabilir bir hedefe çevir:
- "Doğrulama ekle" → "Geçersiz girdiler için test yaz, sonra geçir."
- "Hatayı düzelt" → "Hatayı yeniden üreten bir test yaz, sonra geçir."
- "X'i yeniden düzenle" → "Testlerin öncesinde de sonrasında da geçtiğinden emin ol."

Çok adımlı görevlerde kısa bir plan yaz:
```
1. [Adım] → doğrula: [kontrol]
2. [Adım] → doğrula: [kontrol]
3. [Adım] → doğrula: [kontrol]
```

Güçlü başarı kriterleri bağımsız ilerlemeyi sağlar. "Çalışsın yeter" gibi zayıf kriterler sürekli soru sormayı gerektirir.

---

**Bu kurallar işe yarıyor demektir, eğer:**
- Değişikliklerde gereksiz satır azalıyorsa,
- Aşırı karmaşıklık yüzünden yeniden yazma azalıyorsa,
- Açıklayıcı sorular hatadan sonra değil, uygulamadan önce soruluyorsa.
