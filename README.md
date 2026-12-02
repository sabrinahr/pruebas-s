# pruebas-s

Plantillas (modelos esqueleto) para completar tareas.

## `normalizar.py`: normalización genérica de datos

Script en Python (solo biblioteca estándar, Python 3.8+) que normaliza valores
`int`, `float` y `str`. Sirve como módulo o desde la línea de comandos con archivos CSV.

### Qué hace

| Tipo    | Normalización |
|---------|---------------|
| `int`   | Quita espacios, símbolos (`$ € £ %`) y separadores de miles. Acepta `"40.0"` → `40`. Si tiene decimales (`"3.7"`) se considera inválido, salvo `redondear=True`. |
| `float` | Igual que `int` y además reconoce coma o punto decimal (`"1.234,56"` y `"1,234.56"` → `1234.56`), paréntesis contables (`"(120)"` → `-120`) y `decimales=N` para redondear. |
| `str`   | Quita espacios al inicio y final, colapsa espacios repetidos y pasa a minúsculas. Opcional: `minusculas=False`, `quitar_acentos=True`, `largo_maximo=N`. |

**Nulos:** `None`, `""`, `"null"`, `"none"`, `"nan"`, `"n/a"`, `"-"`, etc. devuelven `por_defecto` (por defecto `None`).

**Valores inválidos** (por ejemplo `"abc"` como número), según `errores`:
- `"nulo"` (por defecto): devuelve `por_defecto`.
- `"lanzar"`: lanza `ErrorNormalizacion`.
- `"conservar"`: devuelve el valor original sin cambios.

### Uso como módulo

```python
from normalizar import normalizar_valor, normalizar_registros

normalizar_valor(" 42 ", "int")              # 42
normalizar_valor("1.234,56", "float")        # 1234.56
normalizar_valor("  Hola   MUNDO ", "str")   # "hola mundo"
normalizar_valor("N/A", "int", por_defecto=0)  # 0

esquema = {
    "nombre": {"tipo": "str", "minusculas": False},
    "edad": "int",
    "precio": {"tipo": "float", "decimales": 2, "por_defecto": 0.0},
}
filas = list(normalizar_registros(datos, esquema))
```

Ejemplo completo: `python ejemplos/ejemplo_uso.py`

### Uso desde la línea de comandos (CSV)

```bash
python normalizar.py ejemplos/datos_ejemplo.csv salida.csv \
    --esquema nombre:str edad:int precio:float ciudad:str
```

Opciones: `--errores nulo|lanzar|conservar` y `--separador ";"`.
Las columnas que no están en el esquema se copian sin cambios.

### Personalizar la plantilla

Busca los comentarios `PERSONALIZAR` en `normalizar.py`:
- `VALORES_NULOS`: textos que cuentan como vacío.
- `SIMBOLOS_NUMERICOS`: símbolos que se quitan de los números.
- `NORMALIZADORES`: agrega tus propios tipos (por ejemplo `"bool"` o `"fecha"`) con una función que reciba el valor y lance `ErrorNormalizacion` si no es válido.

### Pruebas

```bash
python -m unittest discover -s tests -v
```

### Ojo con un caso ambiguo

`"1.234"` (un solo punto y tres dígitos) se lee como decimal `1.234`, no como mil doscientos
treinta y cuatro. En cambio `"1,234"` se lee como `1234`. Si tus datos usan el punto como
separador de miles, ajusta `_limpiar_numero`.
