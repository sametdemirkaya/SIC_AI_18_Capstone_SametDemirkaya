# INTENT — Dijital Bağımlılık Risk Tahmini ve Güvenli Ekran Süresi Bütçesi

> Niyet sözleşmesi. Plan ve koddan önce yazılır; tüm tasarım ve görev kararları buna referans verir.
> Durum: **ONAYLANDI v1.2** (v1.1: model seçimi Sandbox davranış testleriyle sınırlandı, Faz 7B, K-78–K-81; v1.2: gece kullanımı özelliği çıktı, K-84)

## Bağlam

- Mevcut dijital refah araçları **reaktif**: ekran süresini sonradan raporluyor ya da problemli kullanım oluştuktan sonra sabit limit koyuyor. Bağımlı kullanıma *girmeden önce* uyaran bir sinyal yok.
- Elimizde LSApp veri seti var: 292 gerçek Android kullanıcısı, yaklaşık 3,66 milyon zaman damgalı uygulama olayı (Opened, Closed, User Interaction, Broken). Veride **bağımlılık etiketi yok**, yani problem denetimsiz.
- Dayanak: Shin ve Dey (2013) problemli kullanımı loglardan çevrimdışı tespit ediyor. Biz bunu **sürekli ve olasılıksal** tahmine taşıyoruz.
- **Kısıt:** Teslim süresi yaklaşık **2 gün** ve yoğun çalışma. Her karar "demoda çalışan uçtan uca akış" önceliğiyle verilir; cila ikinci plandadır.

## Hedef

Kullanıcının uygulama kullanım akışından **her an**, yüksek riskli kullanım durumuna ait olma olasılığını (%) ve risk eşiğine kadar kalan **güvenli ekran süresini** (dakika) hesaplayan, iki modlu bir web arayüzüyle sunulan uçtan uca bir MVP.

## Kullanıcı

- **Birincil:** Projeyi değerlendiren **jüri ve eğitmenler**. Amaç, fikri ve tekniği canlı demoyla ikna edici şekilde göstermek.
- **Persona (simülasyon içindeki kişi):** Telefonunu yoğun kullanan ve kullanım riskini önceden görmek isteyen birey.
- **Geliştirici ekip:** Modeli ve arayüzü kuran, sonuçları yorumlayan proje ekibi.

## Başarı kriteri

1. Risk skoru 0–100 arasında **sürekli** bir değer olmalı ve her yeni kullanım olayından sonra güncellenmeli.
2. Güvenli süre, risk eşiğine kadar kalan **dakika** olarak raporlanmalı. Eşik arayüzden **ayarlanabilmeli** (varsayılan **%70**); zaten aşılmışsa 0 gösterilmeli.
3. Eğitim/test ayrımı **kullanıcı bazlı %80/%20** olmalı; test kullanıcılarından hiçbir veri eğitime ve ölçekleyiciye (scaler) karışmamalı (**0 sızıntı**).
4. Canlı Akış Simülatörü, eğitimde görülmemiş bir test kullanıcısının **24 saatlik** gerçek logunu oynatıp skoru ve güvenli süreyi anlık göstermeli.
5. Etkileşimli Sandbox'ta kullanıcı önce bir **başlangıç profili** seçmeli (hazır düşük/orta/yüksek kullanım profili ya da bir test kullanıcısı). Ardından **6 uygulamaya** (YouTube, Instagram, Facebook, Twitter, WhatsApp, Chrome; hepsi LSApp'te var) tıklamalar ve zaman hızlandırma bu profilin 24 saatlik penceresine eklenmeli; her tıklamada skor güncellenmeli.
6. Model doğrulaması üç parçalı olmalı:
   - **BIC:** Bileşen sayısı BIC ile seçilmeli. BIC, Sandbox davranış testlerini (TRD §3) eğitim kullanıcılarında geçen adaylar arasında uygulanır.
   - **Yorumlanabilirlik:** "Yüksek riskli" bileşen, özellik ortalamalarıyla gerekçelendirilerek raporlanmalı.
   - **Kararlılık:** 5 farklı başlangıç tohumunda (seed) yüksek riskli bileşen aynı kullanıcı-pencere örneklerinin en az %80'ini yakalamalı.
7. API'de tek bir tahmin ve What-If hesabı bulut sunucusunda **< 500 ms** içinde dönmeli.
8. **İki mod da** (Canlı Akış ve Sandbox) teslimde çalışır durumda olmalı ve jüri, **bulutta herkese açık bir link** üzerinden kurulum yapmadan erişebilmeli. Arayüz dili **Türkçe** olmalı.

## Kapsam dışı

- Derin öğrenme modelleri ve denetimli (etiketli) sınıflandırma; vekil etiketle (AUC vb.) ölçülen doğruluk iddiası.
- Klinik **teşhis** veya tıbbi iddia: skor yalnızca davranışsal bir risk göstergesidir.
- Gerçek telefondan canlı veri toplama ve mobil uygulama geliştirme.
- Uygulama engelleme, bildirim gönderme gibi müdahale mekanizmaları.
- Kullanıcı hesabı, kimlik doğrulama ve kişisel verinin kalıcı olarak saklanması.
- LSApp dışında veri seti kullanmak.
- Ölçeklenebilir veya üretim seviyesinde altyapı: tek demo sunucusu yeterli; otomatik ölçekleme, izleme ve CI/CD yok.

## Riskler

| Risk | Azaltma planı |
|---|---|
| Etiket yok, bu yüzden "yüksek risk" bileşeni öznel yorumlanabilir | Bileşen profillerini (toplam kullanım, sosyal medya + video süresi, oturum süresi) raporlamak; literatürle eşleştirmek; farklı başlangıç tohumlarında (seed) kararlılığı kontrol etmek |
| Kayıt süreleri çok farklı (medyan 4,8 gün; 32 kullanıcıda < 1 gün) | Test kullanıcısı için en az 24 saatlik veri şartı koymak; pencere dolmadan üretilen skoru "ısınma" olarak işaretlemek |
| Saat dilimi belirsiz (gece 00–03 yoğun, sabah 09 en düşük) | Veri keşfinde (EDA) zaman damgalarının UTC olup olmadığını doğrulamak; gece kullanım özelliğini buna göre tanımlamak |
| Skor birkaç dakikalık kullanımla keskin sıçrayabilir (Faz 7B'de görüldü) | Dakika tabanlı özellikler, olasılık yumuşatma ve otomatik Sandbox davranış testleri (TRD §3, §6) |
| What-If eğrisi monoton olmayabilir | Eşiğin **ilk** aşıldığı dakikayı raporlamak; monotonluğu test etmek |
| Sandbox senaryoları veri dağılımının dışına çıkabilir | Özellikleri eğitim aralığına kırpmak; dağılım dışı durumda arayüzde uyarı göstermek |
| Gürültülü ham veri (aynı saniyede açılıp kapanma, Broken olayları, gz içinde tar) | Notebook'taki etkileşim birleştirme mantığını kullanmak; ayrıştırmayı test etmek |
| 2 günlük süre ve bulut dağıtımı son anda patlayabilir | Dağıtımı 1. günün sonunda iskelet uygulamayla yapmak; ham veri yerine yalnızca eğitilmiş modeli ve önceden hesaplanmış test loglarını sunucuya göndermek; ücretsiz planda soğuk başlangıca karşı demodan önce siteyi açık tutmak |
