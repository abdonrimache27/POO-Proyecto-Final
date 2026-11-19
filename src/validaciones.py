"""Comprobaciones de los datos de entrada."""
import re


def texto(valor, campo, maximo=80):
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"{campo}: el campo es obligatorio")
    valor = valor.strip()
    if len(valor) > maximo or any(not c.isprintable() for c in valor):
        raise ValueError(f"{campo}: máximo {maximo} caracteres y sin caracteres de control")
    return valor


def nombre(valor):
    valor = texto(valor, "Nombre", 100)
    if not any(c.isalpha() for c in valor) or any(not (c.isalpha() or c in " '-’") for c in valor):
        raise ValueError("El nombre debe contener letras; no números ni símbolos")
    return " ".join(valor.split())


def dni(valor):
    if not isinstance(valor, str):
        raise ValueError("Ingrese el DNI como texto usando solo números")
    if not valor or not valor.strip():
        raise ValueError("Ingrese el DNI")
    if re.fullmatch(r"[0-9]+", valor) is None:
        raise ValueError("El DNI solo admite números; no ingrese letras, espacios ni símbolos")
    if len(valor) < 8:
        raise ValueError("El DNI está incompleto: debe tener 8 dígitos")
    if len(valor) > 8:
        raise ValueError("El DNI tiene demasiados dígitos: debe tener 8")
    return valor


def codigo(valor, campo="Código"):
    valor = texto(valor, campo, 20).upper()
    if re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)*", valor) is None:
        raise ValueError(f"{campo}: use letras, números y guiones entre grupos")
    return valor


def placa(valor):
    valor = texto(valor, "Placa", 7).upper()
    if re.fullmatch(r"[A-Z0-9]{3}-?[A-Z0-9]{3}", valor) is None:
        raise ValueError("La placa debe tener 6 letras o números; guion opcional en el centro")
    return valor.replace("-", "")


def entero_positivo(valor, campo="Número", maximo=None):
    if not isinstance(valor, str) or re.fullmatch(r"[0-9]+", valor.strip()) is None:
        raise ValueError(f"{campo}: ingrese un número entero positivo")
    numero = int(valor.strip())
    if numero < 1 or (maximo is not None and numero > maximo):
        limite = f" entre 1 y {maximo}" if maximo else " mayor que cero"
        raise ValueError(f"{campo}: debe ser{limite}")
    return numero
