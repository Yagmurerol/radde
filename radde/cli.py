"""Komut satırı: ``dogrula``, ``harita``, ``uclar``, ``tara`` ve ``kesif``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from radde import __version__
from radde.harita import tablo, tum_kombinasyonlar
from radde.kural import KuralHatasi, eksik_uclar, yukle
from radde.openapi import OpenAPIHatasi
from radde.openapi import tablo as uc_tablosu
from radde.openapi import yukle as openapi_yukle
from radde.yapilandirma import YapilandirmaHatasi
from radde.yapilandirma import yukle as hedef_yukle


def _dogrula(args: argparse.Namespace) -> int:
    kurallar = yukle(args.dosya)
    toplam = len(tum_kombinasyonlar(kurallar))
    print(
        f"Geçerli: {len(kurallar.kurallar)} kural, {len(kurallar.roller)} rol, "
        f"{toplam} test kombinasyonu ({args.dosya})"
    )
    if args.openapi:
        eksikler = eksik_uclar(kurallar, (u.ad for u in openapi_yukle(args.openapi)))
        if eksikler:
            print(f"Hata: OpenAPI şemasında bulunmayan uç(lar) ({args.openapi}):", file=sys.stderr)
            for e in eksikler:
                print(f"  - {e}", file=sys.stderr)
            return 1
        print(f"Tüm uçlar OpenAPI şemasında var ({args.openapi})")
    return 0


def _uclar(args: argparse.Namespace) -> int:
    uclar = openapi_yukle(args.openapi)
    print(uc_tablosu(uclar))
    print(f"\n{len(uclar)} uç ({args.openapi})")
    return 0


def _baglan(hedef: str, roller, yikici_izin: bool):
    from radde.istemci import Istemci
    from radde.oturum import Oturumlar

    yapilandirma = hedef_yukle(hedef, roller=roller)
    return Oturumlar(Istemci(yapilandirma.hedef, yikici_izin=yikici_izin), yapilandirma)


def _tara(args: argparse.Namespace) -> int:
    from radde.yurutucu import tara

    kurallar = yukle(args.kurallar)
    oturumlar = _baglan(args.hedef, kurallar.roller, args.yikici_izin)

    def ilerleme(sira, toplam, k):
        if sira == 1 or sira % 20 == 0 or sira == toplam:
            print(f"  [{sira}/{toplam}] {k.kural} {k.rol}/{k.sahip}/{k.durum}", file=sys.stderr)

    rapor = tara(kurallar, oturumlar, kural_dosyasi=args.kurallar, ilerleme=ilerleme)
    cikti = Path(args.cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    dosya = cikti / "rapor.json"
    dosya.write_text(json.dumps(rapor, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sayac: dict[str, int] = {}
    for h in rapor["harita"]:
        sayac[h["sonuc"]] = sayac.get(h["sonuc"], 0) + 1
    print(
        f"{len(rapor['harita'])} kombinasyon: "
        + ", ".join(f"{v} {k}" for k, v in sorted(sayac.items()))
        + f" · {len(rapor['bulgular'])} bulgu · {rapor['tarama']['istek_sayisi']} istek · {dosya}"
    )
    return 0


def _kesif(args: argparse.Namespace) -> int:
    import yaml

    from radde.kesif import kesfet

    yapilandirma = hedef_yukle(args.hedef)
    oturumlar = _baglan(args.hedef, None, args.yikici_izin)
    uclar = openapi_yukle(args.openapi or yapilandirma.openapi_adresi)
    roller = sorted({k.rol for k in yapilandirma.kullanicilar.values()})
    taslak = kesfet(uclar, oturumlar, roller, tum_metotlar=args.tum_metotlar)
    Path(args.cikti).parent.mkdir(parents=True, exist_ok=True)
    Path(args.cikti).write_text(yaml.safe_dump(taslak, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(f"{len(uclar)} uç, {len(roller)} rol denendi: {args.cikti}")
    return 0


def _harita(args: argparse.Namespace) -> int:
    kurallar = yukle(args.dosya)
    if args.rol and args.rol not in kurallar.roller:
        print(f"Hata: tanımsız rol '{args.rol}'", file=sys.stderr)
        return 2
    secilen = kurallar.kurallar
    if args.kural:
        try:
            secilen = (kurallar.kural(args.kural),)
        except KeyError:
            print(f"Hata: tanımsız kural '{args.kural}'", file=sys.stderr)
            return 2
    roller = [args.rol] if args.rol else list(kurallar.roller)
    print("\n\n".join(tablo(kurallar, k, r) for k in secilen for r in roller))
    return 0


def main(argv: list[str] | None = None) -> int:
    # Windows konsolunda Türkçe karakterler bozulmasın.
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8")
    ana = argparse.ArgumentParser(prog="radde", description="Duruma bağlı yetki testi")
    ana.add_argument("--version", action="version", version=f"radde {__version__}")
    alt = ana.add_subparsers(dest="komut", required=True)

    p = alt.add_parser("dogrula", help="Kural dosyasını doğrular")
    p.add_argument("dosya")
    p.add_argument("--openapi", help="Kuraldaki uçları bu şemayla karşılaştır (dosya ya da URL)")
    p.set_defaults(isle=_dogrula)

    p = alt.add_parser("harita", help="Beklenen Radde Haritasını yazdırır")
    p.add_argument("dosya")
    p.add_argument("--rol", help="Yalnızca bu rol")
    p.add_argument("--kural", help="Yalnızca bu kural, örn. siparis.iptal")
    p.set_defaults(isle=_harita)

    p = alt.add_parser("uclar", help="OpenAPI/Swagger şemasındaki uçları listeler")
    p.add_argument("openapi", help="Dosya yolu ya da http(s) adresi")
    p.set_defaults(isle=_uclar)

    p = alt.add_parser("tara", help="Hedef API'yi kurallara göre tarar, rapor.json yazar")
    p.add_argument("--hedef", required=True, help="Hedef yapılandırması, ör. ornekler/hedef-demo.yaml")
    p.add_argument("--kurallar", required=True, help="Kural dosyası")
    p.add_argument("--cikti", default="raporlar", help="Çıktı klasörü (varsayılan: raporlar)")
    p.add_argument("--yikici-izin", action="store_true", help="DELETE ve yıkıcı işlemleri dene")
    p.set_defaults(isle=_tara)

    p = alt.add_parser("kesif", help="Her ucu her rolle dener, yetki matrisi taslağı yazar")
    p.add_argument("--hedef", required=True)
    p.add_argument("--openapi", help="Şema (verilmezse hedefin openapi adresi)")
    p.add_argument("--cikti", default="raporlar/yetki-matrisi-taslak.yaml")
    p.add_argument("--tum-metotlar", action="store_true", help="POST/PUT/PATCH'i de dene")
    p.add_argument("--yikici-izin", action="store_true", help="DELETE'i de dene")
    p.set_defaults(isle=_kesif)

    args = ana.parse_args(argv)
    try:
        return args.isle(args)
    except (KuralHatasi, OpenAPIHatasi, YapilandirmaHatasi, OSError) as e:
        print(f"Hata: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
