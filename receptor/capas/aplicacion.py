"""
CAPA DE APLICACION (lado receptor)
Servicio: mostrar_mensaje
"""

SEPARADOR = "=" * 46


def mostrar_mensaje(mensaje, estado, detalles=None):
    """
    Muestra el resultado al usuario final.

    :param mensaje: texto decodificado, o None si no se pudo decodificar
    :param estado: "sin_errores" | "corregido" | "no_corregible"
    :param detalles: texto libre con informacion de diagnostico
    """
    print("\n" + SEPARADOR)
    print("                  RECEPTOR")
    print(SEPARADOR)

    if estado == "sin_errores":
        print("[OK] No se detectaron errores.")
        print(f"Mensaje recibido: {mensaje}")
    elif estado == "corregido":
        print("[CORREGIDO] Se detectaron errores y fueron corregidos.")
        if detalles:
            print(detalles)
        print(f"Mensaje recibido: {mensaje}")
    else:
        print("[ERROR] Se detectaron errores y NO fue posible corregirlos.")
        print("La trama se descarta. No se muestra ningun mensaje.")
        if detalles:
            print(detalles)

    print(SEPARADOR)
