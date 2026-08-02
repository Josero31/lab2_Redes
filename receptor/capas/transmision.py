"""
CAPA DE TRANSMISION (lado receptor)
Servicios: iniciar_servidor, recibir_informacion

El receptor abre un socket TCP servidor y SIEMPRE esta escuchando: se hace
bind + listen una sola vez (iniciar_servidor) y luego se puede llamar
recibir_informacion() tantas veces como tramas se quieran recibir, una
conexion a la vez (accept -> recv hasta '\n' -> parsear JSON).

Formato de trama (docs/PROTOCOLO.md): una linea JSON terminada en '\n'

    {"algoritmo": "hamming", "bloque": 8, "trama": "0001...", "tasa": 0.01}

El delimitador '\n' resuelve el problema de que recv() no garantiza que el
mensaje completo llegue de una sola vez: se sigue leyendo hasta encontrarlo.
"""

import json
import socket


def iniciar_servidor(host: str = "127.0.0.1", puerto: int = 5000) -> socket.socket:
    """Crea, enlaza y pone a escuchar el socket servidor. Se llama UNA vez."""
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((host, puerto))
    servidor.listen(5)
    return servidor


def recibir_informacion(servidor: socket.socket) -> dict:
    """
    Acepta UNA conexion, lee hasta el '\n' y devuelve el mensaje ya
    parseado del protocolo JSON.

    :param servidor: socket devuelto por iniciar_servidor()
    :return: dict con las claves "algoritmo", "bloque", "trama", "tasa"
    """
    conexion, _direccion = servidor.accept()
    try:
        buffer = b""
        while b"\n" not in buffer:
            fragmento = conexion.recv(4096)
            if not fragmento:
                break
            buffer += fragmento
    finally:
        conexion.close()

    if not buffer:
        raise ValueError("El emisor se conecto pero no envio ninguna trama.")

    linea = buffer.split(b"\n", 1)[0].decode("utf-8")
    try:
        mensaje = json.loads(linea)
    except json.JSONDecodeError as e:
        raise ValueError(f"La trama recibida no es JSON valido: {e}") from e

    trama = mensaje.get("trama", "")
    if not trama or any(c not in "01" for c in trama):
        raise ValueError("El campo 'trama' debe contener unicamente 0 y 1.")

    return mensaje
