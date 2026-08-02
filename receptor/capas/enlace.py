"""
CAPA DE ENLACE (lado receptor)
Servicios: verificar_integridad, corregir_mensaje

Recibe la trama del medio, recalcula la informacion de integridad, la compara
contra la que traia el emisor y decide si hay error, si se puede corregir, o
si la trama debe descartarse.

Algoritmos soportados:
  - "hamming": corrige 1 error por bloque.
  - "crc32"  : detecta errores, no corrige (se descarta la trama completa).
"""

from dataclasses import dataclass, field
from typing import List, Optional

from algoritmos import hamming, crc32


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

    if algoritmo == "crc32":
        ok, datos = crc32.verificar(trama)
        if ok:
            return ResultadoEnlace(
                "sin_errores", datos,
                "CRC-32 recalculado coincide con el recibido: la trama llego integra."
            )
        return ResultadoEnlace(
            "no_corregible", None,
            "CRC-32 recalculado NO coincide con el recibido: se detecto al "
            "menos un error. CRC-32 no corrige, solo detecta; la trama "
            "completa se descarta."
        )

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
