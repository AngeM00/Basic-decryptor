from __future__ import annotations

import os
import sys
import textwrap
from typing import Iterable

from core.patrones import PistasEntrada
from core.puntuacion import CandidatoResultado


def _soporta_color() -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    return sys.stdout.isatty()


def _estilo(texto: str, codigo: str, usar_color: bool) -> str:
    if not usar_color:
        return texto
    return f"\033[{codigo}m{texto}\033[0m"


def imprimir_patrones(pistas: PistasEntrada) -> None:
    color = _soporta_color()
    titulo = _estilo(" INPUT INSPECTION ", "1;36", color)
    print(f"\n┌─{titulo}─────────────────────────────────────────────────┐")
    print(f"│ Clean length    : {len(pistas.limpio):<48} │")
    print(f"│ Entropy (bytes) : {pistas.entropia_bytes:<48} │")
    print(
        f"│ Formats         : b64={str(pistas.es_base64):<5} hex={str(pistas.es_hex):<5} "
        f"b128={str(pistas.es_base128):<5} salted={str(pistas.tiene_salted_openssl):<5}   │"
    )
    print(
        f"│ Blocks          : mod8={str(pistas.multiplo_8):<5} "
        f"mod16={str(pistas.multiplo_16):<5}                             │"
    )
    print("└────────────────────────────────────────────────────────────────────┘")


def imprimir_tabla_candidatos(candidatos: Iterable[CandidatoResultado], titulo: str = "TOP CANDIDATES") -> None:
    items = list(candidatos)
    if not items:
        print(f"\n[{titulo}] No candidates to display.")
        return

    color = _soporta_color()
    print(f"\n=== {titulo} ===")
    print(f"{'#':<2} {'STATUS':<6} {'SCORE':>7} {'STAGE':<10} {'ALGORITHM':<20} {'KEY/PARAM':<14} SAMPLE")
    print("-" * 107)

    for idx, r in enumerate(items, 1):
        estado = _estilo("OK", "1;32", color) if r.valido else _estilo("--", "2;37", color)
        muestra = r.texto.replace("\r", "").replace("\n", "↵")
        if len(muestra) > 38:
            muestra = muestra[:35] + "..."
        print(
            f"{idx:<2} {estado:<6} {r.score:>7.2f} {r.etapa:<10} "
            f"{r.algoritmo:<20} {r.parametro:<14} {muestra}"
        )


def imprimir_veredicto_final(candidatos: Iterable[CandidatoResultado]) -> None:
    color = _soporta_color()
    ordenados = sorted(candidatos, key=lambda r: (r.valido, r.score), reverse=True)
    ganador = ordenados[0] if ordenados and ordenados[0].valido else None

    print("\n" + "═" * 68)
    if ganador is not None:
        etiqueta = _estilo("✔ SOLUTION FOUND", "1;32", color)
        print(f"  {etiqueta}")
        print("═" * 68)
        print(f"  Stage      : {ganador.etapa}")
        print(f"  Algorithm  : {ganador.algoritmo}")
        print(f"  Key/Param  : {ganador.parametro}")
        print(f"  Score      : {ganador.score:.2f}")
        print("  Decrypted text:")
        ancho_caja = 72
        ancho_texto = ancho_caja - 4
        lineas_wrap: list[str] = []
        for linea in ganador.texto.splitlines() or [ganador.texto]:
            lineas_wrap.extend(textwrap.wrap(linea, width=ancho_texto) or [""])

        print("  ┌" + "─" * (ancho_caja - 2) + "┐")
        for l in lineas_wrap[:12]:  # Limit box height if the text is very long
            print(f"  │ {l:<{ancho_texto}} │")
        if len(lineas_wrap) > 12:
            print(f"  │ {'... (truncated in console) ...':<{ancho_texto}} │")
        print("  └" + "─" * (ancho_caja - 2) + "┘")
    else:
        etiqueta = _estilo("✖ NO VALID SOLUTION", "1;33", color)
        print(f"  {etiqueta}")
        print("═" * 68)
        if ordenados:
            mejor = ordenados[0]
            print(f"  Best attempt  : {mejor.algoritmo} (key={mejor.parametro}, score={mejor.score:.2f})")
            print(f"  Preview       : {mejor.texto[:120]!r}")
        print("  Suggestion    : check the key dictionary, mode/IV, or input format.")
    print("═" * 68)