"""Ejemplo de uso de normalizar.py como módulo.

Ejecutar desde la raíz del repositorio:
    python ejemplos/ejemplo_uso.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from normalizar import normalizar_registros, normalizar_valor  # noqa: E402

# 1) Valores sueltos
print(normalizar_valor(" 42 ", "int"))                 # 42
print(normalizar_valor("1.234,56", "float"))           # 1234.56
print(normalizar_valor("3.14159", "float", decimales=2))  # 3.14
print(normalizar_valor("  Hola   MUNDO ", "str"))      # 'hola mundo'
print(normalizar_valor("Ñandú", "str", quitar_acentos=True))  # 'nandu'
print(normalizar_valor("N/A", "int", por_defecto=0))   # 0
print(normalizar_valor("abc", "float"))                # None

# 2) Una lista de registros con un esquema
datos = [
    {"nombre": "  Ana  PÉREZ ", "edad": "30", "precio": "$1,200.50"},
    {"nombre": "luis", "edad": "  25 ", "precio": "1.234,5"},
    {"nombre": "", "edad": "treinta", "precio": "abc"},
]
esquema = {
    "nombre": {"tipo": "str", "minusculas": False, "por_defecto": "(sin nombre)"},
    "edad": "int",
    "precio": {"tipo": "float", "decimales": 2, "por_defecto": 0.0},
}
for fila in normalizar_registros(datos, esquema):
    print(fila)
