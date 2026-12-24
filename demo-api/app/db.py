"""Veritabanı bağlantısı ve sıfırlama.

Adres ``RADDE_DB_URL`` ortam değişkeninden okunur (varsayılan ``sqlite:///./demo.db``).
Testler ``sqlite://`` (bellek) kullanır; her test başında ``sifirla()`` çağrılır.
"""

from __future__ import annotations

import os
from collections.abc import Iterator

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session
from sqlalchemy.pool import StaticPool


class Taban(DeclarativeBase):
    pass


_motor: Engine | None = None


def motor() -> Engine:
    global _motor
    if _motor is None:
        url = os.environ.get("RADDE_DB_URL", "sqlite:///./demo.db")
        secenekler: dict = {}
        if url.startswith("sqlite"):
            secenekler["connect_args"] = {"check_same_thread": False}
            if url in ("sqlite://", "sqlite:///:memory:"):
                secenekler["poolclass"] = StaticPool  # bellekteki veritabanı tek bağlantıda yaşar
        _motor = create_engine(url, **secenekler)
    return _motor


def motoru_kapat() -> None:
    """Bağlantıyı bırakır; sonraki ``motor()`` çağrısı ``RADDE_DB_URL``'i yeniden okur."""
    global _motor
    if _motor is not None:
        _motor.dispose()
        _motor = None


def oturum() -> Iterator[Session]:
    """FastAPI bağımlılığı: istek başına bir oturum."""
    with Session(motor()) as s:
        yield s


def tablolari_olustur() -> None:
    from app import models  # noqa: F401  (tabloları Taban'a kaydeder)

    Taban.metadata.create_all(motor())


def sifirla() -> None:
    """Tüm tabloları silip yeniden oluşturur ve seed verisini yükler."""
    from app import models  # noqa: F401
    from app.seed import seed_yukle

    Taban.metadata.drop_all(motor())
    Taban.metadata.create_all(motor())
    with Session(motor()) as s:
        seed_yukle(s)
        s.commit()
