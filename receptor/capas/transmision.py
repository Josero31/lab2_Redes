"""
CAPA DE TRANSMISION (lado receptor)
Servicio: recibir_informacion

>>> PERSONA 2 - ESTE ARCHIVO ES TUYO.
En la Fase 1 "recibir" significa leer la trama que el usuario pega por
teclado (o por tuberia), tal como lo pide la Guia Resumida.

Lo que falta implementar:
  - socket.socket(AF_INET, SOCK_STREAM), bind(host, puerto), listen()
  - Bucle infinito: el receptor SIEMPRE debe estar escuchando.
  - accept() -> recv() -> pasar la trama a la capa de enlace.
La firma ya recibe host y puerto para no tener que cambiar main.py.
"""

import sys


def recibir_informacion(host: str = "127.0.0.1", puerto: int = 5000) -> str:
    """Obtiene una trama binaria del medio. Devuelve una cadena de '0'/'1'."""
    # ------------------------------------------------------------------
    # FASE 1: recepcion manual por stdin.
    # >>> PERSONA 2: reemplazar por un socket TCP servidor.
    # ------------------------------------------------------------------
    del host, puerto  # sin usar en la Fase 1

    if not sys.stdin.isatty():          # viene por tuberia
        trama = sys.stdin.read()
    else:
        trama = input("Pegue la trama recibida: ")

    # Se limpian espacios y saltos de linea que se cuelan al copiar y pegar.
    trama = "".join(trama.split())

    if not trama or any(c not in "01" for c in trama):
        raise ValueError("La trama debe contener unicamente 0 y 1.")
    return trama
