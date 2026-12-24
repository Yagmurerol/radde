# Güvenlik ve kapsam

## Radde nerede çalıştırılabilir?

Radde bir saldırı aracı değil, **izinli test** aracıdır. Yalnızca şu hedeflerde çalıştırılır:

- Bu repodaki `demo-api` (açıklı ve düzeltilmiş sürüm)
- Ekibin kendi bilgisayarında veya kendi test sunucusunda çalıştırdığı bilerek zafiyetli uygulamalar: OWASP crAPI, VAmPI, OWASP Juice Shop
- Sahibinden **yazılı izin** alınmış test ortamları

Gerçek kullanıcı verisi içeren canlı sistemlerde ve izin alınmamış üçüncü taraf API'lerde çalıştırmak proje kapsamı dışındadır.

## Araçtaki güvenlik sınırları (gereksinim)

Motor geliştirilirken şu sınırlar korunur; bunları zayıflatan bir PR birleştirilmez:

- **Hedef izin listesi:** İstek yalnızca yapılandırmada açıkça izin verilen ana makinelere (varsayılan: `localhost`, `127.0.0.1`, Docker ağı) gider.
- **Hız sınırı:** Saniyedeki istek sayısı sınırlıdır ve yapılandırılabilir.
- **Yıkıcı işlemler:** `DELETE` ve geri alınamaz işlemler ayrıca onay ister.
- **Maskeleme:** Rapor ve log'larda token, parola ve çerezler maskelenir.

## Bu repoda bir güvenlik sorunu bulursan

Demo API'deki açıklar bilerek konmuştur, onları bildirmene gerek yok. Motorda, CI'da veya repoda gerçek bir güvenlik sorunu (ör. sızmış bir anahtar) görürsen herkese açık issue açmak yerine ekip arkadaşına doğrudan haber ver.
