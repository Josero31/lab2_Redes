#!/usr/bin/env python3
"""
Utilidad de PRUEBA MANUAL (no es la capa de ruido).

Invierte bits especificos de una trama para reproducir los escenarios que
pide la Guia Resumida: 1 error, 2 o mas errores.

Uso:
    python3 flip_bit.py 100010010001 5
    python3 flip_bit.py 100010010001 3 7 11
    ./emisor --texto Hola --solo-trama | python3 flip_bit.py - 5

Las posiciones se cuentan desde 1, igual que en el codigo de Hamming.
"""

import sys


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    trama = sys.argv[1]
    if trama == "-":
        trama = "".join(sys.stdin.read().split())

    bits = list(trama)
    for arg in sys.argv[2:]:
        pos = int(arg)
        if not 1 <= pos <= len(bits):
            print(f"Posicion {pos} fuera de rango (1..{len(bits)})",
                  file=sys.stderr)
            sys.exit(1)
        bits[pos - 1] = "1" if bits[pos - 1] == "0" else "0"

    print("".join(bits))


if __name__ == "__main__":
    main()
