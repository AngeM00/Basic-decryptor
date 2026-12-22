from __future__ import annotations

import argparse
from pathlib import Path

from core.candidatos import cargar_claves, fuerza_bruta_acotada
from core.patrones import analizar_patrones
from core.puntuacion import cargar_vocabulario
from core.reporte import (
    imprimir_patrones,
    imprimir_tabla_candidatos,
    imprimir_veredicto_final,
)
from metodos.ataque_diccionario import atacar_con_claves
from metodos.caseros import DESCIFRADORES_CASEROS
from metodos.clasicos import probar_clasicos
from metodos.simetricos import probar_simetricos

BASE_DIR = Path(__file__).resolve().parent

def main() -> None:
    parser = argparse.ArgumentParser(description="Flujo por etapas: patrones -> clásicos -> simétricos.")
    parser.add_argument("--archivo", type=Path, default=BASE_DIR / "muestras" / "entrada.txt")
    parser.add_argument("--claves-archivo", type=Path, default=BASE_DIR / "dics" / "claves_candidatas.txt")
    parser.add_argument("--claves", nargs="*", default=["abc", "1234", "admin", "password", "secret"])
    parser.add_argument(
        "--bruta-claves",
        type=int,
        default=0,
        help="Longitud máxima para fuerza bruta acotada (0 = desactivado).",
    )
    args = parser.parse_args()

    texto = args.archivo.read_text(encoding="utf-8").strip() if args.archivo.exists() else ""
    if not texto:
        print("No hay texto en --archivo.")
        return

    vocab = cargar_vocabulario(BASE_DIR / "dics" / "words_en.txt")
    pistas = analizar_patrones(texto)
    imprimir_patrones(pistas)

    raw = pistas.raw_bytes or texto.encode("utf-8")
    claves = cargar_claves(args.claves_archivo, args.claves)

    claves = cargar_claves(BASE_DIR / "dics" / "claves_candidatas.txt")
    todos_los_candidatos = []

    # 1) Sin clave previa (clásicos + XOR 1 byte)
    if pistas.entropia_bytes < 7.2 or not (pistas.es_base64 or pistas.es_hex):
        res_clasicos = probar_clasicos(pistas.limpio, raw, vocab, claves[:20])
        todos_los_candidatos.extend(res_clasicos)
        imprimir_tabla_candidatos(res_clasicos, "CLÁSICOS / XOR")

    # 2) Diccionario sobre métodos caseros SOLO si hay claves cargadas
    if claves and not any(r.valido for r in todos_los_candidatos):
        res_dic = atacar_con_claves(pistas.limpio, claves, DESCIFRADORES_CASEROS, vocab)
        todos_los_candidatos.extend(res_dic)
        imprimir_tabla_candidatos(res_dic, "DICCIONARIO / CASEROS")

    # 3) Simétricos SOLO si hay claves cargadas y formato compatible
    if claves and (pistas.es_base64 or pistas.es_hex) and not any(r.valido for r in todos_los_candidatos):
        res_sim = probar_simetricos(raw, claves, vocab)
        todos_los_candidatos.extend(res_sim)
        imprimir_tabla_candidatos(res_sim, "SIMÉTRICOS")

    # 4) Respaldo opcional sin archivo de claves (solo si tú lo pides con --bruta-claves)
    if args.bruta_claves > 0 and not any(r.valido for r in todos_los_candidatos):
        claves_brutas = fuerza_bruta_acotada(long_max=args.bruta_claves)
        res_bruta = atacar_con_claves(
            pistas.limpio,
            claves_brutas,
            DESCIFRADORES_CASEROS,
            vocab,
            limite_claves=25_000,
        )
        todos_los_candidatos.extend(res_bruta)
        imprimir_tabla_candidatos(res_bruta, f"FUERZA BRUTA MAX={args.bruta_claves}")

    imprimir_veredicto_final(todos_los_candidatos)


if __name__ == "__main__":
    main()