"""Hash de contraseñas y tokens de sesión (solo biblioteca estándar)."""
import hashlib
import hmac
import secrets

# Parámetros scrypt recomendados por OWASP para almacenamiento de contraseñas.
_N, _R, _P, _LARGO = 2**14, 8, 1, 32


def hash_contrasena(contrasena: str) -> str:
    sal = secrets.token_bytes(16)
    dk = hashlib.scrypt(contrasena.encode(), salt=sal, n=_N, r=_R, p=_P, dklen=_LARGO)
    return f"scrypt${sal.hex()}${dk.hex()}"


def verificar_contrasena(contrasena: str, guardado: str) -> bool:
    try:
        esquema, sal_hex, dk_hex = guardado.split("$")
    except ValueError:
        return False
    if esquema != "scrypt":
        return False
    dk = hashlib.scrypt(contrasena.encode(), salt=bytes.fromhex(sal_hex), n=_N, r=_R, p=_P, dklen=_LARGO)
    return hmac.compare_digest(dk.hex(), dk_hex)


def nuevo_token() -> str:
    return secrets.token_urlsafe(32)


def huella_token(token: str) -> str:
    """En la BD solo se guarda el SHA-256 del token: si se filtra la tabla, los tokens no sirven."""
    return hashlib.sha256(token.encode()).hexdigest()
