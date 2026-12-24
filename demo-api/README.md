# demo-api

Radde'nin ölçüm hedefi: bilerek açık bırakılmış küçük bir e-ticaret API'si (FastAPI). **Yalnızca yerelde / Docker'da çalıştırılır, internete açılmaz.**

## Plan (M2)

- **Roller:** `musteri`, `satici`, `admin`
- **Sipariş akışı:** `olusturuldu` → `odendi` → `kargolandi` → `teslim_edildi` (ayrıca `iptal_edildi`)
- **İki sürüm**, aynı kod tabanında bir ayarla seçilir:
  - `RADDE_DEMO_MOD=acikli`: 20 bilinen açık (8 BOLA, 6 BFLA, 6 durum ihlali)
  - `RADDE_DEMO_MOD=duzeltilmis`: açıkların hepsi kapalı; yanlış alarm burada ölçülür
- Her açık, gereksinim analizindeki **Ek A** kodu ile kodda işaretlenir (örn. `# ACIK: D-03`); böylece hangi açığın bulunduğu otomatik sayılabilir.
- OpenAPI şeması `/openapi.json` adresinden sunulur; Radde bunu okur.

CI, bu klasörde `requirements.txt` oluştuğunda testleri kendiliğinden çalıştırmaya başlar.
