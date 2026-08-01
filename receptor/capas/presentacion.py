"""
CAPA DE PRESENTACION (lado receptor)
Servicio: decodificar_mensaje

Convierte la cadena binaria ASCII de vuelta a texto. Si la capa de enlace
reporto un error no corregible, NO se decodifica: se avisa a la capa de
aplicacion.
"""


def decodificar_mensaje(bits: str) -> str:
    """
    Convierte bits ('0'/'1') a texto ASCII, 8 bits por caracter.

    Los bits sobrantes que no completan un byte son padding agregado por la
    capa de enlace del emisor y se descartan. Tambien se recortan los NUL
    finales que pueda haber dejado el padding.
    """
    utiles = len(bits) - (len(bits) % 8)
    texto = "".join(
        chr(int(bits[i:i + 8], 2)) for i in range(0, utiles, 8)
    )
    return texto.rstrip("\x00")
