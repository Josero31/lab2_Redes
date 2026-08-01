#!/usr/bin/env python3
"""
RECEPTOR - Laboratorio 2 (CC3067 Redes)
Lenguaje: Python  (el emisor esta en C++, como exige el enunciado)

Flujo por capas (de abajo hacia arriba):
  TRANSMISION -> recibir_informacion  (stdin en la Fase 1, sockets en la Fase 2)
  ENLACE      -> verificar_integridad + corregir_mensaje
  PRESENTACION-> decodificar_mensaje  (binario -> ASCII)
  APLICACION  -> mostrar_mensaje

Uso:
  python3 main.py                              # pide la trama por teclado
  python3 main.py --algoritmo hamming --bloque 8
  ../emisor/emisor --texto "Hola" --solo-trama | python3 main.py
"""

import argparse
import sys

from capas import aplicacion, enlace, presentacion, transmision


def parsear_argumentos():
    p = argparse.ArgumentParser(description="Receptor del Laboratorio 2")
    p.add_argument("--algoritmo", default="hamming",
                   choices=["hamming", "crc32"],
                   help="algoritmo de integridad usado por el emisor")
    p.add_argument("--bloque", type=int, default=8,
                   help="bits de datos por bloque (Hamming). Debe coincidir "
                        "con el emisor")
    p.add_argument("--host", default="127.0.0.1",
                   help="host de escucha (Fase 2, sockets)")
    p.add_argument("--puerto", type=int, default=5000,
                   help="puerto de escucha (Fase 2, sockets)")
    p.add_argument("--verboso", action="store_true",
                   help="muestra el detalle de cada capa")
    return p.parse_args()


def main():
    args = parsear_argumentos()

    try:
        # ---------- CAPA DE TRANSMISION ----------
        trama = transmision.recibir_informacion(args.host, args.puerto)

        if args.verboso:
            print(f"[TRANSMISION] trama recibida ({len(trama)} bits): {trama}")

        # ---------- CAPA DE ENLACE ----------
        resultado = enlace.verificar_integridad(trama, args.algoritmo,
                                                args.bloque)

        if args.verboso:
            print(f"[ENLACE] estado: {resultado.estado}")
            if resultado.bits:
                print(f"[ENLACE] bits de datos: {resultado.bits}")

        # ---------- CAPA DE PRESENTACION ----------
        if resultado.estado == "no_corregible":
            # Se avisa a la capa de aplicacion: no se decodifica nada.
            mensaje = None
        else:
            mensaje = presentacion.decodificar_mensaje(resultado.bits)

        # ---------- CAPA DE APLICACION ----------
        aplicacion.mostrar_mensaje(mensaje, resultado.estado,
                                   resultado.detalles)

    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
