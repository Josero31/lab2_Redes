#!/usr/bin/env python3
"""
RECEPTOR - Laboratorio 2 (CC3067 Redes)
Lenguaje: Python  (el emisor esta en C++, como exige el enunciado)

Flujo por capas (de abajo hacia arriba):
  TRANSMISION -> recibir_informacion  (socket TCP servidor)
  ENLACE      -> verificar_integridad + corregir_mensaje
  PRESENTACION-> decodificar_mensaje  (binario -> ASCII)
  APLICACION  -> mostrar_mensaje

El algoritmo y el tamano de bloque se leen del propio mensaje que manda el
emisor (docs/PROTOCOLO.md); --algoritmo/--bloque solo se usan como
respaldo si esos campos no vienen en el JSON.

El receptor SIEMPRE debe estar escuchando: crea el socket una sola vez y
por defecto atiende una trama y termina. Con --continuo se queda
escuchando indefinidamente, procesando una conexion tras otra (Ctrl+C
para salir) -- el modo usado para correr varias pruebas seguidas sin
tener que reiniciar el proceso.

Uso:
  python3 main.py                       # espera UNA trama y termina
  python3 main.py --continuo --verboso  # se queda escuchando
  python3 main.py --puerto 6000
"""

import argparse
import sys

from capas import aplicacion, enlace, presentacion, transmision


def parsear_argumentos():
    p = argparse.ArgumentParser(description="Receptor del Laboratorio 2")
    p.add_argument("--algoritmo", default="hamming",
                   choices=["hamming", "crc32"],
                   help="algoritmo de respaldo si el mensaje no trae 'algoritmo'")
    p.add_argument("--bloque", type=int, default=8,
                   help="bits de datos por bloque de respaldo (Hamming)")
    p.add_argument("--host", default="127.0.0.1",
                   help="host de escucha")
    p.add_argument("--puerto", type=int, default=5000,
                   help="puerto de escucha")
    p.add_argument("--continuo", action="store_true",
                   help="no termina tras la primera trama: sigue escuchando")
    p.add_argument("--verboso", action="store_true",
                   help="muestra el detalle de cada capa")
    return p.parse_args()


def procesar_una_trama(servidor, args):
    # ---------- CAPA DE TRANSMISION ----------
    mensaje = transmision.recibir_informacion(servidor)
    trama = mensaje["trama"]
    algoritmo = mensaje.get("algoritmo") or args.algoritmo
    bloque = mensaje.get("bloque") or args.bloque

    if args.verboso:
        print(f"[TRANSMISION] trama recibida ({len(trama)} bits): {trama}")
        print(f"[TRANSMISION] algoritmo={algoritmo} bloque={bloque} "
              f"tasa={mensaje.get('tasa')}")

    # ---------- CAPA DE ENLACE ----------
    resultado = enlace.verificar_integridad(trama, algoritmo, bloque)

    if args.verboso:
        print(f"[ENLACE] estado: {resultado.estado}")
        if resultado.bits:
            print(f"[ENLACE] bits de datos: {resultado.bits}")

    # ---------- CAPA DE PRESENTACION ----------
    if resultado.estado == "no_corregible":
        # Se avisa a la capa de aplicacion: no se decodifica nada.
        texto = None
    else:
        texto = presentacion.decodificar_mensaje(resultado.bits)

    # ---------- CAPA DE APLICACION ----------
    aplicacion.mostrar_mensaje(texto, resultado.estado, resultado.detalles)


def main():
    args = parsear_argumentos()

    servidor = transmision.iniciar_servidor(args.host, args.puerto)
    print(f"[RECEPTOR] escuchando en {args.host}:{args.puerto} "
          f"(Ctrl+C para salir)", file=sys.stderr)

    try:
        while True:
            try:
                procesar_una_trama(servidor, args)
            except ValueError as e:
                print(f"Error: {e}", file=sys.stderr)
                if not args.continuo:
                    sys.exit(1)
            if not args.continuo:
                break
    except KeyboardInterrupt:
        print("\n[RECEPTOR] interrumpido por el usuario.", file=sys.stderr)
    finally:
        servidor.close()


if __name__ == "__main__":
    main()
