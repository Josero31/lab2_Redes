# Bitácora de pruebas — Fase 1 (Código de Hamming, transmisión manual)

Configuración: `--algoritmo hamming --bloque 8` → **Hamming(12,8)**, 4 bits de
redundancia por cada 8 bits de datos, **overhead 50 %**.

En esta fase la capa de Ruido está en modo paso directo y la trama se traslada
manualmente del emisor al receptor, tal como pide la Guía Resumida.

---

## Mensajes usados (tres longitudes distintas)

| # | Mensaje | Caracteres | Bits de datos | Bits de trama |
|---|---|---|---|---|
| 1 | `A` | 1 | 8 | 12 |
| 2 | `Hola` | 4 | 32 | 48 |
| 3 | `Redes UVG 2026` | 14 | 112 | 168 |

Salida del emisor para el mensaje 2:

```
$ ./emisor --texto "Hola" --algoritmo hamming --bloque 8 --tasa 0

=================== EMISOR ===================
Mensaje            : Hola
Algoritmo          : hamming
Bits por bloque (m): 8
Tasa de error      : 0
Binario (presentac): 01001000011011110110110001100001
  bits de datos    : 32
Trama (enlace)     : 000110011000110111001111000011001100110111010001
  bits totales     : 48
  overhead         : 16 bits (50%)
----------- TRAMA ENVIADA AL MEDIO -----------
000110011000110111001111000011001100110111010001
```

---

## Escenario 1 — Cero errores

La trama se pega intacta en el receptor.

```
$ echo 000110011000110111001111000011001100110111010001 | python3 main.py --bloque 8

==============================================
                  RECEPTOR
==============================================
[OK] No se detectaron errores.
Mensaje recibido: Hola
==============================================
```

**Resultado:** todos los síndromes dan 0 y el mensaje se recupera íntegro. ✔

---

## Escenario 2 — Un error

Se invierte el bit 5 (`herramientas/flip_bit.py <trama> 5`).

```
Trama alterada: 000100011000110111001111000011001100110111010001
                    ^

==============================================
                  RECEPTOR
==============================================
[CORREGIDO] Se detectaron errores y fueron corregidos.
  Bloque 1: error en la posicion 5 del bloque (posicion 5 de la trama), sindrome = 5. Bit corregido.
Mensaje recibido: Hola
==============================================
```

**Resultado:** el síndrome vale exactamente 5, que es la posición del bit dañado.
Hamming lo corrige y el mensaje llega limpio. ✔

La prueba unitaria `test_un_error_se_corrige` verifica esto de forma exhaustiva:
invierte **cada una** de las 48 posiciones, una a la vez, y comprueba que el mensaje
siempre se recupera.

---

## Escenario 3a — Dos errores, síndrome fuera de rango (se detecta, no se corrige)

Se invierten los bits 1 y 12 del primer bloque.

```
==============================================
                  RECEPTOR
==============================================
[ERROR] Se detectaron errores y NO fue posible corregirlos.
La trama se descarta. No se muestra ningun mensaje.
  Bloque 1: sindrome = 13, fuera de rango (1..12). Hay 2 o mas errores: NO es corregible.
==============================================
```

**Resultado:** el síndrome es 13, que apunta a una posición que no existe en un bloque
de 12 bits. El receptor concluye correctamente que hubo más de un error y descarta la
trama. ✔

Detalle útil para el reporte: el síndrome resultante de dos errores en las posiciones
*a* y *b* es exactamente `a XOR b`. Se detecta como no corregible solo cuando ese XOR
cae fuera del rango 1..n.

---

## Escenario 3b — Dos errores, síndrome dentro de rango (el algoritmo se equivoca)

Se invierten los bits 3 y 5 del primer bloque. Aquí `3 XOR 5 = 6`, que sí es una
posición válida.

```
==============================================
                  RECEPTOR
==============================================
[CORREGIDO] Se detectaron errores y fueron corregidos.
  Bloque 1: error en la posicion 6 del bloque (posicion 6 de la trama), sindrome = 6. Bit corregido.
Mensaje recibido: ¨ola
==============================================
```

**Resultado:** el receptor cree haber corregido un error, pero en realidad **agregó un
tercer bit dañado**. El mensaje sale corrupto (`¨ola` en lugar de `Hola`) y el sistema
lo reporta como exitoso.

Esta es la respuesta directa a la pregunta *"¿es posible engañar al algoritmo?"*:
**sí**. Hamming SEC solo garantiza corrección de un error por bloque; con dos errores
cuyo XOR cae dentro del rango de posiciones, el síndrome es indistinguible del de un
error único y la "corrección" empeora la trama.

---

## Resumen

| Escenario | Estado reportado | Mensaje entregado | ¿Correcto? |
|---|---|---|---|
| 0 errores | sin errores | `Hola` | Sí |
| 1 error | corregido | `Hola` | Sí |
| 2 errores (XOR fuera de rango) | no corregible, se descarta | — | Sí |
| 2 errores (XOR dentro de rango) | corregido | `¨ola` | **No** |

## Pruebas unitarias

```
$ cd receptor && python3 -m unittest discover -s pruebas -v

test_bloques_configurables ... ok
test_condicion_r ... ok
test_dos_errores_no_se_corrigen_bien ... ok
test_hamming_12_8 ... ok
test_sin_errores ... ok
test_un_error_se_corrige ... ok

Ran 6 tests in 0.021s
OK
```

## Pendiente para la Fase 2

Repetir estos mismos cuatro escenarios con CRC-32 y comparar. Se espera que CRC-32
detecte los cuatro casos sin equivocarse (nunca "corrige" mal, porque no corrige) pero
con solo 32 bits de overhead fijo en vez de 50 % proporcional — ese contraste es el
núcleo de la discusión del reporte.
