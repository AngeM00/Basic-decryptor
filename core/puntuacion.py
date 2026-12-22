from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

TOKEN_RE = re.compile(r"[a-zA-Z']+")

PALABRA_RE = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]{3,}")
SIMBOLO_RARO_RE = re.compile(r"[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\s.,;:!?¿¡'\"()-]")


@dataclass
class CandidatoResultado:
    score: float
    etapa: str
    algoritmo: str
    parametro: str
    texto: str
    valido: bool


def cargar_vocabulario(ruta: Path) -> set[str]:
    if not ruta.exists():
        return set()
    return {
        line.strip().lower()
        for line in ruta.read_text(encoding="utf-8", errors="ignore").splitlines()
        if line.strip()
    }


def evaluar_texto(texto: str, vocab: set[str], umbral: float = 55.0) -> tuple[float, bool]:
    if not texto:
        return -1e9, False

    n = len(texto)
    controles = sum(1 for c in texto if ord(c) < 32 and c not in "\r\n\t")
    reemplazos = texto.count("\ufffd")
    raros = len(SIMBOLO_RARO_RE.findall(texto))
    ratio_raros = raros / n

    letras = sum(1 for c in texto if c.isalpha()) / n
    espacios = texto.count(" ")
    ratio_espacios = espacios / n

    tokens = [m.group(0).lower() for m in PALABRA_RE.finditer(texto)]
    hits = sum(1 for t in tokens if t in vocab)
    ratio_vocab = (hits / len(tokens)) if tokens else 0.0

    penal = (
        controles * 40.0
        + reemplazos * 40.0
        + ratio_raros * 80.0
        + (35.0 if n > 20 and espacios == 0 else 0.0)
    )

    score = (
        hits * 12.0
        + ratio_vocab * 45.0
        + letras * 25.0
        + (15.0 if 0.08 <= ratio_espacios <= 0.28 else 0.0)
        - penal
    )

    # Criterio estricto para marcar OK
    tiene_estructura = (n <= 8 and letras >= 0.75 and ratio_raros == 0) or (
        len(tokens) >= 2 and hits >= 2 and ratio_vocab >= 0.40 and ratio_raros <= 0.12
    )
    valido = (
        controles == 0
        and reemplazos == 0
        and score >= umbral
        and tiene_estructura
    )
    return score, valido