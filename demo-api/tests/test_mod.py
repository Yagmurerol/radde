"""T08: açıklı / düzeltilmiş mod ve demo uçları."""

import json

import pytest

from app import aciklar
from app.main import app


def _kargolanmis_siparisi_iptal(api):
    return api.istek("musteri1", "POST", f"/siparisler/{api.siparis('kargolandi')}/iptal").status_code


def test_mod_degisince_davranis_degisir(api, monkeypatch):
    assert _kargolanmis_siparisi_iptal(api) == 409
    monkeypatch.setenv("RADDE_DEMO_MOD", "acikli")
    assert _kargolanmis_siparisi_iptal(api) == 200
    monkeypatch.setenv("RADDE_DEMO_MOD", "duzeltilmis")
    assert _kargolanmis_siparisi_iptal(api) == 409


def test_varsayilan_mod_duzeltilmis(monkeypatch):
    monkeypatch.delenv("RADDE_DEMO_MOD")
    assert aciklar.mod() == "duzeltilmis"
    assert aciklar.acik_olanlar() == []


def test_secili_aciklar_moddan_once_gelir(monkeypatch):
    monkeypatch.setenv("RADDE_DEMO_MOD", "acikli")
    monkeypatch.setenv("RADDE_DEMO_ACIKLAR", "d-01, B-03")
    assert aciklar.acik_olanlar() == ["B-03", "D-01"]


@pytest.mark.parametrize(("degisken", "deger"), [("RADDE_DEMO_MOD", "yari"), ("RADDE_DEMO_ACIKLAR", "B-99")])
def test_gecersiz_ayar_reddedilir(monkeypatch, degisken, deger):
    monkeypatch.setenv(degisken, deger)
    with pytest.raises(ValueError):
        aciklar.acik("B-01")


def test_bilinmeyen_kod_hata():
    with pytest.raises(ValueError):
        aciklar.acik("X-01")


def test_test_uclari(api, monkeypatch):
    assert api.c.get("/test/aciklar").json() == {"mod": "duzeltilmis", "aciklar": []}
    monkeypatch.setenv("RADDE_DEMO_MOD", "acikli")
    assert len(api.c.get("/test/aciklar").json()["aciklar"]) == 20

    api.siparis()
    assert api.c.post("/test/sifirla").status_code == 200
    assert api.istek("admin1", "GET", "/siparisler/1").status_code == 404  # sıfırlandı

    monkeypatch.delenv("RADDE_DEMO")
    assert api.c.post("/test/sifirla").status_code == 404
    assert api.c.get("/test/aciklar").status_code == 404


def test_openapi_semasi(api):
    sema = api.c.get("/openapi.json").json()
    yollar = sema["paths"]
    assert not any(y.startswith("/test") for y in yollar)
    assert "/siparisler/{id}/iptal" in yollar
    assert sema["components"]["securitySchemes"]["HTTPBearer"]["scheme"] == "bearer"
    assert len([m for y in yollar.values() for m in y]) == 25
    assert app.title == "Radde demo API"


def test_motor_test_verisindeki_sema_guncel(api):
    """Motor testleri tests/veri/demo-api-openapi.json'u kullanır.
    Uçlar değişince güncelle: python demo-api/sema_kaydet.py
    """
    from sema_kaydet import HEDEF

    assert api.c.get("/openapi.json").json() == json.loads(HEDEF.read_text(encoding="utf-8"))
