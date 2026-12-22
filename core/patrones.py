from __future__ import annotations

import base64
import binascii
import html
import math
import urllib.parse
from dataclasses import dataclass


@dataclass
class PistasEntrada:
    original: str
    limpio: str
    entropia_bytes: float
    es_base64: bool
    es_hex: bool
    tiene_salted_openssl: bool
    multiplo_8: bool
    multiplo_16: bool
    raw_bytes: bytes | None


def _entropia(data: bytes) -> float:
    if not data:
        return 0.0
    freq = [0] * 256
    for b in data:
        freq[b] += 1
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in freq if c)


def analizar_patrones(texto: str) -> PistasEntrada:
    limpio = urllib.parse.unquote(html.unescape(texto)).strip()
    compacto = "".join(limpio.split())

    raw: bytes | None = None
    es_b64 = False
    es_hex = False

    try:
        raw = base64.b64decode(compacto, validate=True)
        es_b64 = len(raw) > 0
    except (binascii.Error, ValueError):
        pass

    if raw is None:
        try:
            raw = bytes.fromhex(compacto)
            es_hex = len(raw) > 0
        except ValueError:
            pass

    if raw is None:
        raw = limpio.encode("utf-8", errors="replace")

    salted = raw.startswith(b"Salted__")
    return PistasEntrada(
        original=texto,
        limpio=limpio,
        entropia_bytes=round(_entropia(raw), 2),
        es_base64=es_b64,
        es_hex=es_hex,
        tiene_salted_openssl=salted,
        multiplo_8=(len(raw) % 8 == 0),
        multiplo_16=(len(raw) % 16 == 0),
        raw_bytes=raw,
    )