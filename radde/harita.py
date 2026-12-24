"""Beklenen Radde Haritası ve test kombinasyonları.

M1'de yalnızca **kural** sütunu üretilir. M3'te motor her kombinasyonu API'de dener ve
**gerçek** sütununu doldurur; ikisi farklıysa bulgu çıkar.
"""

from __future__ import annotations

from dataclasses import dataclass

from radde.kural import Kural, KuralSeti

# Haritada denenen sahiplikler. "herhangi" bir kural koşuludur, test durumu değildir.
TEST_SAHIPLIKLERI = ("kendisi", "baskasi")


@dataclass(frozen=True)
class Kombinasyon:
    kural: str
    rol: str
    sahip: str
    durum: str
    beklenen_izinli: bool


def kombinasyonlar(kurallar: KuralSeti, kural: Kural) -> list[Kombinasyon]:
    """Bir kural için denenecek tüm (rol, sahiplik, durum) kombinasyonları."""
    return [
        Kombinasyon(
            kural=kural.ad,
            rol=rol,
            sahip=sahip,
            durum=durum,
            beklenen_izinli=kural.izinli_mi(rol, sahip, durum),
        )
        for rol in kurallar.roller
        for sahip in TEST_SAHIPLIKLERI
        for durum in kurallar.kaynaklar[kural.kaynak]
    ]


def tum_kombinasyonlar(kurallar: KuralSeti) -> list[Kombinasyon]:
    return [k for kural in kurallar.kurallar for k in kombinasyonlar(kurallar, kural)]


def tablo(kurallar: KuralSeti, kural: Kural, rol: str) -> str:
    """Bir kural ve rol için beklenen haritayı Markdown tablosu olarak verir."""
    satirlar = [
        f"### {kural.ad} · rol: {rol}",
        "",
        "| Aşama | Kendi kaydı | Başkasının kaydı |",
        "|---|---|---|",
    ]
    for durum in kurallar.kaynaklar[kural.kaynak]:
        hucreler = ["İzinli" if kural.izinli_mi(rol, s, durum) else "Yasak" for s in TEST_SAHIPLIKLERI]
        satirlar.append(f"| {durum} | {hucreler[0]} | {hucreler[1]} |")
    return "\n".join(satirlar)
