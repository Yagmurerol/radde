"""Bulgu sınıflandırma ve risk (T26, K-04).

Sınıf önceliği: rol hiçbir durumda izinli değilse ``BFLA``; rol izinli ama sahip ``baskasi`` ve
başkasının kaydına hiçbir durumda izin yoksa ``BOLA``; aksi halde ``DURUM``.

Risk: kuralda ``risk:`` yazılıysa o; yoksa yazma işlemi ``yuksek``, kişisel veri döndüren okuma
``yuksek`` (kişisel veri ifşası okumadan önce gelir), diğer okuma ``orta``.
"""

from __future__ import annotations

from typing import Any

from radde.harita import TEST_SAHIPLIKLERI
from radde.kural import Kural, KuralSeti

KISISEL_ALANLAR = {"ad", "soyad", "adres", "telefon", "eposta", "email", "tc", "tckn", "dogum_tarihi"}
OKUMA_METOTLARI = {"GET", "HEAD"}


def siniflandir(kurallar: KuralSeti, kural: Kural, rol: str, sahip: str) -> str:
    durumlar = kurallar.kaynaklar[kural.kaynak]
    if not any(kural.izinli_mi(rol, s, d) for s in TEST_SAHIPLIKLERI for d in durumlar):
        return "BFLA"
    if sahip == "baskasi" and not any(kural.izinli_mi(rol, "baskasi", d) for d in durumlar):
        return "BOLA"
    return "DURUM"


def _kisisel_veri_var(govde: Any) -> bool:
    if isinstance(govde, dict):
        return any(k.lower() in KISISEL_ALANLAR or _kisisel_veri_var(v) for k, v in govde.items())
    if isinstance(govde, list):
        return any(_kisisel_veri_var(v) for v in govde)
    return False


def risk(kural: Kural, metot: str, yanit_govdesi: Any) -> str:
    if kural.risk:
        return kural.risk
    if metot.upper() not in OKUMA_METOTLARI:
        return "yuksek"
    return "yuksek" if _kisisel_veri_var(yanit_govdesi) else "orta"
