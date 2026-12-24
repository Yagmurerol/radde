"""Sözleşme testleri: örnek rapor şemaya ve kural dosyasına uyuyor mu? (docs/sozlesmeler.md)"""

import json
import re
from pathlib import Path

import jsonschema
import pytest

from radde.kural import yukle

KOK = Path(__file__).resolve().parents[1]
SEMA = json.loads((KOK / "docs" / "rapor.schema.json").read_text(encoding="utf-8"))
ORNEK_YOLU = KOK / "ornekler" / "rapor-ornek.json"
ORNEK = json.loads(ORNEK_YOLU.read_text(encoding="utf-8"))
KURALLAR = yukle(KOK / "ornekler" / "kurallar" / "siparis.yaml")


def karar(izinli: bool) -> str:
    return "izinli" if izinli else "yasak"


def sinif(kural: str, rol: str, sahip: str) -> str:
    """K-04 / T26 sınıf önceliği: BFLA -> BOLA -> DURUM."""
    k = KURALLAR.kural(kural)
    durumlar = KURALLAR.kaynaklar[k.kaynak]
    if not any(k.izinli_mi(rol, s, d) for s in ("kendisi", "baskasi") for d in durumlar):
        return "BFLA"
    if sahip == "baskasi" and not any(k.izinli_mi(rol, "baskasi", d) for d in durumlar):
        return "BOLA"
    return "DURUM"


def test_sema_gecerli():
    jsonschema.Draft202012Validator.check_schema(SEMA)


def test_ornek_semaya_uyuyor():
    jsonschema.validate(ORNEK, SEMA)


def test_sema_maskelenmemis_tokeni_reddeder():
    bozuk = json.loads(json.dumps(ORNEK))
    bozuk["bulgular"][0]["kanit"]["istek"]["basliklar"]["Authorization"] = "Bearer eyJhbGciOiJIUzI1NiJ9.x.y"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bozuk, SEMA)


def test_ornekte_token_yok():
    metin = ORNEK_YOLU.read_text(encoding="utf-8")
    assert not re.search(r"eyJ[A-Za-z0-9_-]{8,}", metin), "örnek raporda JWT benzeri değer var"


def test_harita_kural_dosyasiyla_uyumlu():
    for h in ORNEK["harita"]:
        beklenen = KURALLAR.kural(h["kural"]).izinli_mi(h["rol"], h["sahip"], h["durum"])
        assert h["beklenen"] == karar(beklenen), h
        assert h["sonuc"] == ("uyumlu" if h["beklenen"] == h["gercek"] else "ihlal"), h


def test_her_ihlal_bir_bulgu():
    ihlaller = {
        f"{h['kural']}/{h['rol']}/{h['sahip']}/{h['durum']}" for h in ORNEK["harita"] if h["sonuc"] == "ihlal"
    }
    parmak_izleri = [b["parmak_izi"] for b in ORNEK["bulgular"]]
    assert len(parmak_izleri) == len(set(parmak_izleri)), "parmak izi tekrar ediyor"
    assert set(parmak_izleri) == ihlaller


@pytest.mark.parametrize("bulgu", ORNEK["bulgular"], ids=lambda b: b["parmak_izi"])
def test_bulgu_k04_kurallarina_uyuyor(bulgu):
    assert bulgu["parmak_izi"] == f"{bulgu['kural']}/{bulgu['rol']}/{bulgu['sahip']}/{bulgu['durum']}"
    assert bulgu["sinif"] == sinif(bulgu["kural"], bulgu["rol"], bulgu["sahip"])
    assert bulgu["en_kisa_yol"][-1].get("ihlal") is True
    kullanicilar = ORNEK["tarama"]["kullanicilar"]
    assert kullanicilar[bulgu["kanit"]["istek"]["kullanici"]] == bulgu["rol"]
