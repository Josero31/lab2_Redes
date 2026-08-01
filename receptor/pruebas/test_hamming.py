"""
Pruebas unitarias del algoritmo de Hamming (lado receptor).
Ejecutar desde la carpeta receptor/:
    python3 -m unittest discover -s pruebas -v
"""

import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from algoritmos import hamming            # noqa: E402
from capas import presentacion            # noqa: E402


def codificar_bloque_referencia(datos: str) -> str:
    """Codificador Hamming en Python, espejo del emisor en C++.
    Se usa solo para generar casos de prueba."""
    m = len(datos)
    r = hamming.calcular_r(m)
    n = m + r
    bits = [0] * (n + 1)
    j = 0
    for i in range(1, n + 1):
        if not hamming.es_potencia_de_dos(i):
            bits[i] = int(datos[j])
            j += 1
    p = 0
    while (1 << p) <= n:
        pos = 1 << p
        paridad = 0
        for i in range(1, n + 1):
            if i != pos and (i & pos):
                paridad ^= bits[i]
        bits[pos] = paridad
        p += 1
    return "".join(str(b) for b in bits[1:])


def codificar(bits: str, m: int) -> str:
    relleno = (-len(bits)) % m
    bits += "0" * relleno
    return "".join(codificar_bloque_referencia(bits[i:i + m])
                   for i in range(0, len(bits), m))


class TestHamming(unittest.TestCase):

    def test_condicion_r(self):
        """r siempre debe cumplir m + r + 1 <= 2^r."""
        for m in range(1, 65):
            r = hamming.calcular_r(m)
            self.assertLessEqual(m + r + 1, 1 << r)
            self.assertGreater(m + r + 1, 1 << (r - 1))  # r es el minimo

    def test_hamming_12_8(self):
        """El caso del enunciado: 'A' -> 01000001 -> Hamming(12,8)."""
        self.assertEqual(codificar_bloque_referencia("01000001"),
                         "100010010001")

    def test_sin_errores(self):
        for texto in ["A", "Hola", "Redes CC3067", "x" * 50]:
            bits = "".join(format(ord(c), "08b") for c in texto)
            trama = codificar(bits, 8)
            estado, datos, _ = hamming.verificar(trama, 8)
            self.assertEqual(estado, "sin_errores")
            self.assertEqual(presentacion.decodificar_mensaje(datos), texto)

    def test_un_error_se_corrige(self):
        """Un unico error por bloque SIEMPRE debe corregirse."""
        texto = "Hola mundo"
        bits = "".join(format(ord(c), "08b") for c in texto)
        trama = codificar(bits, 8)
        for pos in range(len(trama)):
            corrupta = list(trama)
            corrupta[pos] = "1" if corrupta[pos] == "0" else "0"
            estado, datos, _ = hamming.verificar("".join(corrupta), 8)
            self.assertEqual(estado, "corregido", f"fallo en la posicion {pos}")
            self.assertEqual(presentacion.decodificar_mensaje(datos), texto)

    def test_dos_errores_no_se_corrigen_bien(self):
        """
        Con 2 errores en el mismo bloque, Hamming NO puede corregir.
        Puede detectarlo (sindrome fuera de rango) o "corregir" mal.
        Lo que nunca debe pasar es reportar 'sin_errores'.
        """
        random.seed(42)
        bits = "".join(format(ord(c), "08b") for c in "AB")
        trama = codificar(bits, 8)
        n = 12
        for a in range(n):
            for b in range(a + 1, n):
                corrupta = list(trama)
                for pos in (a, b):
                    corrupta[pos] = "1" if corrupta[pos] == "0" else "0"
                estado, datos, _ = hamming.verificar("".join(corrupta), 8)
                self.assertNotEqual(estado, "sin_errores")

    def test_bloques_configurables(self):
        """Debe funcionar con cualquier m que cumpla la condicion."""
        texto = "Prueba"
        bits = "".join(format(ord(c), "08b") for c in texto)
        for m in [4, 8, 11, 16]:
            trama = codificar(bits, m)
            estado, datos, _ = hamming.verificar(trama, m)
            self.assertEqual(estado, "sin_errores")
            self.assertEqual(presentacion.decodificar_mensaje(datos), texto)


if __name__ == "__main__":
    unittest.main()
