"""
ALGORITMO DE CORRECCION DE ERRORES: Codigo de Hamming (SEC) - lado receptor.

Debe usar EXACTAMENTE las mismas convenciones que el emisor en C++:
  - Posiciones numeradas desde 1.
  - Posiciones potencia de 2 (1, 2, 4, 8, ...) son bits de paridad.
  - Paridad PAR.
  - El mensaje viene dividido en bloques de n = m + r bits.

Resultado de la verificacion por bloque:
  sindrome == 0            -> no se detectaron errores
  1 <= sindrome <= n       -> hay un error en esa posicion: se corrige
  sindrome > n             -> se detecto error pero NO es corregible
                              (sindrome apunta fuera de la trama: hubo
                              2 o mas errores)
"""

from dataclasses import dataclass


def calcular_r(m: int) -> int:
    """Menor r tal que m + r + 1 <= 2^r."""
    r = 0
    while (m + r + 1) > (1 << r):
        r += 1
    return r


def es_potencia_de_dos(x: int) -> bool:
    return x > 0 and (x & (x - 1)) == 0


@dataclass
class ResultadoBloque:
    estado: str        # "sin_errores" | "corregido" | "no_corregible"
    datos: str         # bits de datos extraidos (puede venir corrupto)
    sindrome: int      # valor del sindrome calculado
    posicion: int      # posicion corregida (1-indexada) o 0 si no aplica


def verificar_bloque(bloque: str) -> ResultadoBloque:
    """Verifica y, de ser posible, corrige UN bloque de n bits."""
    n = len(bloque)
    bits = [0] + [int(b) for b in bloque]   # bits[0] no se usa

    # 1) Calcular el sindrome: por cada posicion de paridad 2^p se hace el XOR
    #    de TODAS las posiciones que tienen ese bit encendido (incluido el
    #    propio bit de paridad). Con paridad par, el resultado debe ser 0.
    sindrome = 0
    p = 0
    while (1 << p) <= n:
        pos = 1 << p
        paridad = 0
        for i in range(1, n + 1):
            if i & pos:
                paridad ^= bits[i]
        if paridad:
            sindrome += pos
        p += 1

    # 2) Interpretar el sindrome
    if sindrome == 0:
        estado, posicion = "sin_errores", 0
    elif sindrome <= n:
        bits[sindrome] ^= 1              # se corrige el bit invertido
        estado, posicion = "corregido", sindrome
    else:
        estado, posicion = "no_corregible", 0

    # 3) Extraer los bits de datos (posiciones que no son potencia de 2)
    datos = "".join(str(bits[i]) for i in range(1, n + 1)
                    if not es_potencia_de_dos(i))

    return ResultadoBloque(estado, datos, sindrome, posicion)


def verificar(trama: str, tam_bloque: int):
    """
    Verifica una trama completa dividiendola en bloques de n bits.

    :param trama: cadena de '0'/'1' recibida del medio
    :param tam_bloque: m, bits de DATOS por bloque (debe coincidir con el emisor)
    :return: (estado_global, bits_datos, lista_de_ResultadoBloque)
    """
    m = tam_bloque
    r = calcular_r(m)
    n = m + r

    if len(trama) % n != 0:
        raise ValueError(
            f"La trama tiene {len(trama)} bits y no es multiplo del bloque "
            f"Hamming({n},{m}). Revise el tamano de bloque o la trama pegada."
        )

    resultados = []
    datos = ""
    for i in range(0, len(trama), n):
        res = verificar_bloque(trama[i:i + n])
        resultados.append(res)
        datos += res.datos

    if any(x.estado == "no_corregible" for x in resultados):
        estado_global = "no_corregible"
    elif any(x.estado == "corregido" for x in resultados):
        estado_global = "corregido"
    else:
        estado_global = "sin_errores"

    return estado_global, datos, resultados
