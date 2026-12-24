"""Komut satırı: ``radde dogrula``, ``radde harita`` ve ``radde uclar``."""

from __future__ import annotations

import argparse
import sys

from radde import __version__
from radde.harita import tablo, tum_kombinasyonlar
from radde.kural import KuralHatasi, eksik_uclar, yukle
from radde.openapi import OpenAPIHatasi
from radde.openapi import tablo as uc_tablosu
from radde.openapi import yukle as openapi_yukle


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

    args = ana.parse_args(argv)
    try:
        return args.isle(args)
    except (KuralHatasi, OpenAPIHatasi, OSError) as e:
        print(f"Hata: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
