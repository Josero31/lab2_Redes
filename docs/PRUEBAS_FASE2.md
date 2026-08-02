# Bitácora de pruebas — Fase 2 (sockets reales, Hamming + CRC-32)

A diferencia de la Fase 1 (trama copiada a mano), aquí la trama viaja por un
socket TCP real: el receptor (`python3 main.py --continuo --verboso`) queda
escuchando en `127.0.0.1:5000` y el emisor (`./emisor --texto ...`) se
conecta, arma la línea JSON del protocolo (`docs/PROTOCOLO.md`) y la envía.

Todas las transcripciones de esta bitácora son salida real de los programas,
capturada corriendo exactamente los comandos que se muestran — no están
inventadas. Como este agente no tiene una pantalla que fotografiar, aquí se
documenta la transcripción de texto completa; para el entregable con
**capturas de pantalla** basta con correr la secuencia de la sección
["Cómo reproducir esto"](#cómo-reproducir-esto-y-tomar-las-capturas) en dos
terminales y capturar cada bloque `EMISOR` / `RECEPTOR`.

Mensaje base: `Hola` → binario `01001000011011110110110001100001` (32 bits).

---

## Cómo reproducir esto (y tomar las capturas)

**Terminal 1 — receptor, se queda escuchando:**

```bash
cd receptor
python3 main.py --continuo --verboso
```

**Terminal 2 — emisor, una corrida por escenario:**

```bash
cd emisor
./emisor --texto "Hola" --algoritmo hamming --bloque 8 --tasa 0
./emisor --texto "Hola" --algoritmo hamming --bloque 8 --tasa 0 --forzar-errores "5"
./emisor --texto "Hola" --algoritmo hamming --bloque 8 --tasa 0 --forzar-errores "1,12"
./emisor --texto "Hola" --algoritmo hamming --bloque 8 --tasa 0 --forzar-errores "3,5"
./emisor --texto "Hola" --algoritmo crc32   --tasa 0
./emisor --texto "Hola" --algoritmo crc32   --tasa 0 --forzar-errores "5"
./emisor --texto "Hola" --algoritmo crc32   --tasa 0 --forzar-errores "3,5"
./emisor --texto "Hola" --algoritmo crc32   --tasa 0 --forzar-errores "3,5,40"
```

`--forzar-errores` invierte bits en posiciones exactas de la trama (1-indexado,
igual convención que Hamming) **después** de la capa de ruido: existe para
poder reproducir un escenario determinista aunque la trama ya viaje por
socket y no se pueda alterar "a mano" como en la Fase 1
(ver `herramientas/flip_bit.py`, que hacía ese trabajo en la Fase 1). El
ruido probabilístico real (`--tasa 0.08`, por ejemplo) se usa aparte, para
las gráficas de tasa de error (`docs/graficas/`).

---

## HAMMING(12,8) — 4 escenarios

### Escenario 1 — 0 errores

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
Destino            : 127.0.0.1:5000
----------- ENVIANDO TRAMA POR SOCKET -----------
Trama enviada correctamente.
```

```
[RECEPTOR] (verboso)
[TRANSMISION] trama recibida (48 bits): 000110011000110111001111000011001100110111010001
[TRANSMISION] algoritmo=hamming bloque=8 tasa=0
[ENLACE] estado: sin_errores
==============================================
                  RECEPTOR
==============================================
[OK] No se detectaron errores.
Mensaje recibido: Hola
==============================================
```

**Resultado:** ✔ mensaje íntegro, tal como en la Fase 1.

---

### Escenario 2 — 1 error (bit 5)

```
$ ./emisor --texto "Hola" --algoritmo hamming --bloque 8 --tasa 0 --forzar-errores "5"

Trama (enlace)     : 000110011000110111001111000011001100110111010001
Trama con ruido    : 000100011000110111001111000011001100110111010001
                        ^
```

```
[RECEPTOR]
[ENLACE] estado: corregido
==============================================
[CORREGIDO] Se detectaron errores y fueron corregidos.
  Bloque 1: error en la posicion 5 del bloque (posicion 5 de la trama), sindrome = 5. Bit corregido.
Mensaje recibido: Hola
==============================================
```

**Resultado:** ✔ el síndrome vale exactamente 5 y Hamming corrige el bit;
mensaje recuperado íntegro. Idéntico al resultado manual de la Fase 1, ahora
viajando por un socket real.

---

### Escenario 3a — 2 errores, síndrome fuera de rango (bits 1 y 12)

```
$ ./emisor --texto "Hola" --algoritmo hamming --bloque 8 --tasa 0 --forzar-errores "1,12"

Trama con ruido    : 100110011001110111001111000011001100110111010001
```

```
[RECEPTOR]
[ENLACE] estado: no_corregible
==============================================
[ERROR] Se detectaron errores y NO fue posible corregirlos.
La trama se descarta. No se muestra ningun mensaje.
  Bloque 1: sindrome = 13, fuera de rango (1..12). Hay 2 o mas errores: NO es corregible.
==============================================
```

**Resultado:** ✔ `1 XOR 12 = 13`, fuera del rango 1..12: el receptor detecta
correctamente que hay ≥2 errores y descarta la trama.

---

### Escenario 3b — 2 errores, síndrome dentro de rango → el algoritmo se equivoca (bits 3 y 5)

```
$ ./emisor --texto "Hola" --algoritmo hamming --bloque 8 --tasa 0 --forzar-errores "3,5"

Trama con ruido    : 001100011000110111001111000011001100110111010001
```

```
[RECEPTOR]
[ENLACE] estado: corregido
==============================================
[CORREGIDO] Se detectaron errores y fueron corregidos.
  Bloque 1: error en la posicion 6 del bloque (posicion 6 de la trama), sindrome = 6. Bit corregido.
Mensaje recibido: ¨ola
==============================================
```

**Resultado:** ❌ (esperado). `3 XOR 5 = 6`, una posición válida: el receptor
"corrige" el bit 6 —que estaba bien— e introduce un tercer error. El sistema
reporta `[CORREGIDO]` con total confianza y entrega `¨ola` en vez de `Hola`.
Esta es la respuesta empírica a *"¿se puede engañar al algoritmo?"* para
Hamming: **sí, de forma silenciosa**. Ver `docs/REPORTE.md` para el análisis
completo.

---

## CRC-32 — 4 escenarios

Mismo mensaje `Hola`. CRC-32 no divide en bloques: concatena 32 bits de CRC
al final de los 32 bits de datos → trama de 64 bits, overhead fijo de 32
bits (100% para este mensaje tan corto; el overhead cae rápido al crecer el
mensaje, ver gráfica de overhead).

### Escenario 1 — 0 errores

```
$ ./emisor --texto "Hola" --algoritmo crc32 --tasa 0

Trama (enlace)     : 0100100001101111011011000110000111001111100100100101011010110110
  bits totales     : 64
  overhead         : 32 bits (100%)
```

```
[ENLACE] estado: sin_errores
[OK] No se detectaron errores.
Mensaje recibido: Hola
```

**Resultado:** ✔ CRC recalculado coincide, mensaje íntegro.

---

### Escenario 2 — 1 error (bit 5)

```
$ ./emisor --texto "Hola" --algoritmo crc32 --tasa 0 --forzar-errores "5"

Trama con ruido    : 0100000001101111011011000110000111001111100100100101011010110110
```

```
[ENLACE] estado: no_corregible
[ERROR] Se detectaron errores y NO fue posible corregirlos.
La trama se descarta. No se muestra ningun mensaje.
CRC-32 recalculado NO coincide con el recibido: se detecto al menos un
error. CRC-32 no corrige, solo detecta; la trama completa se descarta.
```

**Resultado:** ✔ detectado. A diferencia de Hamming, CRC-32 nunca intenta
adivinar qué bit falló: ante cualquier discrepancia descarta toda la trama.

---

### Escenario 3 — 2 errores (bits 3 y 5, los mismos que "engañaron" a Hamming)

```
$ ./emisor --texto "Hola" --algoritmo crc32 --tasa 0 --forzar-errores "3,5"

Trama con ruido    : 0110000001101111011011000110000111001111100100100101011010110110
```

```
[ENLACE] estado: no_corregible
[ERROR] Se detectaron errores y NO fue posible corregirlos.
CRC-32 recalculado NO coincide con el recibido...
```

**Resultado:** ✔ detectado. Los mismos dos bits que hicieron que Hamming
"corrigiera" mal y entregara `¨ola`, aquí simplemente se detectan y la trama
se descarta — ningún dato corrupto llega a la capa de aplicación.

---

### Escenario 3+ — 3 errores (bits 3, 5 y 40)

```
$ ./emisor --texto "Hola" --algoritmo crc32 --tasa 0 --forzar-errores "3,5,40"

Trama con ruido    : 0110000001101111011011000110000111001110100100100101011010110110
```

```
[ENLACE] estado: no_corregible
[ERROR] Se detectaron errores y NO fue posible corregirlos.
```

**Resultado:** ✔ detectado también con 3 bits alterados.

---

## Bonus — ruido probabilístico real (no determinista) sobre un mensaje más largo

```
$ ./emisor --texto "Redes UVG 2026" --algoritmo hamming --bloque 8 --tasa 0.08

Trama (enlace)     : 100010110010100111000101100011010100100111000101110011100011010101000000000110100101110010100110000010010111010101000000010001110010100001100000010001110010000001100110
  bits totales     : 168
Trama con ruido    : 100010110010100111000101100011010100100111000101110011100011010110000001000110100101110010100110000010010111010101000000010001110010100001100000010011110010000001101110
```

```
[ENLACE] estado: no_corregible
  Bloque 6: sindrome = 15, fuera de rango (1..12). Hay 2 o mas errores: NO es corregible.
  Bloque 13: error en la posicion 5 del bloque (posicion 149 de la trama), sindrome = 5. Bit corregido.
  Bloque 14: error en la posicion 9 del bloque (posicion 165 de la trama), sindrome = 9. Bit corregido.
```

**Resultado:** con 14 bloques expuestos a una tasa de 8% por bit, es normal
que algún bloque reciba 2 errores; el receptor detecta ese bloque como no
corregible (síndrome 15 fuera de rango) y descarta la trama completa, aunque
otros dos bloques sí tenían exactamente 1 error y se corrigieron bien. Este
tipo de corrida (con semilla distinta cada vez, ver nota técnica abajo) es la
base de la simulación Monte Carlo de `docs/graficas/`.

> **Nota técnica:** `std::random_device` está roto en el compilador MinGW
> instalado en este equipo (siempre devuelve el mismo valor — bug conocido
> de MinGW.org, no de C++ ni de este proyecto). La capa de Ruido siembra el
> generador con el reloj de alta resolución en su lugar
> (`emisor/src/ruido.cpp`), que sí cambia en cada ejecución.

---

## Resumen comparativo

| Escenario | Hamming(12,8) | CRC-32 |
|---|---|---|
| 0 errores | sin_errores, `Hola` | sin_errores, `Hola` |
| 1 error | corregido, `Hola` | detectado, se descarta |
| 2 errores (síndrome fuera de rango / cualquier caso) | no_corregible, se descarta | detectado, se descarta |
| 2 errores (síndrome dentro de rango: bits 3,5) | **corregido mal → `¨ola`** | detectado, se descarta |
| 3 errores | (no aplica a la prueba de bloque único) | detectado, se descarta |
| overhead (mensaje "Hola", 32 bits de datos) | 16 bits (50%) | 32 bits (100%) |

La fila marcada es el hallazgo central del laboratorio: **Hamming puede
"corregir" con confianza total un mensaje que en realidad quedó peor**,
mientras que CRC-32, al no intentar corregir nada, nunca entrega datos
corruptos sin avisar. El costo de esa garantía se discute en
`docs/REPORTE.md` (overhead fijo vs. proporcional, y falta de corrección).
