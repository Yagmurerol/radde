# panel

Radde Haritası web paneli (React). Motorun ürettiği JSON raporu okur ve gösterir:

- İşlem × rol × aşama haritası (kural / gerçek / sonuç)
- Bulgu ayrıntısı: ihlal sınıfı (BOLA, BFLA, DURUM), kanıt istek/yanıtı (token maskeli), en kısa ihlal yolu
- Yanlış alarm olarak işaretleme
- İki taramanın sürüm farkı

Plan: M5. CI, bu klasörde `package.json` oluştuğunda build'i kendiliğinden çalıştırmaya başlar.
