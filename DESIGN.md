---
version: alpha
name: Dijital Risk Paneli
description: Dijital bağımlılık risk tahmini MVP'si için ürün ve görsel tasarım sözleşmesi (INTENT.md v1.0 ile uyumlu).
omitted:
  - section: Elevation & Depth
    reason: Düz tasarım; derinlik gölgeyle değil yüzey rengi farkıyla verilir.
colors:
  primary: "#2EC27E"
  on-primary: "#07140D"
  neutral: "#0B0D0F"
  surface: "#14181C"
  surface-raised: "#1C2228"
  on-surface: "#E6EDF3"
  muted: "#8B949E"
  risk-low: "#2EC27E"
  risk-mid: "#F5A524"
  risk-high: "#F04438"
  on-risk: "#0B0D0F"
typography:
  display:
    fontFamily: Inter
    fontSize: 56px
    fontWeight: 700
    lineHeight: 1.0
    fontFeature: '"tnum"'
  headline:
    fontFamily: Inter
    fontSize: 20px
    fontWeight: 600
    lineHeight: 1.3
  body:
    fontFamily: Inter
    fontSize: 15px
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: 500
    lineHeight: 1.4
    letterSpacing: 0.02em
  mono:
    fontFamily: JetBrains Mono
    fontSize: 13px
    fontWeight: 400
    lineHeight: 1.4
rounded:
  sm: 6px
  md: 12px
  lg: 20px
  full: 999px
spacing:
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 40px
motion:
  state-change:
    duration: 150ms
    timingFunction: ease-out
  score-update:
    duration: 400ms
    timingFunction: ease-out
components:
  app-background:
    backgroundColor: "{colors.neutral}"
    textColor: "{colors.on-surface}"
  card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    rounded: "{rounded.md}"
    padding: 16px
  card-caption:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.muted}"
    typography: "{typography.label}"
  tab-active:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    typography: "{typography.label}"
    rounded: "{rounded.full}"
  tab-inactive:
    backgroundColor: "{colors.surface-raised}"
    textColor: "{colors.on-surface}"
    typography: "{typography.label}"
    rounded: "{rounded.full}"
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    rounded: "{rounded.sm}"
    padding: 10px
  button-secondary:
    backgroundColor: "{colors.surface-raised}"
    textColor: "{colors.on-surface}"
    rounded: "{rounded.sm}"
    padding: 10px
  risk-badge-low:
    backgroundColor: "{colors.risk-low}"
    textColor: "{colors.on-risk}"
    rounded: "{rounded.full}"
  risk-badge-mid:
    backgroundColor: "{colors.risk-mid}"
    textColor: "{colors.on-risk}"
    rounded: "{rounded.full}"
  risk-badge-high:
    backgroundColor: "{colors.risk-high}"
    textColor: "{colors.on-risk}"
    rounded: "{rounded.full}"
  risk-number:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.display}"
  banner-warning:
    backgroundColor: "{colors.risk-mid}"
    textColor: "{colors.on-risk}"
    rounded: "{rounded.sm}"
    padding: 12px
  phone-frame:
    backgroundColor: "{colors.neutral}"
    textColor: "{colors.on-surface}"
    rounded: "{rounded.lg}"
    padding: 16px
  app-icon:
    backgroundColor: "{colors.surface-raised}"
    textColor: "{colors.on-surface}"
    rounded: "{rounded.md}"
    size: 64px
  event-row:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.mono}"
---

# DESIGN — Dijital Risk Paneli

> Ürünün tasarım sözleşmesi. Önce neden, sonra ne. Her karar gerekçesiyle buraya işlenir. CLAUDE.md ile çelişirse **DESIGN.md kazanır**.
> Kaynak: INTENT.md v1.0 · Format: Google Labs `design.md` (alpha) · Durum: **ONAYLANDI v1.5** (v1.1: özellik kartları 5 → 6, bkz. MEMORY K-34; v1.2: linter yerine elle kontrast kontrolü, K-47; v1.3: alt bilgi metni ve sıçrama açıklaması, K-71, K-72; v1.4: 4 özellik kartı ve kullanım miktarına göre profiller, K-78, K-81; v1.5: 3 özellik kartı, K-84)

## Problem

Mevcut ekran süresi araçları sonucu **sonradan** gösteriyor: "Bugün 5 saat kullandın." Kullanıcı riskli kullanıma **girmeden önce** "ne kadar payım kaldı?" sorusunun cevabını göremiyor. Jüri açısından ek bir problem var: denetimsiz bir olasılık modelinin (GMM) ne yaptığı, görselleştirilmeden anlaşılmıyor.

## Hedef kullanıcı

- **Birincil:** Projeyi değerlendiren jüri ve eğitmenler. Demoyu projeksiyonda veya kendi dizüstü bilgisayarlarında, bulut linkinden açarlar. Teknik bilgileri var ama veri setini tanımıyorlar ve 5–10 dakikada ikna olmaları gerekiyor.
- **Persona (ekrandaki kişi):** Telefonunu yoğun kullanan ve riskini önceden görmek isteyen birey. Sandbox'ta bu kişinin yerine jüri tıklar.

## Çözüm yaklaşımı

Tek sayfalık, **Türkçe** web arayüzü. Üst çubukta sekmeler ve **risk eşiği kaydırıcısı** bulunur (%50–%95, varsayılan **%70**).
- **İki demo modu:** **Canlı Akış** ve **Sandbox**. Kaydırıcı ikisinde de ortaktır.
- **Üçüncü sekme:** **Model**. Statik, açıklayıcı bir sayfadır; bir demo modu değildir.

**Akış A — Canlı Akış Simülatörü**
1. Kullanıcı bir test kullanıcısı seçer. Listede yalnızca en az 24 saatlik verisi olan, eğitimde görülmemiş kullanıcılar bulunur.
2. **Oynat** düğmesine basar. Hız seçenekleri: **60× / 360× / 720×** (varsayılan 720×, yani 24 saat ≈ 2 dk). İlginç anlarda hız düşürülebilir.
3. Ekranda canlı güncellenen öğeler:
   - Büyük **risk yüzdesi** ve renk bandı rozeti
   - Büyük **güvenli süre** ("Eşiğe 42 dk")
   - 24 saatlik **risk zaman çizelgesi** (eşik yatay çizgi olarak gösterilir)
   - Son 10 olaylık **olay akışı** (saat · uygulama · süre)
   - 3 **özellik kartı** (2 sütun, üçüncü kart tam genişlik): **son 24 saatte toplam kullanım**, **sosyal medya + video süresi**, ortalama oturum süresi. Kartlar yalnızca skoru belirleyen özellikleri gösterir (K-78, K-84)
4. **Durdur** ve **Sıfırla** düğmeleri bulunur.

**Akış B — Etkileşimli Sandbox**
1. Kullanıcı bir **başlangıç profili** seçer: Düşük, Orta, Yoğun · az sosyal, Yoğun · sosyal (2×2 düğme) ya da bir test kullanıcısı.
   - Hazır profiller **sentetik değil**: test setinden, ilgili **kullanım miktarına** düşen **gerçek 24 saatlik pencerelerdir** (Düşük < 60 dk, Orta 120–240 dk, iki yoğun profil > 360 dk: sosyal medya < 30 dk ve > 200 dk; K-81). Aynı yoğunlukta iki gün, uygulama türünün etkisini gösterir.
   - Profilin penceresi yüklenir ve skor anında görünür.
2. Ekranın ortasında bir **telefon çerçevesi** vardır. İçinde 6 uygulama ikonu bulunur: YouTube, Instagram, Facebook, Twitter, WhatsApp, Chrome. Çerçevenin durum çubuğunda simüle edilen saat görünür.
3. İkona dokununca uygulama "açık" duruma geçer.
   - Zaman **+5 dk / +15 dk / +1 sa** düğmeleriyle ilerletilir. Her basış tek bir API çağrısıdır.
   - Her adım, açık uygulamanın kullanımı olarak pencereye eklenir ve skor güncellenir.
4. **Uygulamalar riski farklı etkiler.** Model, "sosyal medya + video süresi" özelliğini içerir. Fark uzun kullanımda (≥ 1 sa) belirginleşir; birkaç dakika skoru az değiştirir.
   - **Sosyal medya / video:** YouTube, Instagram, Facebook, Twitter. Risk daha hızlı artar.
   - **Diğer:** WhatsApp (mesajlaşma) ve Chrome (tarayıcı). Risk daha yavaş artar; yoğun mesajlaşma pencereyi sosyal medya örüntüsünden uzaklaştırdığı için bazen düşebilir (K-80).
   - Her ikonun altında küçük bir kategori etiketi bulunur.
5. Yan panelde öğeler: risk yüzdesi, güvenli süre ve "şu uygulamayı kullanmaya devam edersen" **What-If eğrisi** (dakika → risk).
6. **Uygulamayı kapat** ve **Profili sıfırla** düğmeleri bulunur.

**Akış C — Model (statik açıklama sekmesi)**
1. **BIC grafiği:** Bileşen sayısına göre BIC değeri; seçilen K vurgulanır.
2. **Küme profilleri tablosu:** Her bileşen için 3 özelliğin ortalaması ve kullanıcı-pencere oranı. Altında seçim kuralı tek satırla yazar: davranış testlerini geçen adaylar arasında BIC. "Yüksek risk" bileşeni kırmızı rozetle işaretlenir.
3. **Gerekçe metni:** Bu bileşenin neden "yüksek risk" sayıldığı, 2–3 cümle.
4. **Kararlılık sonucu:** 5 seed'de yüksek risk bileşeninin örtüşme oranı (hedef ≥ %80).
5. **Veri özeti:** Toplam kullanıcı, eğitim/test kullanıcı sayıları, kullanılan pencere sayısı.

**Ortak durumlar**
- **Isınma:** Pencere 24 saati doldurmadıysa rozet gösterilir: "Isınma: veri henüz 24 saat değil".
- **Dağılım dışı:** Sarı uyarı şeridi gösterilir: "Bu senaryo eğitim verisinin dışında; skor yaklaşık."
- **Yükleniyor / hata:** İskelet kartlar gösterilir. Hata mesajı kibar ve eyleme yönelik olur: "Sunucuya ulaşılamadı. Tekrar dene."
- **Sabit alt bilgi:** "Bu skor, kullanım davranışından üretilen bir tahmindir; kesin bir yargı değildir."

## Tasarım prensipleri

1. **İki sayı her zaman görünür.** Risk % ve güvenli süre (dk), 1366×768 ekranda kaydırmadan görünmeli.
2. **Demo 2 tıklamada başlar.** Sekme → seç → oynat; jüri ek açıklama olmadan başlatabilmeli.
3. **Anlık geri bildirim.** Tıklamadan sonra skorun ekranda değişmesi ≤ 1 sn sürmeli (API < 500 ms + 400 ms animasyon).
4. **Renk tek başına anlam taşımaz.** Her risk rengi bir metin etiketiyle (Düşük / Orta / Yüksek) birlikte gösterilir. Tüm metin/arka plan çiftleri **WCAG AA ≥ 4.5:1** kontrastı sağlar.
5. **Etken, yargılamayan dil.** "Bağımlısın" denmez; "Eşiğe 15 dakikan kaldı" denir. Hata mesajları kibar olur ve bir sonraki adımı söyler.
6. **Tek tasarım sistemi.** Bu dosyadaki token'lar dışında renk, yazı tipi veya boşluk kullanılmaz.

## Başarı ölçütleri

1. Hiç görmemiş biri, Canlı Akış'ı **≤ 2 tıklamada** oynatabilmeli.
2. Sandbox'ta profil seçiminden ilk skor değişimine kadar **≤ 3 tıklama** olmalı.
3. Risk eşiği kaydırıcısı değiştiğinde güvenli süre ve eşik çizgisi **≤ 1 sn** içinde güncellenmeli.
4. Kullanılan her metin/arka plan çifti **elle** kontrol edilmeli ve **≥ 4.5:1** kontrast sağlamalı. Google Labs linter'ı çalıştırılmaz: Node kurulu değil ve süre kısıtı var (MEMORY K-47).
5. Arayüzdeki tüm metinler **%100 Türkçe** olmalı.
6. Isınma, dağılım dışı, yükleniyor ve hata durumlarının **dördü de** tasarlanmış ve görünür olmalı.

## Overview

**Koyu tema**, sakin ve klinik olmayan bir görünüm. Arka plan neredeyse siyah; tek vurgu rengi yeşil (güvenli). Risk renkleri yalnızca riskle ilgili öğelerde kullanılır. Böylece göz doğrudan iki büyük sayıya gider. Gerekçe: projeksiyonda yüksek kontrast sağlar, risk rengi dikkat dağıtmadan öne çıkar.

## Colors

- **Primary / risk-low (#2EC27E):** Vurgu, aktif sekme, birincil düğme ve "düşük risk". Yeşil, "güvendesin" mesajıyla örtüşür.
- **Risk-mid (#F5A524) ve risk-high (#F04438):** Yalnızca risk rozeti, zaman çizelgesi bölgeleri ve uyarı şeridinde kullanılır.
- **Renk bantları** ayarlanan eşiğe göre belirlenir: Düşük < (eşik − 20), Orta (eşik − 20 ile eşik arası), Yüksek ≥ eşik. Eşik değişince renkler de kayar.
- **Neutral / surface / surface-raised:** Üç katmanlı yüzey sistemi. Gölge kullanılmaz.
- **On-surface / muted:** Ana metin ve ikincil metin. İkisi de yüzeyler üzerinde ≥ 4.5:1 kontrast sağlar.

## Typography

- **Inter** tüm arayüzde kullanılır. Türkçe karakterleri tam destekler ve ekranda iyi okunur.
- **display (56px, tabular rakam):** Yalnızca iki büyük sayı için (risk %, güvenli dk). Rakamlar değişirken genişlik sabit kalır, titreme olmaz.
- **mono (JetBrains Mono):** Yalnızca olay akışı satırları için. Saat ve süre sütunları hizalı durur.

## Layout

- **Yalnızca masaüstü**, en küçük hedef 1366×768. Mobil uyum kapsam dışı.
- **Canlı Akış:** 12 sütunlu ızgara.
  - Sol 4 sütun: risk %, güvenli dk, özellik kartları
  - Sağ 8 sütun: zaman çizelgesi (üstte) ve olay akışı (altta)
- **Sandbox:** 3 sütun.
  - Sol: profil seçici ve kontroller
  - Orta: telefon çerçevesi
  - Sağ: skor ve What-If eğrisi
- **Model:** 2 sütun.
  - Sol: BIC grafiği ve kararlılık sonucu
  - Sağ: küme profilleri tablosu ve gerekçe metni
- **Boşluklar:** Kartlar arası `lg` (24px), kart içi `md` (16px).

## Shapes

Kartlar `md` (12px), telefon çerçevesi `lg` (20px), sekmeler ve rozetler `full` köşe yarıçapı kullanır. Gerekçe: telefon çerçevesi gerçek bir cihazı andırmalı; paneller ise sade kalmalı.

## Motion & Micro-interaction

- **score-update (400ms, ease-out):** Risk sayısı ve gösterge yeni değere akarak geçer. Ani sıçrama olmaz; değişim gözle takip edilebilir.
- **state-change (150ms):** Sekme, düğme ve uygulama ikonunun "açık" durumu için.
- Eşik ilk aşıldığında rozet bir kez nabız gibi atar. Tekrar etmez; dikkat dağıtmaz.

## Voice & Content Strategy

- **Dil ve hitap:** Türkçe, kısa, "sen" hitabıyla. Etken çatı kullanılır: "Eşiğe 15 dk kaldı", "Uygulamayı kapat".
- **Birimler:** "dk", "sa"; yüzde işareti önde: "%68".
- **Yargılayıcı olmama:** "Bağımlı", "hastalık" gibi klinik veya yargılayıcı kelimeler yasaktır. Kullanılacak terimler: "risk", "eşik", "güvenli süre".
- **Hata mesajı kalıbı:** "Ne oldu + ne yapabilirsin."

## Components

- **Risk göstergesi** (`risk-number` ve `risk-badge-*`): Büyük % değeri, yanında metinli renk rozeti.
- **Güvenli süre kartı** (`card` ve `risk-number`): "Eşiğe X dk". Eşik aşıldıysa "Eşik aşıldı" yazar ve değer 0 olur.
- **Risk zaman çizelgesi** (`card`): 24 saatlik çizgi grafik, kesikli eşik çizgisi, renk bantlı arka plan.
- **Olay akışı** (`event-row`): Son 10 olay, en yenisi üstte.
- **Telefon çerçevesi** (`phone-frame` ve `app-icon`): 2×3 ikon ızgarası, durum çubuğunda simüle saat. Her ikonun altında kategori etiketi bulunur. Açık uygulama yeşil çerçeveyle işaretlenir.
- **Kontroller:** `button-primary` (Oynat, uygulama aç), `button-secondary` (Durdur, Sıfırla, +dk), `tab-active` / `tab-inactive`.
- **Uyarı şeridi** (`banner-warning`): Isınma ve dağılım dışı durumları için.
- **Sıçrama açıklaması** (`card-caption`): Risk iki skor arasında 20 puan veya daha fazla değişirse risk kartının altında gri bir satır yazar: "22:15: risk %41 → %63. Sosyal medya + video: 152 → 212 dk." Değişen özellik kartlarında ▲/▼ görünür. Satır bir sonraki sıçramaya veya sıfırlamaya kadar kalır.

## Do's and Don'ts

- **Yap:** Her sayının yanında birimini yaz. Eşiği grafikte ve kaydırıcıda aynı değerle göster. Her uyarıya bir eylem ekle.
- **Yapma:** Risk rengini dekorasyon için kullanma. Token dışı renk ekleme. Skoru "kesin teşhis" gibi sunma. İngilizce etiket bırakma.
