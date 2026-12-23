from __future__ import annotations

import argparse
from pathlib import Path

from core.candidatos import cargar_claves, fuerza_bruta_acotada
from core.patrones import analizar_patrones
from core.puntuacion import CandidatoResultado, cargar_vocabulario
from core.reporte import (
    imprimir_patrones,
    imprimir_tabla_candidatos,
    imprimir_veredicto_final,
)
from metodos.ataque_diccionario import atacar_con_claves
from metodos.base128 import decodificar_base128, puntaje_ingles
from metodos.caseros import DESCIFRADORES_CASEROS
from metodos.clasicos import probar_clasicos
from metodos.simetricos import probar_simetricos

BASE_DIR = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Staged flow: patterns -> Base128 -> classics -> dictionary -> symmetric."
    )
    parser.add_argument("--archivo", type=Path, default=BASE_DIR / "muestras" / "entrada.txt")
    parser.add_argument("--claves-archivo", type=Path, default=BASE_DIR / "dics" / "claves_candidatas.txt")
    parser.add_argument("--claves", nargs="*", default=["abc", "1234", "admin", "password", "secret"])
    parser.add_argument(
        "--bruta-claves",
        type=int,
        default=0,
        help="Maximum length for bounded brute-force (0 = disabled).",
    )
    args = parser.parse_args()

    texto = args.archivo.read_text(encoding="utf-8").strip() if args.archivo.exists() else ""
    if not texto:
        print("No text found in --archivo.")
        return

    vocab = cargar_vocabulario(BASE_DIR / "dics" / "words_en.txt")
    pistas = analizar_patrones(texto)
    imprimir_patrones(pistas)

    raw = pistas.raw_bytes or texto.encode("utf-8")
    # Load keys once, respecting CLI arguments
    claves = cargar_claves(args.claves_archivo, args.claves)
    todos_los_candidatos: list[CandidatoResultado] = []

    # 0) Base128 pre-stage validated against the English dictionary
    if pistas.es_base128:
        raw_b128, texto_b128 = decodificar_base128(pistas.limpio)
        if texto_b128 is not None:
            score_en = puntaje_ingles(texto_b128, vocab)
            es_valido = score_en >= 0.5
            res_b128 = [
                CandidatoResultado(
                    etapa="BASE128",
                    algoritmo="base128_7bit",
                    parametro="-",
                    texto=texto_b128,
                    score=round(score_en * 100, 2),
                    valido=es_valido,
                )
            ]
            todos_los_candidatos.extend(res_b128)
            imprimir_tabla_candidatos(res_b128, "BASE128")
            if es_valido:
                pistas.limpio = texto_b128
                raw = raw_b128

    # 1) Keyless methods (classics + 1-byte XOR)
    if not any(r.valido for r in todos_los_candidatos) and (
        pistas.entropia_bytes < 7.2 or not (pistas.es_base64 or pistas.es_hex)
    ):
        res_clasicos = probar_clasicos(pistas.limpio, raw, vocab, claves[:20])
        todos_los_candidatos.extend(res_clasicos)
        imprimir_tabla_candidatos(res_clasicos, "CLASSICS / XOR")

    # 2) Dictionary attack on custom methods ONLY if keys are loaded
    if claves and not any(r.valido for r in todos_los_candidatos):
        res_dic = atacar_con_claves(pistas.limpio, claves, DESCIFRADORES_CASEROS, vocab)
        todos_los_candidatos.extend(res_dic)
        imprimir_tabla_candidatos(res_dic, "DICTIONARY / CUSTOM")

    # 3) Symmetric ciphers ONLY if keys are loaded and format is compatible
    if claves and (pistas.es_base64 or pistas.es_hex) and not any(r.valido for r in todos_los_candidatos):
        res_sim = probar_simetricos(raw, claves, vocab)
        todos_los_candidatos.extend(res_sim)
        imprimir_tabla_candidatos(res_sim, "SYMMETRIC")

    # 4) Optional fallback without a key file (only if requested via --bruta-claves)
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
        imprimir_tabla_candidatos(res_bruta, f"BRUTE FORCE MAX={args.bruta_claves}")

    imprimir_veredicto_final(todos_los_candidatos)


if __name__ == "__main__":
    main()