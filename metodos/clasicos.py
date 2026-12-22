from __future__ import annotations

from core.puntuacion import CandidatoResultado, evaluar_texto


def _cesar_letras(texto: str, shift: int) -> str:
    out = []
    for c in texto:
        if "a" <= c <= "z":
            out.append(chr((ord(c) - 97 - shift) % 26 + 97))
        elif "A" <= c <= "Z":
            out.append(chr((ord(c) - 65 - shift) % 26 + 65))
        else:
            out.append(c)
    return "".join(out)


def _xor_utf8(raw: bytes, key: bytes) -> str:
    res = bytes(b ^ key[i % len(key)] for i, b in enumerate(raw))
    return res.decode("utf-8", errors="replace")


def probar_clasicos(
    texto: str,
    raw_bytes: bytes,
    vocab: set[str],
    claves_cortas: list[str],
    top_k: int = 5,
) -> list[CandidatoResultado]:
    resultados: list[CandidatoResultado] = []

    for k in range(26):
        plano = _cesar_letras(texto, k)
        score, valido = evaluar_texto(plano, vocab)
        resultados.append(CandidatoResultado(score, "clasicos", "cesar_letras", str(k), plano, valido))

    for b in range(256):
        plano = _xor_utf8(raw_bytes, bytes([b]))
        score, valido = evaluar_texto(plano, vocab)
        if score > 0:
            resultados.append(CandidatoResultado(score, "clasicos", "xor_1byte_utf8", str(b), plano, valido))

    for k in claves_cortas:
        plano = _xor_utf8(raw_bytes, k.encode("utf-8"))
        score, valido = evaluar_texto(plano, vocab)
        resultados.append(CandidatoResultado(score, "clasicos", "xor_key_utf8", k, plano, valido))

    resultados.sort(key=lambda r: r.score, reverse=True)
    return resultados[:top_k]