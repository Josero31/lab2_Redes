"""
CAPA DE ENLACE (lado receptor)
Servicios: verificar_integridad, corregir_mensaje

Recibe la trama del medio, recalcula la informacion de integridad, la compara
contra la que traia el emisor y decide si hay error, si se puede corregir, o
si la trama debe descartarse.

>>> PERSONA 2: para agregar CRC-32 basta con:
      1. crear receptor/algoritmos/crc32.py con verificar(trama)
      2. agregar la rama "crc32" en verificar_integridad()
    No es necesario tocar ninguna otra capa.
"""

from dataclasses import dataclass, field
from typing import List, Optional

from algoritmos import hamming


@dataclass
class ResultadoEnlace:
    estado: str                        # sin_errores | corregido | no_corregible
    bits: Optional[str] = None         # bits de datos limpios (None si descarta)
    detalles: str = ""                 # diagnostico para la capa de aplicacion
    posiciones: List[int] = field(default_factory=list)


def verificar_integridad(trama: str, algoritmo: str,
                         tam_bloque: int = 8) -> ResultadoEnlace:
    """Verifica la trama con el algoritmo indicado."""
    if algoritmo == "hamming":
        estado, datos, bloques = hamming.verificar(trama, tam_bloque)
        return corregir_mensaje(estado, datos, bloques, tam_bloque)

    # >>> PERSONA 2:
    # if algoritmo == "crc32":
    #     ok, datos = crc32.verificar(trama)
    #     return ResultadoEnlace("sin_errores" if ok else "no_corregible",
    #                            datos if ok else None,
    #                            "CRC coincide" if ok else "CRC no coincide")

    raise ValueError(f"Algoritmo no soportado todavia: {algoritmo}")


def corregir_mensaje(estado: str, datos: str, bloques,
                     tam_bloque: int) -> ResultadoEnlace:
    """
    Servicio corregir_mensaje: arma el resultado final a partir del analisis
    por bloques. Hamming ya corrigio el bit dentro de cada bloque; aqui se
    consolida el diagnostico y se decide si la trama sube o se descarta.
    """
    n = tam_bloque + hamming.calcular_r(tam_bloque)
    lineas = []
    posiciones = []

    for idx, b in enumerate(bloques):
        inicio = idx * n
        if b.estado == "corregido":
            global_pos = inicio + b.posicion
            posiciones.append(global_pos)
            lineas.append(
                f"  Bloque {idx + 1}: error en la posicion {b.posicion} "
                f"del bloque (posicion {global_pos} de la trama), "
                f"sindrome = {b.sindrome}. Bit corregido."
            )
        elif b.estado == "no_corregible":
            lineas.append(
                f"  Bloque {idx + 1}: sindrome = {b.sindrome}, fuera de rango "
                f"(1..{n}). Hay 2 o mas errores: NO es corregible."
            )

    detalles = "\n".join(lineas)

    if estado == "no_corregible":
        return ResultadoEnlace("no_corregible", None, detalles, posiciones)
    return ResultadoEnlace(estado, datos, detalles, posiciones)
