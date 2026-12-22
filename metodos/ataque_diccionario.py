from __future__ import annotations

from typing import Callable, Iterable

from core.puntuacion import CandidatoResultado, evaluar_texto


def atacar_con_claves(
    texto: str,
    claves: Iterable[str],
    descifradores: list[tuple[str, Callable[[str, str], str]]],
    vocab: set[str],
    limite_claves: int = 50_000,
    top_k: int = 5,
) -> list[CandidatoResultado]:
    mejores: list[CandidatoResultado] = []

    for i, clave in enumerate(claves):
        if i >= limite_claves:
            break
        for nombre_alg, fn in descifradores:
            try:
                plano = fn(texto, clave)
            except Exception:
                continue

            if plano.count("\ufffd") > 2:
                continue

            score, valido = evaluar_texto(plano, vocab)
            if valido:
                return [CandidatoResultado(score, "diccionario", nombre_alg, clave, plano, True)]

            if score > 25.0:
                mejores.append(CandidatoResultado(score, "diccionario", nombre_alg, clave, plano, False))
                mejores.sort(key=lambda r: r.score, reverse=True)
                if len(mejores) > top_k:
                    mejores.pop()

    return mejores