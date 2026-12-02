"""Plantilla genérica para normalizar datos de tipo int, float y string.

Uso como módulo:
    from normalizar import normalizar_valor, normalizar_registro

    normalizar_valor(" 1.234 ", "int")          # -> 1234
    normalizar_valor("3,5", "float")             # -> 3.5
    normalizar_valor("  hola   MUNDO ", "str")   # -> "hola mundo"

    esquema = {"edad": "int", "precio": "float", "nombre": "str"}
    normalizar_registro({"edad": "30", "precio": "$1,200.50", "nombre": " Ana "}, esquema)

Uso por línea de comandos (CSV):
    python normalizar.py entrada.csv salida.csv --esquema edad:int precio:float nombre:str

Puntos pensados para personalizar están marcados con "PERSONALIZAR".
"""

from __future__ import annotations

import argparse
import csv
import math
import re
import sys
import unicodedata
from typing import Any, Callable, Dict, Iterable, Iterator, Optional

# PERSONALIZAR: textos que se consideran "vacíos" y se convierten en el valor nulo.
VALORES_NULOS = {"", "null", "none", "nan", "n/a", "na", "-", "--", "?", "sin dato"}

# PERSONALIZAR: símbolos que se quitan antes de convertir números.
SIMBOLOS_NUMERICOS = "$€£%"


class ErrorNormalizacion(ValueError):
    """Se lanza cuando un valor no se puede normalizar y errores='lanzar'."""


def es_nulo(valor: Any) -> bool:
    """Indica si el valor debe tratarse como nulo."""
    if valor is None:
        return True
    if isinstance(valor, float) and math.isnan(valor):
        return True
    if isinstance(valor, str) and valor.strip().lower() in VALORES_NULOS:
        return True
    return False


def _limpiar_numero(texto: str) -> str:
    """Quita espacios, símbolos y separadores de miles; deja '.' como decimal.

    Acepta formatos como "1,234.56", "1.234,56", "1 234,5", "-3,5", "$ 20".
    """
    t = texto.strip()
    for simbolo in SIMBOLOS_NUMERICOS:
        t = t.replace(simbolo, "")
    t = re.sub(r"\s+", "", t)

    # Paréntesis contables: (120) -> -120
    if t.startswith("(") and t.endswith(")"):
        t = "-" + t[1:-1]

    tiene_punto, tiene_coma = "." in t, "," in t
    if tiene_punto and tiene_coma:
        # El último separador que aparece es el decimal.
        if t.rfind(",") > t.rfind("."):
            t = t.replace(".", "").replace(",", ".")
        else:
            t = t.replace(",", "")
    elif tiene_coma:
        # "1,234,567" -> miles; "3,5" -> decimal.
        partes = t.split(",")
        if len(partes) > 2 or (len(partes) == 2 and len(partes[1]) == 3 and partes[0].lstrip("-") not in ("", "0")):
            t = t.replace(",", "")
        else:
            t = t.replace(",", ".")
    elif tiene_punto and t.count(".") > 1:
        # "1.234.567" -> miles.
        t = t.replace(".", "")
    return t


def normalizar_float(valor: Any, decimales: Optional[int] = None) -> float:
    """Convierte a float. Lanza ErrorNormalizacion si no es posible."""
    if isinstance(valor, bool):
        raise ErrorNormalizacion(f"No se acepta bool como número: {valor!r}")
    if isinstance(valor, (int, float)):
        resultado = float(valor)
    else:
        try:
            resultado = float(_limpiar_numero(str(valor)))
        except ValueError as exc:
            raise ErrorNormalizacion(f"No es un número válido: {valor!r}") from exc
    if math.isnan(resultado) or math.isinf(resultado):
        raise ErrorNormalizacion(f"Número no finito: {valor!r}")
    return round(resultado, decimales) if decimales is not None else resultado


def normalizar_int(valor: Any, redondear: bool = False) -> int:
    """Convierte a int.

    Si el valor tiene parte decimal ("3.7"), lanza error salvo que redondear=True.
    """
    numero = normalizar_float(valor)
    if numero.is_integer():
        return int(numero)
    if redondear:
        return int(round(numero))
    raise ErrorNormalizacion(f"Tiene parte decimal, no es entero: {valor!r}")


def normalizar_str(
    valor: Any,
    minusculas: bool = True,
    quitar_acentos: bool = False,
    largo_maximo: Optional[int] = None,
) -> str:
    """Limpia un texto: quita espacios extra, unifica Unicode y opcionalmente
    pasa a minúsculas, quita acentos y recorta el largo."""
    texto = unicodedata.normalize("NFC", str(valor))
    texto = re.sub(r"\s+", " ", texto).strip()
    if minusculas:
        texto = texto.lower()
    if quitar_acentos:
        texto = "".join(
            c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn"
        )
    if largo_maximo is not None:
        texto = texto[:largo_maximo]
    return texto


# PERSONALIZAR: agrega aquí nuevos tipos (por ejemplo "bool" o "fecha").
NORMALIZADORES: Dict[str, Callable[..., Any]] = {
    "int": normalizar_int,
    "float": normalizar_float,
    "str": normalizar_str,
}


def normalizar_valor(
    valor: Any,
    tipo: str,
    por_defecto: Any = None,
    errores: str = "nulo",
    **opciones: Any,
) -> Any:
    """Normaliza un valor al tipo indicado ("int", "float" o "str").

    - Los valores nulos devuelven `por_defecto`.
    - errores="nulo": un valor inválido devuelve `por_defecto`.
    - errores="lanzar": un valor inválido lanza ErrorNormalizacion.
    - errores="conservar": un valor inválido se devuelve sin cambios.
    - `opciones` se pasan al normalizador (p. ej. decimales=2, minusculas=False).
    """
    if tipo not in NORMALIZADORES:
        raise ValueError(f"Tipo desconocido: {tipo!r}. Usa uno de {sorted(NORMALIZADORES)}")
    if errores not in {"nulo", "lanzar", "conservar"}:
        raise ValueError("errores debe ser 'nulo', 'lanzar' o 'conservar'")
    if es_nulo(valor):
        return por_defecto
    try:
        return NORMALIZADORES[tipo](valor, **opciones)
    except ErrorNormalizacion:
        if errores == "lanzar":
            raise
        if errores == "conservar":
            return valor
        return por_defecto


def normalizar_registro(
    registro: Dict[str, Any],
    esquema: Dict[str, Any],
    errores: str = "nulo",
) -> Dict[str, Any]:
    """Normaliza un diccionario según un esquema.

    El esquema puede ser simple {"edad": "int"} o con opciones:
    {"precio": {"tipo": "float", "decimales": 2, "por_defecto": 0.0}}.
    Las columnas que no están en el esquema se dejan igual.
    """
    resultado = dict(registro)
    for campo, regla in esquema.items():
        if isinstance(regla, str):
            regla = {"tipo": regla}
        regla = dict(regla)
        tipo = regla.pop("tipo")
        por_defecto = regla.pop("por_defecto", None)
        errores_campo = regla.pop("errores", errores)
        resultado[campo] = normalizar_valor(
            registro.get(campo), tipo, por_defecto=por_defecto, errores=errores_campo, **regla
        )
    return resultado


def normalizar_registros(
    registros: Iterable[Dict[str, Any]], esquema: Dict[str, Any], errores: str = "nulo"
) -> Iterator[Dict[str, Any]]:
    """Versión para muchos registros (lista, lector CSV, etc.)."""
    for registro in registros:
        yield normalizar_registro(registro, esquema, errores=errores)


def normalizar_csv(
    entrada: str, salida: str, esquema: Dict[str, Any], errores: str = "nulo", separador: str = ","
) -> int:
    """Lee un CSV, normaliza las columnas del esquema y escribe el resultado.
    Devuelve la cantidad de filas procesadas."""
    with open(entrada, newline="", encoding="utf-8-sig") as f_in:
        lector = csv.DictReader(f_in, delimiter=separador)
        columnas = lector.fieldnames or []
        faltantes = [c for c in esquema if c not in columnas]
        if faltantes:
            raise ValueError(f"Columnas del esquema que no están en el CSV: {faltantes}")
        with open(salida, "w", newline="", encoding="utf-8") as f_out:
            escritor = csv.DictWriter(f_out, fieldnames=columnas, delimiter=separador)
            escritor.writeheader()
            filas = 0
            for fila in normalizar_registros(lector, esquema, errores=errores):
                escritor.writerow(fila)
                filas += 1
    return filas


def _parsear_esquema(pares: Iterable[str]) -> Dict[str, str]:
    esquema = {}
    for par in pares:
        campo, sep, tipo = par.partition(":")
        if not sep or not campo or tipo not in NORMALIZADORES:
            raise argparse.ArgumentTypeError(
                f"Esquema inválido {par!r}. Formato: columna:tipo con tipo en {sorted(NORMALIZADORES)}"
            )
        esquema[campo] = tipo
    return esquema


def main(argv: Optional[list] = None) -> int:
    parser = argparse.ArgumentParser(description="Normaliza columnas int, float y str de un CSV.")
    parser.add_argument("entrada", help="CSV de entrada")
    parser.add_argument("salida", help="CSV de salida")
    parser.add_argument(
        "--esquema", nargs="+", required=True, metavar="COLUMNA:TIPO",
        help="Ejemplo: --esquema edad:int precio:float nombre:str",
    )
    parser.add_argument(
        "--errores", choices=["nulo", "lanzar", "conservar"], default="nulo",
        help="Qué hacer con valores inválidos (por defecto: dejarlos vacíos)",
    )
    parser.add_argument("--separador", default=",", help="Separador del CSV (por defecto ',')")
    args = parser.parse_args(argv)

    try:
        esquema = _parsear_esquema(args.esquema)
        filas = normalizar_csv(args.entrada, args.salida, esquema, args.errores, args.separador)
    except (ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Listo: {filas} filas normalizadas en {args.salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
