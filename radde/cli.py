"""Komut satırı: ``radde dogrula`` ve ``radde harita``."""

from __future__ import annotations

import argparse
import sys

from radde import __version__
from radde.harita import tablo, tum_kombinasyonlar
from radde.kural import KuralHatasi, yukle


def _dogrula(args: argparse.Namespace) -> int:
    kurallar = yukle(args.dosya)
    toplam = len(tum_kombinasyonlar(kurallar))
    print(
        f"Geçerli: {len(kurallar.kurallar)} kural, {len(kurallar.roller)} rol, "
        f"{toplam} test kombinasyonu ({args.dosya})"
    )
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
    p.set_defaults(isle=_dogrula)

    p = alt.add_parser("harita", help="Beklenen Radde Haritasını yazdırır")
    p.add_argument("dosya")
    p.add_argument("--rol", help="Yalnızca bu rol")
    p.add_argument("--kural", help="Yalnızca bu kural, örn. siparis.iptal")
    p.set_defaults(isle=_harita)

    args = ana.parse_args(argv)
    try:
        return args.isle(args)
    except (KuralHatasi, OSError) as e:
        print(f"Hata: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
