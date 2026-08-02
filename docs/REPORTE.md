# Reporte final — Laboratorio 2 (CC3067 Redes)

**Esquemas de detección y corrección de errores: Hamming vs. CRC-32**

---

## 1. Resumen de la arquitectura

El sistema implementa la arquitectura de capas descrita en el
[README](../README.md): Aplicación → Presentación → Enlace → Ruido →
Transmisión, con el emisor en C++ y el receptor en Python, comunicados por
un socket TCP real (`127.0.0.1:5000` por defecto) usando el protocolo JSON
de [`PROTOCOLO.md`](PROTOCOLO.md).

| Capa | Fase 1 (Persona 1) | Fase 2 (Persona 2) |
|---|---|---|
| Enlace | Hamming(12,8), corrección | + CRC-32, detección |
| Ruido | paso directo | bit-flip probabilístico configurable |
| Transmisión | copiar/pegar la trama a mano | socket TCP real (cliente C++ / servidor Python) |

Las pruebas manuales de la Fase 1 están en
[`PRUEBAS_FASE1.md`](PRUEBAS_FASE1.md); las mismas pruebas repetidas por
socket real, más las de CRC-32, están en
[`PRUEBAS_FASE2.md`](PRUEBAS_FASE2.md). Este documento se enfoca en el
**análisis** de esos resultados y en las gráficas.

---

## 2. Los dos algoritmos

### 2.1 Código de Hamming (12,8) — corrección

- Corrige **un** error por bloque de 12 bits (8 de datos + 4 de paridad).
- Si hay 2 errores en el mismo bloque, el síndrome puede caer:
  - **fuera de rango** (1..12) → se detecta que algo está mal y se descarta
    la trama (correcto), o
  - **dentro de rango** → Hamming "corrige" un bit que en realidad estaba
    bien, empeorando el mensaje **sin darse cuenta**.
- Overhead: **fijo por bloque** (4 bits de cada 12, `r/m` con m=8 → 50%),
  **proporcional al tamaño del mensaje**: un mensaje de 1 byte y uno de 1000
  bytes pagan el mismo 50% de overhead.

### 2.2 CRC-32 — detección

- Polinomio IEEE 802.3 (`0xEDB88320` reflejado), el mismo que usa Ethernet y
  zlib. Implementado a mano en `emisor/src/crc32.cpp` (bit a bit, sin tabla)
  y verificado en el receptor con la librería estándar (`zlib.crc32`) — ver
  `receptor/pruebas/test_crc32.py::test_calcular_coincide_con_zlib`, que
  confirma que ambas implementaciones producen bit a bit el mismo resultado.
- Se concatenan 32 bits de CRC al final del mensaje (no se intercalan como
  en Hamming, y no se divide en bloques).
- **No corrige nada.** Si el CRC recalculado no coincide con el recibido, la
  trama completa se descarta; no hay forma de saber cuál bit falló.
- Overhead: **fijo en bits absolutos** (siempre 32 bits), por lo que el
  overhead relativo **cae** con mensajes más largos.

---

## 3. Pregunta clave: ¿se puede "engañar" al algoritmo?

**Sí para Hamming, prácticamente no para CRC-32 en las condiciones probadas.**
Esta es la conclusión central del laboratorio, y se sostiene con tres tipos de evidencia:

### 3.1 Evidencia puntual (un ejemplo concreto, reproducible)

Con el mensaje `"Hola"` codificado en Hamming(12,8), invertir los bits en las
posiciones 3 y 5 del primer bloque produce un síndrome `3 XOR 5 = 6`, que es
una posición válida dentro del bloque. El receptor reporta con toda
confianza `[CORREGIDO]` y entrega `¨ola` en lugar de `Hola` — un dato
corrupto, marcado como exitoso. Ver el detalle completo en
[`PRUEBAS_FASE1.md`](PRUEBAS_FASE1.md#escenario-3b) (prueba manual) y
[`PRUEBAS_FASE2.md`](PRUEBAS_FASE2.md#escenario-3b--2-errores-síndrome-dentro-de-rango--el-algoritmo-se-equivoca-bits-3-y-5)
(mismo caso, por socket real).

Con **CRC-32**, esos mismos dos bits (posiciones 3 y 5) se detectan sin
problema: la trama se descarta y no se entrega ningún dato corrupto
(ver el mismo archivo, escenario CRC-32 #3).

### 3.2 Evidencia por fuerza bruta (búsqueda exhaustiva)

`receptor/pruebas/test_crc32.py::test_dos_errores_casi_siempre_se_detectan`
prueba **todas** las combinaciones de 2 bits invertidos sobre la trama
CRC-32 de un mensaje corto (`"AB"`, 48 bits de trama → 1128 combinaciones
posibles) y ninguna logra pasar sin ser detectada. Esto no es casualidad:
CRC-32 tiene una distancia mínima de Hamming garantizada para mensajes por
debajo de cierta longitud (miles de bits), lo que asegura detección de
**todos** los errores de 1, 2 y 3 bits, y de todas las ráfagas de hasta 32
bits, dentro de ese rango. El mismo tipo de búsqueda sobre Hamming(12,8)
(`test_hamming.py::test_dos_errores_no_se_corrigen_bien`) confirma que 2
errores **siempre** son detectables o corregibles-mal, nunca pasan como
"sin errores" — pero sí pueden colarse como "corregido" incorrectamente,
que es justamente el problema.

### 3.3 Evidencia estadística (simulación Monte Carlo, ver gráfica §4.3)

Sobre 30 000 pruebas por algoritmo y tasa de error (`herramientas/simulacion.py`),
CRC-32 tuvo **0 casos** de corrupción silenciosa (mensaje incorrecto
entregado como válido) en absolutamente ninguna de las tasas de error
probadas (0% a 20% de bit-flip). Hamming, en cambio, llega a "engañarse" en
hasta ~**50% de los mensajes** en el rango de tasa de error 2–3% (ver
§4.3 y §4.4) — justo la zona donde son comunes exactamente 2 errores por
bloque, el caso patológico de Hamming SEC.

### Conclusión de la pregunta

- Hamming SEC (*Single Error Correction*) solo **garantiza** corregir 1
  error por bloque; con 2 errores, "corregir" es una apuesta que puede
  salir mal, y sale mal con más frecuencia de la que uno esperaría (picos de
  ~50% en la simulación).
- CRC-32 nunca intenta adivinar: o el CRC calza, o no. Eso lo hace
  fundamentalmente más seguro *como detector*, al costo de no poder
  recuperar el mensaje — cualquier error detectado implica descartar toda
  la trama y (en un sistema real) pedir retransmisión.
- CRC-32 **sí** puede, en teoría, ser engañado: como todo CRC es una función
  lineal en GF(2), existen patrones de error que son múltiplos exactos del
  polinomio generador y por lo tanto indetectables. Pero para eso hacen
  falta errores muy específicos y coordinados (no bit-flips
  independientes al azar); en la práctica, con ruido de canal aleatorio,
  la probabilidad es astronómicamente baja (≈ 1/2³² para tramas largas), muy
  por debajo de lo que Hamming falla con errores dobles comunes.

---

## 4. Gráficas

Generadas con `herramientas/simulacion.py` (Monte Carlo en Python, reutiliza
los módulos reales de verificación del receptor — ver el docstring del
script para el detalle metodológico). Los datos crudos están en los `.csv`
junto a cada imagen, en `docs/graficas/`.

### 4.1 Overhead vs. tamaño del mensaje

![Overhead vs tamaño](graficas/overhead_vs_tamano.png)

Hamming con bloque=8 paga siempre 50% de overhead, sin importar qué tan
largo sea el mensaje (línea plana): es un costo *proporcional*. CRC-32 paga
siempre 32 bits *absolutos*, así que su overhead relativo cae en picada con
mensajes más largos, y cruza por debajo de Hamming alrededor de los 8
caracteres (64 bits de datos). **Para mensajes cortos, Hamming es más
barato en proporción; para mensajes largos, CRC-32 es dramáticamente más
barato** — y encima corrige errores. La contrapartida es la fiabilidad de
la corrección (§3).

### 4.2 Overhead de Hamming vs. tamaño de bloque

![Overhead vs bloque](graficas/overhead_vs_bloque.png)

Al crecer `m` (bits de datos por bloque), `r` crece mucho más lento (escala
logarítmica: `r ≈ log2(m)`), así que el overhead `r/m` cae. Con bloques más
grandes Hamming se vuelve más eficiente en overhead — pero cada bloque queda
expuesto a más bits, así que la probabilidad de que un bloque acumule 2+
errores (el caso donde Hamming puede "engañarse", §3) también sube. Es el
mismo trade-off eficiencia/confiabilidad que aparece en la gráfica de
tasa de error (§4.4), solo que aquí el eje es el tamaño de bloque en vez de
la tasa de error del canal.

### 4.3 Desempeño vs. tasa de error del canal

![Desempeño vs tasa](graficas/desempeno_vs_tasa.png)

"Correcto" aquí significa que el mensaje que llegó a la capa de aplicación
es **byte a byte idéntico** al original — no solo que el algoritmo *reportó*
éxito. Con canal casi limpio (tasa ≤ 0.5%), Hamming entrega más mensajes
correctos que CRC-32, porque de hecho corrige los errores de 1 bit en vez de
descartar la trama. Pero la ventaja de Hamming se evapora rápido: para tasa
≥ 5%, ambos algoritmos entregan (casi) 0 mensajes correctos — la diferencia
es *qué hacen con el resto*: CRC-32 los descarta todos (respuesta segura),
Hamming entrega una fracción de ellos corruptos sin avisar (ver §4.4).

### 4.4 ¿Se puede "engañar" al algoritmo? — corrupción silenciosa vs. tasa de error

![Engaño vs tasa](graficas/enganio_vs_tasa.png)

Esta es la gráfica más importante del reporte. El eje Y (escala logarítmica)
mide el porcentaje de mensajes que llegaron corruptos pero fueron
etiquetados como `sin_errores` o `corregido` — es decir, casos donde el
sistema *miente* sobre la integridad del mensaje. CRC-32 se mantiene en
0% en las 30 000 pruebas realizadas, en todas las tasas de error probadas.
Hamming, en cambio, dibuja una curva en forma de campana: sube desde 0%,
alcanza un pico de ~50% alrededor de 2–3% de tasa de error (la zona donde
"exactamente 2 errores por bloque" es el caso más común), y luego *baja* a
tasas de error más altas — no porque mejore, sino porque con 3+ errores por
bloque el síndrome tiene más probabilidad de caer fuera de rango y ser
*detectado* como no corregible en vez de "corregido" mal.

---

## 5. Comparación de los algoritmos (resumen)

| Criterio | Hamming(12,8) | CRC-32 |
|---|---|---|
| Función | Detecta y corrige (1 error/bloque) | Solo detecta |
| Overhead | Proporcional (50% con m=8) | Fijo (32 bits) |
| Overhead en mensajes largos | Se mantiene igual | Tiende a 0% |
| Overhead en mensajes cortos | Competitivo | Muy alto (dominan los 32 bits fijos) |
| Con 1 error | Corrige, entrega correcto | Detecta, descarta |
| Con 2 errores | A veces corrige mal (engaño) | Detecta, descarta (evidencia §3) |
| Corrupción silenciosa observada (Monte Carlo, 30k pruebas/tasa) | Hasta ~50% en cierto rango de tasa | 0% en todas las tasas probadas |
| Requiere retransmisión | No (si corrige bien) | Sí, siempre que detecta error |
| Caso de uso típico | Canales con ruido leve y esporádico, donde retransmitir es costoso (ej. memoria RAM/ECC) | Canales donde retransmitir es barato y la integridad es crítica (ej. Ethernet, ZIP, descargas) |

**Recomendación práctica:** si el canal es razonablemente limpio y
retransmitir es costoso, Hamming (u otro código de corrección) tiene
sentido. Si la prioridad es *nunca* entregar datos corruptos sin avisar —
que es el estándar en redes reales — CRC-32 (o un CRC más fuerte combinado
con retransmisión, como hace TCP/Ethernet) es la opción más segura, incluso
sabiendo que "solo" detecta.

---

## 6. Cómo reproducir todo

```bash
# 1. Compilar el emisor
cd emisor && make

# 2. Pruebas unitarias (Hamming + CRC-32)
cd ../receptor && python3 -m unittest discover -s pruebas -v

# 3. Transmisión real por socket (dos terminales)
#    Terminal A:
python3 main.py --continuo --verboso
#    Terminal B:
cd ../emisor && ./emisor --texto "Hola" --algoritmo hamming --bloque 8 --tasa 0

# 4. Escenarios documentados de la Fase 2 (0/1/2+ errores, ambos algoritmos)
#    ver docs/PRUEBAS_FASE2.md, seccion "Como reproducir esto"

# 5. Graficas
cd .. && python3 herramientas/simulacion.py
```
