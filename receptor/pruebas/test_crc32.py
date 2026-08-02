"""
Pruebas unitarias del algoritmo CRC-32 (lado receptor).
Ejecutar desde la carpeta receptor/:
    python3 -m unittest discover -s pruebas -v
"""

import os
import sys
import unittest
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from algoritmos import crc32              # noqa: E402
from capas import presentacion            # noqa: E402


def codificar(texto: str) -> str:
    """Espejo de enlace::calcular_integridad(bits, "crc32", _) en C++:
    concatena el CRC-32 al final de los bits de datos."""
    bits = "".join(format(ord(c), "08b") for c in texto)
    return bits + crc32.calcular(bits)


class TestCRC32(unittest.TestCase):

    def test_calcular_coincide_con_zlib(self):
        """El CRC-32 propio debe coincidir con el de la libreria estandar
        (que es, a su vez, el mismo algoritmo que implementa el emisor en
        C++ a mano: mismo polinomio, mismo init, mismo XOR final)."""
        for texto in ["A", "Hola", "Redes CC3067", "x" * 50]:
            bits = "".join(format(ord(c), "08b") for c in texto)
            esperado = format(zlib.crc32(texto.encode("ascii")) & 0xFFFFFFFF,
                              "032b")
            self.assertEqual(crc32.calcular(bits), esperado)

    def test_requiere_multiplo_de_8(self):
        with self.assertRaises(ValueError):
            crc32.calcular("101")

    def test_sin_errores(self):
        for texto in ["A", "Hola", "Redes CC3067", "x" * 50]:
            trama = codificar(texto)
            ok, datos = crc32.verificar(trama)
            self.assertTrue(ok)
            self.assertEqual(presentacion.decodificar_mensaje(datos), texto)

    def test_un_error_se_detecta_siempre(self):
        """CRC-32 no corrige, pero SIEMPRE debe detectar un error de 1 bit
        (propiedad garantizada del codigo: distancia minima >= 2)."""
        texto = "Hola mundo"
        trama = codificar(texto)
        for pos in range(len(trama)):
            corrupta = list(trama)
            corrupta[pos] = "1" if corrupta[pos] == "0" else "0"
            ok, _ = crc32.verificar("".join(corrupta))
            self.assertFalse(ok, f"fallo en la posicion {pos}: no detecto el error")

    def test_dos_errores_casi_siempre_se_detectan(self):
        """Con 2 bits invertidos (fuerza bruta sobre TODAS las combinaciones
        de un mensaje corto), CRC-32 debe detectarlos en la enorme mayoria
        de los casos (para mensajes de esta longitud, en todos). A
        diferencia de Hamming, CRC-32 nunca "corrige" mal: si un error se
        le escapa, simplemente no lo reporta (no hay riesgo de entregar un
        mensaje corrupto etiquetado como correcto por una "correccion"
        equivocada, porque CRC-32 no corrige nada)."""
        texto = "AB"
        trama = codificar(texto)
        n = len(trama)
        no_detectados = 0
        for a in range(n):
            for b in range(a + 1, n):
                corrupta = list(trama)
                for pos in (a, b):
                    corrupta[pos] = "1" if corrupta[pos] == "0" else "0"
                ok, _ = crc32.verificar("".join(corrupta))
                if ok:
                    no_detectados += 1
        total = n * (n - 1) // 2
        # CRC-32 garantiza deteccion de TODOS los errores de 2 bits para
        # tramas mucho mas largas que esta (su distancia minima es alta
        # para mensajes cortos); se documenta el resultado exacto en el
        # reporte (docs/REPORTE.md).
        self.assertEqual(no_detectados, 0,
                         f"{no_detectados}/{total} pares de 2 bits no detectados")


if __name__ == "__main__":
    unittest.main()
