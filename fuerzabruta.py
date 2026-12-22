from __future__ import annotations

import itertools
import string
from typing import Iterable

ALFABETO_DEFAULT = string.ascii_lowercase + string.digits + string.ascii_uppercase


def generar_claves(
    alfabeto: str = ALFABETO_DEFAULT,
    long_max: int = 4,
    wordlist: Iterable[str] | None = None,
):
    vistas: set[str] = set()

    if wordlist:
        for palabra in wordlist:
            w = palabra.strip()
            if w and len(w) <= long_max and w not in vistas:
                vistas.add(w)
                yield w

    for longitud in range(1, long_max + 1):
        for tupla in itertools.product(alfabeto, repeat=longitud):
            candidato = "".join(tupla)
            if candidato not in vistas:
                yield candidato


def buscar_multiples_contrasenas(
    objetivos: set[str],
    long_max: int = 5,
    alfabeto: str = ALFABETO_DEFAULT,
    wordlist: Iterable[str] | None = None,
):
    encontradas: dict[str, int] = {}
    intentos = 0

    for clave in generar_claves(alfabeto=alfabeto, long_max=long_max, wordlist=wordlist):
        intentos += 1
        if clave in objetivos:
            encontradas[clave] = intentos
            if len(encontradas) == len(objetivos):
                break

    return encontradas, intentos