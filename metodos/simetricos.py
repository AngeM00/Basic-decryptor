from __future__ import annotations
from typing import Any

import hashlib
from typing import Any, Callable

from core.puntuacion import CandidatoResultado, evaluar_texto

AES: Any = None
ARC4: Any = None
DES: Any = None
DES3: Any = None
unpad: Any = None

try:
    from Crypto.Cipher import AES as _AES, ARC4 as _ARC4, DES as _DES, DES3 as _DES3
    from Crypto.Util.Padding import unpad as _unpad

    AES, ARC4, DES, DES3, unpad = _AES, _ARC4, _DES, _DES3, _unpad
    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False


def _evp_bytes_to_key(password: bytes, salt: bytes, key_len: int, iv_len: int) -> tuple[bytes, bytes]:
    dt = b""
    d = b""
    while len(dt) < key_len + iv_len:
        d = hashlib.md5(d + password + salt).digest()
        dt += d
    return dt[:key_len], dt[key_len : key_len + iv_len]


def probar_simetricos(
    raw_bytes: bytes,
    claves: list[str],
    vocab: set[str],
    top_k: int = 5,
) -> list[CandidatoResultado]:
    if not HAS_CRYPTO or not raw_bytes or not claves:
        return []

    salted = raw_bytes.startswith(b"Salted__") and len(raw_bytes) > 16
    salt = raw_bytes[8:16] if salted else b""
    payload = raw_bytes[16:] if salted else raw_bytes
    resultados: list[CandidatoResultado] = []

    for clave in claves:
        pwd = clave.encode("utf-8")
        pruebas: list[tuple[str, Callable[[], bytes]]] = [
            ("rc4", lambda p=pwd, d=raw_bytes: ARC4.new(p).decrypt(d)),
        ]

        if len(raw_bytes) % 16 == 0:
            k16 = hashlib.sha256(pwd).digest()[:16]
            pruebas.append(
                ("aes-128-cbc-sha256", lambda k=k16, d=raw_bytes: unpad(AES.new(k, AES.MODE_CBC, b"\x00" * 16).decrypt(d), 16))
            )

        if salted and len(payload) % 16 == 0:
            def _openssl(p=pwd, s=salt, c=payload) -> bytes:
                k, iv = _evp_bytes_to_key(p, s, 32, 16)
                return unpad(AES.new(k, AES.MODE_CBC, iv).decrypt(c), 16)

            pruebas.append(("aes-256-cbc-openssl", _openssl))

        if len(raw_bytes) % 8 == 0:
            k_des = hashlib.md5(pwd).digest()[:8]
            pruebas.append(("des-ecb-md5", lambda k=k_des, d=raw_bytes: unpad(DES.new(k, DES.MODE_ECB).decrypt(d), 8)))
            k_3des = DES3.adjust_key_parity(hashlib.sha256(pwd).digest()[:24])
            pruebas.append(("3des-ecb-sha256", lambda k=k_3des, d=raw_bytes: unpad(DES3.new(k, DES.MODE_ECB).decrypt(d), 8)))

        for alg, fn in pruebas:
            try:
                plano = fn().decode("utf-8")
            except Exception:
                continue
            score, valido = evaluar_texto(plano, vocab)
            if valido or score > 0:
                resultados.append(CandidatoResultado(score, "simetricos", alg, clave, plano, valido))

    resultados.sort(key=lambda r: r.score, reverse=True)
    return resultados[:top_k]