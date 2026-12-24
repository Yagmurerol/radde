# Mimari kararlar

Önemli teknik kararlar burada kısa kayıtlar halinde tutulur. Yeni karar en alta, sıradaki numarayla eklenir. Bir karar değişirse eskisi silinmez; "Yerini K-NN aldı" diye işaretlenir.

Biçim:

```
## K-NN: Başlık
Tarih: YYYY-AA-GG · Durum: Kabul / Önerildi / Yerini K-NN aldı
Bağlam: Neden karar vermek gerekti?
Karar: Ne seçildi?
Sonuç: Neyi kolaylaştırıyor, neyi zorlaştırıyor?
```

---

## K-01: Tek ana dal ve onaylı PR

Tarih: 2026-12-24 · Durum: Kabul
Bağlam: Ekip iki kişi; `dev` dalı ek yük getirir.
Karar: Yalnızca `main` var. Her değişiklik dalda yapılır, ekip arkadaşının onayı ve yeşil CI ile squash edilerek `main`'e girer.
Sonuç: Basit akış; `main` her zaman çalışır durumda olmalı, bu yüzden CI zorunlu.

## K-02: Motor dili Python, kurallar YAML

Tarih: 2026-12-24 · Durum: Kabul
Bağlam: OpenAPI ayrıştırma, HTTP istemcisi ve test için olgun kütüphaneler gerekiyor; kuralları güvenlik uzmanı olmayan biri de okuyabilmeli.
Karar: Motor Python 3.11 paketi (`radde`), CLI komutu `radde`. İş kuralları YAML dosyaları.
Sonuç: Demo API (FastAPI) ile aynı dil; Türkçe doğal dilden kural üretimi ileride YAML'a çeviri olarak eklenebilir.

## K-03: Karar kural tabanlı motordan çıkar

Tarih: 2026-12-24 · Durum: Kabul
Bağlam: Senaryo önermek için LLM kullanılabilir; ancak bulguların tekrarlanabilir olması gerekiyor.
Karar: Bir isteğin ihlal olup olmadığına yalnızca kural tabanlı motor karar verir. LLM kullanılırsa yalnızca öneri üretir ve kullanıcı onaylar.
Sonuç: Aynı girdiyle aynı sonuç; precision/recall ölçümü anlamlı olur.
