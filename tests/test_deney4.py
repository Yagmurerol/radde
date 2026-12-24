"""Deney 4 ölçüm fonksiyonu (deneyler/deney4.py)."""

import importlib.util
from pathlib import Path

YOL = Path(__file__).resolve().parents[1] / "deneyler" / "deney4.py"
_spec = importlib.util.spec_from_file_location("deney4", YOL)
deney4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(deney4)

ACIKLAR = [
    {"kod": "A-1", "ad": "a", "sinif": "BOLA", "kural": "k.oku", "duzeltilmis": False},
    {"kod": "A-2", "ad": "b", "sinif": "BFLA", "kural": "k.liste", "duzeltilmis": True},
    {"kod": "A-3", "ad": "c", "sinif": "BOLA", "kural": "k.yaz", "duzeltilmis": False},
    {"kod": "A-4", "ad": "d", "sinif": "BFLA", "kural": None, "duzeltilmis": False, "neden": "biçim"},
]


def hucre(kural, beklenen, sonuc):
    return {"kural": kural, "beklenen": beklenen, "sonuc": sonuc}


def rapor(*hucreler):
    return {"harita": list(hucreler), "bulgular": []}


def test_recall_ve_yanlis_alarm():
    acikli = rapor(
        hucre("k.oku", "yasak", "ihlal"),
        hucre("k.oku", "izinli", "uyumlu"),
        hucre("k.liste", "yasak", "ihlal"),
        hucre("k.yaz", "yasak", "uyumlu"),  # A-3 kaçırıldı
    )
    duzeltilmis = rapor(
        hucre("k.oku", "yasak", "uyumlu"),
        hucre("k.liste", "yasak", "ihlal"),  # açık bu modda da var: yanlış alarm değil
        hucre("k.yaz", "yasak", "ihlal"),  # yanlış alarm
        hucre("k.yaz", "yasak", "denenemedi"),  # paydaya girmez
        hucre("k.sil", "yasak", "ihlal"),  # kontrol kuralı: yanlış alarm
        hucre("k.sil", "izinli", "uyumlu"),  # izinli hücre paydaya girmez
    )
    s = deney4.olc(acikli, duzeltilmis, ACIKLAR, ["k.sil"])
    assert (s["belgelenen"], s["kural_yazilabilen"], s["bulunan"]) == (4, 3, ["A-1", "A-2"])
    assert (s["recall_kapsanan"], s["recall_hepsi"]) == (0.667, 0.5)
    ya = s["yanlis_alarm"]
    assert (ya["hucre"], ya["denenen_yasak_hucre"], ya["oran"]) == (2, 3, 0.667)
    assert ya["kurallar"] == ["k.sil", "k.yaz"]
    assert s["denenemedi"] == {"acikli": 0, "duzeltilmis": 1}
    satir = {a["kod"]: a for a in s["aciklar"]}
    assert satir["A-2"]["duzeltilmis_ihlal"] == 1 and satir["A-4"]["kapsam"] == "kural yazılamadı"
    assert satir["A-4"]["neden"] == "biçim" and "acikli_ihlal" not in satir["A-4"]


def test_duzeltilmis_mod_yoksa_yanlis_alarm_olculmez():
    s = deney4.olc(rapor(hucre("k.oku", "yasak", "ihlal")), None, ACIKLAR[:1], [])
    assert s["bulunan"] == ["A-1"] and "yanlis_alarm" not in s
    assert s["denenemedi"] == {"acikli": 0} and "duzeltilmis_ihlal" not in s["aciklar"][0]


def test_markdown_kural_yazilamayani_ve_bulgulari_gosterir():
    acikli = rapor(hucre("k.oku", "yasak", "ihlal"))
    s = deney4.olc(acikli, rapor(hucre("k.oku", "yasak", "uyumlu")), [ACIKLAR[0], ACIKLAR[3]], [])
    s.update(
        radde="0.1.0", imaj="x@sha256:0", kurallar="k.yaml", kural_sayisi=1, kombinasyon=1, yontem="kod",
        calisma={m: {"istek": 1, "sure_sn": 5, "tarama_denemesi": 1} for m in ("acikli", "duzeltilmis")},
        yetki_disi=["SQLi"], kontrol_kurallari=[],
        bulgular={"acikli": ["k.oku/diger/kendisi/success"], "duzeltilmis": []},
        siniflar={"acikli": {"BFLA": 1}, "duzeltilmis": {}},
    )  # fmt: skip
    md = deney4.markdown(s)
    assert "| A-4 | d | BFLA | yazılamadı |" in md and "- **A-4:** biçim" in md
    assert "- `k.oku/diger/kendisi/success`" in md and "Düzeltilmiş (vulnerable=0): yok" in md
    assert md.endswith("\n") and "\r" not in md


def test_vampi_dosyalari_motorla_yuklenir():
    """Kural ve hedef dosyası motoru değiştirmeden geçerli kalmalı (T42: yalnızca dosya yazılır)."""
    from radde.harita import kombinasyonlar
    from radde.kural import yukle
    from radde.yapilandirma import yukle as hedef_yukle

    klasor = YOL.parents[1] / "ornekler" / "deney4"
    kurallar = yukle(klasor / "vampi.yaml")
    ortam = {d: "deneme" for d in deney4.VAMPI_PAROLALARI}
    yap = hedef_yukle(klasor / "hedef-vampi.yaml", ortam=ortam, roller=kurallar.roller)
    assert yap.hedef.adres == deney4.VAMPI_ADRES and yap.hedef.sifirla == "GET /createdb"
    assert {k.ad for k in kurallar.kurallar} == {
        a["kural"] for a in deney4.VAMPI_ACIKLARI if a["kural"]
    } | set(deney4.VAMPI_KONTROL_KURALLARI)
    assert sum(len(kombinasyonlar(kurallar, k)) for k in kurallar.kurallar) == 24
