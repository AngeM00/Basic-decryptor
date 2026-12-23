from __future__ import annotations

import re

# Build a standard 128-char printable alphabet skipping ASCII/Latin control chars:
# '!' (0x21) .. '~' (0x7E) = 94 chars, plus Latin Extended-A starting at U+0100 = 34 chars
_ALFABETO_BASE128_PRINTABLE = (
    "".join(chr(c) for c in range(0x21, 0x7F))
    + "".join(chr(c) for c in range(0x0100, 0x0122))
)
_MAPA_PRINTABLE = {ch: i for i, ch in enumerate(_ALFABETO_BASE128_PRINTABLE)}


def es_posible_base128(texto: str) -> bool:
    """
    Detect whether a string could be Base128-encoded (including printable
    Unicode variants using Latin-1 / Latin Extended-A characters).
    """
    if not texto or len(texto) < 2:
        return False

    # Allow standard ASCII (0..127) and Latin-1 / Latin Extended-A (<= 0x017F)
    if not all(ord(c) <= 0x017F for c in texto):
        return False

    # Presence of extended Latin chars (like Č, ė, ā, Đ) is a strong Base128 signal
    tiene_extendidos = any(ord(c) >= 128 for c in texto)
    if tiene_extendidos:
        return True

    # Otherwise check for uncommon symbols in normal English prose
    simbolos_raros = sum(not (c.isalnum() or c in " .,;:\n\r\t-_'\"!?()") for c in texto)
    if simbolos_raros > 0:
        return True

    return " " not in texto and len(texto) >= 8


def puntaje_ingles(texto: str, vocab: set[str]) -> float:
    """
    Compute the proportion of tokens in the text that exist in the English dictionary.
    """
    palabras = re.findall(r"[a-zA-Z]+", texto.lower())
    if not palabras:
        return 0.0
    coincidencias = sum(1 for p in palabras if p in vocab)
    return coincidencias / len(palabras)


def _unpack_7bit(valores: list[int]) -> bytes:
    """Unpack a sequence of 7-bit integers into 8-bit bytes."""
    bit_buffer = 0
    bits_in_buffer = 0
    output = bytearray()

    for val in valores:
        val &= 0x7F
        bit_buffer = (bit_buffer << 7) | val
        bits_in_buffer += 7
        if bits_in_buffer >= 8:
            bits_in_buffer -= 8
            output.append((bit_buffer >> bits_in_buffer) & 0xFF)

    return bytes(output)


def _es_texto_legible(raw: bytes) -> str | None:
    try:
        texto = raw.decode("utf-8")
        if texto and sum(c.isprintable() or c in "\n\r\t" for c in texto) / len(texto) > 0.9:
            return texto
    except UnicodeDecodeError:
        pass
    return None


def decodificar_base128(encoded_str: str) -> tuple[bytes, str | None]:
    """
    Decode Base128 using two common strategies:
    1. Printable 128-char alphabet (0x21..0x7E + 0x0100..0x0121).
    2. Raw 7-bit masked code points (ord(c) & 0x7F).
    Returns the first readable (raw_bytes, text) pair found.
    """
    # Strategy 1: Printable Unicode Base128 alphabet
    if all(c in _MAPA_PRINTABLE or c.isspace() for c in encoded_str):
        valores = [_MAPA_PRINTABLE[c] for c in encoded_str if not c.isspace()]
        raw = _unpack_7bit(valores)
        texto = _es_texto_legible(raw)
        if texto is not None:
            return raw, texto

    # Strategy 2: Standard 7-bit ASCII masking
    valores_raw = [ord(c) & 0x7F for c in encoded_str]
    raw = _unpack_7bit(valores_raw)
    texto = _es_texto_legible(raw)
    return raw, texto