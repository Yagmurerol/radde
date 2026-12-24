"""Kural dosyasının biçimi, yüklenmesi ve doğrulanması.

Bir kural dosyası üç bölümden oluşur:

    roller: [musteri, satici, admin]
    kaynaklar:
      siparis:
        durumlar: [olusturuldu, odendi, kargolandi, teslim_edildi]
    kurallar:
      - kaynak: siparis
        islem: iptal
        izin:                      # tek koşul ya da koşul listesi
          rol: musteri             # bir rol ya da rol listesi
          sahip: kendisi           # kendisi | baskasi | herhangi (varsayılan: herhangi)
          durum: [olusturuldu, odendi]   # yazılmazsa her durum

Bir istek, ``izin`` altındaki koşullardan **en az biri** sağlanıyorsa izinlidir; hiçbiri
sağlanmıyorsa yasaktır (varsayılan ret).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

SAHIPLIKLER = ("kendisi", "baskasi", "herhangi")


class KuralHatasi(ValueError):
    """Kural dosyası geçersiz."""


@dataclass(frozen=True)
class Kosul:
    roller: frozenset[str]
    sahip: str
    durumlar: frozenset[str] | None  # None: her durum

    def saglar(self, rol: str, sahip: str, durum: str) -> bool:
        if rol not in self.roller:
            return False
        if self.sahip != "herhangi" and self.sahip != sahip:
            return False
        return self.durumlar is None or durum in self.durumlar


@dataclass(frozen=True)
class Kural:
    kaynak: str
    islem: str
    kosullar: tuple[Kosul, ...]

    @property
    def ad(self) -> str:
        return f"{self.kaynak}.{self.islem}"

    def izinli_mi(self, rol: str, sahip: str, durum: str) -> bool:
        return any(k.saglar(rol, sahip, durum) for k in self.kosullar)


@dataclass(frozen=True)
class KuralSeti:
    roller: tuple[str, ...]
    kaynaklar: dict[str, tuple[str, ...]]  # kaynak -> durumlar (sıralı)
    kurallar: tuple[Kural, ...]

    def kural(self, ad: str) -> Kural:
        for k in self.kurallar:
            if k.ad == ad:
                return k
        raise KeyError(ad)


def _liste(deger: Any, alan: str, yer: str) -> list[str]:
    if isinstance(deger, str):
        return [deger]
    if isinstance(deger, list) and deger and all(isinstance(x, str) for x in deger):
        return deger
    raise KuralHatasi(f"{yer}: '{alan}' bir ad ya da boş olmayan ad listesi olmalı")


def _kosul(ham: Any, roller: set[str], durumlar: set[str], yer: str) -> Kosul:
    if not isinstance(ham, dict):
        raise KuralHatasi(f"{yer}: koşul bir sözlük olmalı")
    bilinmeyen = set(ham) - {"rol", "sahip", "durum"}
    if bilinmeyen:
        raise KuralHatasi(f"{yer}: bilinmeyen alan(lar): {', '.join(sorted(bilinmeyen))}")
    if "rol" not in ham:
        raise KuralHatasi(f"{yer}: 'rol' zorunlu")

    kosul_rolleri = _liste(ham["rol"], "rol", yer)
    for r in kosul_rolleri:
        if r not in roller:
            raise KuralHatasi(f"{yer}: tanımsız rol '{r}'")

    sahip = ham.get("sahip", "herhangi")
    if sahip not in SAHIPLIKLER:
        raise KuralHatasi(f"{yer}: 'sahip' şunlardan biri olmalı: {', '.join(SAHIPLIKLER)}")

    kosul_durumlari = None
    if "durum" in ham:
        kosul_durumlari = _liste(ham["durum"], "durum", yer)
        for d in kosul_durumlari:
            if d not in durumlar:
                raise KuralHatasi(f"{yer}: kaynakta tanımsız durum '{d}'")

    return Kosul(
        roller=frozenset(kosul_rolleri),
        sahip=sahip,
        durumlar=frozenset(kosul_durumlari) if kosul_durumlari is not None else None,
    )


def ayristir(veri: Any) -> KuralSeti:
    """YAML'dan okunmuş veriyi doğrulayıp ``KuralSeti``ne çevirir."""
    if not isinstance(veri, dict):
        raise KuralHatasi("Kural dosyası bir sözlük olmalı")
    for alan in ("roller", "kaynaklar", "kurallar"):
        if alan not in veri:
            raise KuralHatasi(f"'{alan}' bölümü eksik")

    roller = _liste(veri["roller"], "roller", "roller")

    if not isinstance(veri["kaynaklar"], dict) or not veri["kaynaklar"]:
        raise KuralHatasi("'kaynaklar' boş olmayan bir sözlük olmalı")
    kaynaklar: dict[str, tuple[str, ...]] = {}
    for ad, tanim in veri["kaynaklar"].items():
        if not isinstance(tanim, dict) or "durumlar" not in tanim:
            raise KuralHatasi(f"kaynaklar.{ad}: 'durumlar' listesi zorunlu")
        kaynaklar[ad] = tuple(_liste(tanim["durumlar"], "durumlar", f"kaynaklar.{ad}"))

    if not isinstance(veri["kurallar"], list) or not veri["kurallar"]:
        raise KuralHatasi("'kurallar' boş olmayan bir liste olmalı")
    kurallar: list[Kural] = []
    gorulen: set[str] = set()
    for i, ham in enumerate(veri["kurallar"], start=1):
        yer = f"kurallar[{i}]"
        if not isinstance(ham, dict):
            raise KuralHatasi(f"{yer}: kural bir sözlük olmalı")
        for alan in ("kaynak", "islem", "izin"):
            if alan not in ham:
                raise KuralHatasi(f"{yer}: '{alan}' zorunlu")
        kaynak = ham["kaynak"]
        if kaynak not in kaynaklar:
            raise KuralHatasi(f"{yer}: tanımsız kaynak '{kaynak}'")
        yer = f"{yer} ({kaynak}.{ham['islem']})"
        if f"{kaynak}.{ham['islem']}" in gorulen:
            raise KuralHatasi(
                f"{yer}: aynı kaynak ve işlem için ikinci kural; koşulları tek kuralda birleştir"
            )
        gorulen.add(f"{kaynak}.{ham['islem']}")

        izin = ham["izin"]
        ham_kosullar = izin if isinstance(izin, list) else [izin]
        if not ham_kosullar:
            raise KuralHatasi(f"{yer}: 'izin' en az bir koşul içermeli")
        kosullar = tuple(
            _kosul(k, set(roller), set(kaynaklar[kaynak]), f"{yer} izin[{j}]")
            for j, k in enumerate(ham_kosullar, start=1)
        )
        kurallar.append(Kural(kaynak=kaynak, islem=str(ham["islem"]), kosullar=kosullar))

    return KuralSeti(roller=tuple(roller), kaynaklar=kaynaklar, kurallar=tuple(kurallar))


def yukle(yol: str | Path) -> KuralSeti:
    """Bir kural dosyasını okur ve doğrular."""
    with open(yol, encoding="utf-8") as f:
        try:
            veri = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise KuralHatasi(f"YAML okunamadı: {e}") from e
    return ayristir(veri)
