from __future__ import annotations

import itertools
import string
from pathlib import Path
from typing import Iterable

ALFABETO_CORTO = string.ascii_lowercase + string.digits


def cargar_claves(ruta: Path | None, extras: Iterable[str] = ()) -> list[str]:
    claves: list[str] = []
    vistos: set[str] = set()

    for c in extras:
        c = c.strip()
        if c and c not in vistos:
            vistos.add(c)
            claves.append(c)

    if ruta and ruta.exists():
        for linea in ruta.read_text(encoding="utf-8", errors="ignore").splitlines():
            c = linea.strip()
            if c and c not in vistos:
                vistos.add(c)
                claves.append(c)

    return claves


def fuerza_bruta_acotada(long_max: int, alfabeto: str = ALFABETO_CORTO) -> Iterable[str]:
    for longitud in range(1, long_max + 1):
        for tupla in itertools.product(alfabeto, repeat=longitud):
            yield "".join(tupla)