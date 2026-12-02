import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from normalizar import (  # noqa: E402
    ErrorNormalizacion,
    normalizar_registro,
    normalizar_valor,
)


class TestNumeros(unittest.TestCase):
    def test_int(self):
        self.assertEqual(normalizar_valor(" 42 ", "int"), 42)
        self.assertEqual(normalizar_valor("1,234", "int"), 1234)
        self.assertEqual(normalizar_valor("1.234.567", "int"), 1234567)
        self.assertEqual(normalizar_valor("40.0", "int"), 40)
        self.assertEqual(normalizar_valor("(120)", "int"), -120)
        self.assertIsNone(normalizar_valor("3.7", "int"))
        self.assertEqual(normalizar_valor("3.7", "int", redondear=True), 4)

    def test_float(self):
        self.assertEqual(normalizar_valor("3,5", "float"), 3.5)
        self.assertEqual(normalizar_valor("0,500", "float"), 0.5)
        self.assertEqual(normalizar_valor("1.234,56", "float"), 1234.56)
        self.assertEqual(normalizar_valor("1,234.56", "float"), 1234.56)
        self.assertEqual(normalizar_valor("$ 20", "float"), 20.0)
        self.assertEqual(normalizar_valor("1 234,5", "float"), 1234.5)
        self.assertEqual(normalizar_valor(2.71828, "float", decimales=2), 2.72)

    def test_invalidos(self):
        self.assertIsNone(normalizar_valor("abc", "float"))
        self.assertEqual(normalizar_valor("abc", "float", errores="conservar"), "abc")
        with self.assertRaises(ErrorNormalizacion):
            normalizar_valor("abc", "float", errores="lanzar")
        self.assertIsNone(normalizar_valor(True, "int"))
        self.assertIsNone(normalizar_valor("inf", "float"))


class TestTexto(unittest.TestCase):
    def test_str(self):
        self.assertEqual(normalizar_valor("  Hola   MUNDO ", "str"), "hola mundo")
        self.assertEqual(normalizar_valor(" Hola ", "str", minusculas=False), "Hola")
        self.assertEqual(normalizar_valor("Ñandú", "str", quitar_acentos=True), "nandu")
        self.assertEqual(normalizar_valor("abcdef", "str", largo_maximo=3), "abc")
        self.assertEqual(normalizar_valor(123, "str"), "123")


class TestNulos(unittest.TestCase):
    def test_nulos(self):
        for v in (None, "", "  ", "NULL", "n/a", "NaN", float("nan")):
            self.assertIsNone(normalizar_valor(v, "int"))
        self.assertEqual(normalizar_valor("", "str", por_defecto="x"), "x")


class TestRegistro(unittest.TestCase):
    def test_registro(self):
        esquema = {"edad": "int", "precio": {"tipo": "float", "por_defecto": 0.0}}
        r = normalizar_registro({"edad": "30", "precio": "abc", "otro": " x "}, esquema)
        self.assertEqual(r, {"edad": 30, "precio": 0.0, "otro": " x "})

    def test_tipo_desconocido(self):
        with self.assertRaises(ValueError):
            normalizar_valor("1", "fecha")


if __name__ == "__main__":
    unittest.main()
