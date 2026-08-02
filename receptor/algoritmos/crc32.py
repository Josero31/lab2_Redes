"""
ALGORITMO DE DETECCION DE ERRORES: CRC-32 (polinomio IEEE 802.3) - lado receptor.

Debe coincidir bit a bit con el CRC-32 que calcula el emisor en C++
(emisor/src/crc32.cpp): mismo polinomio 0xEDB88320, mismo valor inicial
0xFFFFFFFF y mismo XOR final. Es el mismo CRC-32 que usa zlib, asi que aqui
se reutiliza la libreria estandar en vez de reimplementar el algoritmo bit a
bit por segunda vez; esto tambien sirve como verificacion cruzada de la
implementacion manual del emisor.

A diferencia de Hamming, CRC-32 NO corrige: si el CRC no coincide, la trama
completa se descarta (no hay forma de saber que bit(s) se corrompieron).
"""

import zlib

TAM_CRC = 32


def calcular(bits: str) -> str:
    """Calcula el CRC-32 de una cadena de bits ('0'/'1'), multiplo de 8.

    Devuelve el resultado como una cadena de 32 caracteres '0'/'1'.
    """
    if not bits or len(bits) % 8 != 0:
        raise ValueError("CRC-32 requiere una cantidad de bits multiplo de 8")
    datos = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))
    crc = zlib.crc32(datos) & 0xFFFFFFFF
    return format(crc, "032b")


def verificar(trama: str):
    """
    Verifica una trama que trae el CRC-32 concatenado en los ultimos 32 bits.

    :param trama: cadena de '0'/'1' recibida del medio
    :return: (ok, bits_datos) -- ok=True si el CRC recalculado coincide con
             el recibido; bits_datos son los bits de datos (sin el CRC).
    """
    if len(trama) <= TAM_CRC:
        raise ValueError(
            f"La trama tiene {len(trama)} bits y es demasiado corta para "
            f"contener datos + un CRC-32 de {TAM_CRC} bits."
        )

    datos = trama[:-TAM_CRC]
    crc_recibido = trama[-TAM_CRC:]
    crc_calculado = calcular(datos)

    return crc_calculado == crc_recibido, datos
