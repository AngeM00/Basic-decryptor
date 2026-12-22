from __future__ import annotations

from typing import Callable


def vig_unicode_menos(texto: str, clave: str) -> str:
    """Resta modular del código Unicode de cada carácter usando la clave repetida."""
    if not clave or not texto:
        return texto
    shifts = [ord(c) for c in clave]
    n = len(shifts)
    return "".join(
        chr((ord(ch) - shifts[i % n]) % 0x110000)
        for i, ch in enumerate(texto)
    )


def vig_unicode_mas(texto: str, clave: str) -> str:
    """Suma modular del código Unicode de cada carácter usando la clave repetida."""
    if not clave or not texto:
        return texto
    shifts = [ord(c) for c in clave]
    n = len(shifts)
    return "".join(
        chr((ord(ch) + shifts[i % n]) % 0x110000)
        for i, ch in enumerate(texto)
    )


def vig_mod2048_menos(texto: str, clave: str) -> str:
    """Variante con módulo 2048 (útil si el cifrado acotó el rango de caracteres)."""
    if not clave or not texto:
        return texto
    shifts = [ord(c) for c in clave]
    n = len(shifts)
    return "".join(
        chr((ord(ch) - shifts[i % n]) % 2048)
        for i, ch in enumerate(texto)
    )


def xor_ords(texto: str, clave: str) -> str:
    """XOR directo entre ord(ch) y ord(clave[i % len(clave)])."""
    if not clave or not texto:
        return texto
    ks = [ord(c) for c in clave]
    n = len(ks)
    return "".join(
        chr(ord(ch) ^ ks[i % n])
        for i, ch in enumerate(texto)
    )


def xor_utf8(texto: str, clave: str) -> str:
    """XOR byte a byte sobre la representación UTF-8 del texto y la clave."""
    if not clave or not texto:
        return texto
    raw = texto.encode("utf-8", errors="replace")
    kb = clave.encode("utf-8")
    out = bytes(b ^ kb[i % len(kb)] for i, b in enumerate(raw))
    return out.decode("utf-8", errors="replace")


DESCIFRADORES_CASEROS: list[tuple[str, Callable[[str, str], str]]] = [
    ("vig_unicode_menos", vig_unicode_menos),
    ("vig_unicode_mas", vig_unicode_mas),
    ("vig_mod2048_menos", vig_mod2048_menos),
    ("xor_ords", xor_ords),
    ("xor_utf8", xor_utf8),
]