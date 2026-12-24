"""Yanlış alarm yönetimi (T27, K-04): ``.radde-yoksay.yaml``.

    - parmak_izi: siparis.iptal/musteri/baskasi/kargolandi
      gerekce: "Zorunlu, boş olamaz."
      ekleyen: yagmur
      tarih: 2026-12-24
      bitis: 2027-03-01   # isteğe bağlı; geçince bulgu yeniden raporlanır

Yok sayılan bulgu raporda kalır (``yok_sayildi: true``) ama CI kapısını etkilemez.
"""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

PARMAK_IZI = re.compile(
    r"^[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*/[a-z][a-z0-9_]*/(kendisi|baskasi)/[a-z][a-z0-9_]*$"
)
VARSAYILAN_DOSYA = ".radde-yoksay.yaml"


class YoksayHatasi(ValueError):
    pass


@dataclass(frozen=True)
class Kayit:
    parmak_izi: str
    gerekce: str
    ekleyen: str
    tarih: dt.date
    bitis: dt.date | None = None

    def gecerli_mi(self, bugun: dt.date) -> bool:
        return self.bitis is None or bugun <= self.bitis

    def rapor(self) -> dict:
        d = {"gerekce": self.gerekce, "ekleyen": self.ekleyen, "tarih": self.tarih.isoformat()}
        if self.bitis:
            d["bitis"] = self.bitis.isoformat()
        return d

    def yaml(self) -> dict:
        return {"parmak_izi": self.parmak_izi, **self.rapor()}


def _tarih(deger: Any, yer: str) -> dt.date:
    if isinstance(deger, dt.date):
        return deger
    try:
        return dt.date.fromisoformat(str(deger))
    except ValueError:
        raise YoksayHatasi(f"{yer}: tarih YYYY-AA-GG biçiminde olmalı: {deger}") from None


def kayit_olustur(ham: Any, yer: str = "kayit") -> Kayit:
    if not isinstance(ham, dict):
        raise YoksayHatasi(f"{yer}: bir sözlük olmalı")
    bilinmeyen = set(ham) - {"parmak_izi", "gerekce", "ekleyen", "tarih", "bitis"}
    if bilinmeyen:
        raise YoksayHatasi(f"{yer}: bilinmeyen alan(lar): {', '.join(sorted(bilinmeyen))}")
    pi = ham.get("parmak_izi")
    if not isinstance(pi, str) or not PARMAK_IZI.match(pi):
        raise YoksayHatasi(
            f"{yer}: parmak_izi '<kaynak>.<islem>/<rol>/<sahip>/<durum>' biçiminde olmalı: {pi}"
        )
    gerekce = ham.get("gerekce")
    if not isinstance(gerekce, str) or not gerekce.strip():
        raise YoksayHatasi(f"{yer} ({pi}): gerekce zorunlu")
    ekleyen = ham.get("ekleyen")
    if not isinstance(ekleyen, str) or not ekleyen.strip():
        raise YoksayHatasi(f"{yer} ({pi}): ekleyen zorunlu")
    if "tarih" not in ham:
        raise YoksayHatasi(f"{yer} ({pi}): tarih zorunlu")
    tarih = _tarih(ham["tarih"], f"{yer}.tarih")
    bitis = _tarih(ham["bitis"], f"{yer}.bitis") if ham.get("bitis") is not None else None
    if bitis and bitis < tarih:
        raise YoksayHatasi(f"{yer} ({pi}): bitis tarihten önce olamaz")
    return Kayit(pi, gerekce.strip(), ekleyen.strip(), tarih, bitis)


def yukle(yol: str | Path) -> list[Kayit]:
    yol = Path(yol)
    if not yol.exists():
        return []
    try:
        veri = yaml.safe_load(yol.read_text(encoding="utf-8")) or []
    except yaml.YAMLError as e:
        raise YoksayHatasi(f"{yol}: YAML okunamadı: {e}") from e
    if not isinstance(veri, list):
        raise YoksayHatasi(f"{yol}: kayıt listesi olmalı")
    kayitlar = [kayit_olustur(k, f"{yol.name}[{i}]") for i, k in enumerate(veri, start=1)]
    tekrar = {k.parmak_izi for k in kayitlar if sum(x.parmak_izi == k.parmak_izi for x in kayitlar) > 1}
    if tekrar:
        raise YoksayHatasi(f"{yol}: aynı parmak izi birden çok kez: {', '.join(sorted(tekrar))}")
    return kayitlar


def uygula(rapor: dict, kayitlar: list[Kayit], bugun: dt.date | None = None) -> dict:
    """Geçerli kayıtlardaki bulguları ``yok_sayildi: true`` yapar; süresi dolanlara dokunmaz."""
    bugun = bugun or dt.date.today()
    gecerli = {k.parmak_izi: k for k in kayitlar if k.gecerli_mi(bugun)}
    for b in rapor["bulgular"]:
        k = gecerli.get(b["parmak_izi"])
        b["yok_sayildi"] = k is not None
        if k:
            b["yok_sayma"] = k.rapor()
        else:
            b.pop("yok_sayma", None)
    return rapor


def ekle(yol: str | Path, kayit: Kayit) -> None:
    """Dosyaya kayıt ekler; aynı parmak izi varsa günceller. Diğer kayıtlar korunur."""
    yol = Path(yol)
    kayitlar = [k for k in yukle(yol) if k.parmak_izi != kayit.parmak_izi] + [kayit]
    baslik = (
        "# Radde yok sayma kayıtları (T27). Her kayıtta gerekçe zorunlu; bitis geçince bulgu geri gelir.\n"
    )
    govde = yaml.safe_dump([k.yaml() for k in kayitlar], allow_unicode=True, sort_keys=False)
    yol.write_text(baslik + govde, encoding="utf-8")
