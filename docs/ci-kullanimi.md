# CI güvenlik kapısı

`.github/workflows/radde-kapisi.yml` (T38), her PR'da ve `main`'e her push'ta API'yi Radde ile tarar. Yetki ihlali bulunursa iş **kırmızı** olur ve PR'a özet yorum yazılır. Bu repoda hedef, `docker compose` ile ayağa kaldırılan **düzeltilmiş** demo API'dir: kodu değiştiren bir PR bir açık getirirse kapı onu yakalar.

## Ne yapar?

1. Demo API için parolaları ve imza anahtarını **rastgele** üretir (`.env`, günlükte maskeli).
2. Demo API'yi `docker compose` ile başlatır, sağlık denetimini bekler.
3. Motor imajını (`Dockerfile`, T36) derler ve tarar:
   `radde tara --hedef ornekler/hedef-demo.yaml --kurallar ornekler/kurallar/siparis.yaml --cikti raporlar --en-az-denenen 95`
4. `rapor.md`'yi iş özetine yazar; `raporlar/` klasörünü **radde-raporu** artefaktı olarak yükler (30 gün).
5. Ayrı bir iş, artefakttaki özeti PR'a yorum olarak yazar (önceki kapı yorumunu günceller).
6. Çıkış koduna göre karar verir:

| Kod | Kapı | Anlamı |
|---|---|---|
| `0` | ✅ yeşil | Kapatan bulgu yok |
| `1` | ❌ kırmızı | Yok sayılmamış yetki ihlali var |
| `2` | ⚠️ kırmızı | Yapılandırma ya da girdi hatası (kural, hedef, parola) |
| `3` | ⚠️ kırmızı | Hedefe ulaşılamadı, tarama kesildi ya da denenen hücre %95'in altında |

## Güvenlik

- **İki iş, iki yetki.** `tara` işi PR'ın kodunu (demo API, motor) çalıştırır; belirteci yalnızca **okuyabilir**. `yorum` işi PR'ın kodunu hiç çalıştırmaz (checkout yok), yalnızca artefakttaki özeti yazar ve yalnızca `pull-requests: write` yetkisi vardır. Böylece PR kodu yazma yetkili belirtece ulaşamaz.
- **Fork'tan gelen PR'lar** için GitHub belirteci yazamaz; `yorum` işi atlanır, özet iş sayfasında kalır.
- **Eylemler commit özetiyle (SHA) sabit**; etiket başka bir koda taşınsa da iş akışı etkilenmez. Güncellerken yeni sürümün SHA'sı yazılır.
- PR'dan gelen metinler (rapor, günlük) kabuk komutlarına `${{ }}` ile gömülmez; dosya ve ortam değişkeniyle taşınır.
- Artefakta yalnızca `raporlar/` girer; `.env` girmez. Raporda token yoktur (`$TOKEN_<KULLANICI>`), motor yazmadan önce denetler.
- Tarama yalnızca hedef yapılandırmasındaki **izin listesindeki** hostlara istek atar (`localhost`, `127.0.0.1`, `demo-api`).

## Başka bir projede kullanmak

1. Hedef API'yi iş akışında ayağa kaldırın (ya da yalnızca sizin olan bir test ortamını kullanın, bkz. `SECURITY.md`).
2. Hedef yapılandırması (`hedef.yaml`) ve kural dosyası yazın; parolaları GitHub **Secrets**'tan ortam değişkeni olarak verin (`${MUSTERI1_PAROLA}` gibi).
3. Tarama adımında kendi dosyalarınızı verin. Kullanışlı seçenekler:
   - `--esik yuksek|orta|dusuk`: yalnızca bu riskin üstündeki bulgular kapıyı kapatsın.
   - `--yalniz-yeni eski/rapor.json`: yalnızca ana daldaki son rapora göre **yeni** bulgular kapatsın (son raporu artefakttan indirin; dosya yoksa seçeneği vermeyin, yoksa `2`).
   - `--en-az-denenen YUZDE`: yarım kalan taramada sahte yeşili önler.
4. Kabul edilmiş yanlış alarmları `.radde-yoksay.yaml`'a gerekçesiyle yazın (`radde yoksay`); kapıyı etkilemezler.

## Süre

Ölçüm, bu iş akışının ilk çalıştırmalarından eklenecek (T38 kabulü): demo API başlatma, imaj derleme, tarama ve toplam.
