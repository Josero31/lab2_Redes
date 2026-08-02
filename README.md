# Laboratorio 2 — Esquemas de detección y corrección de errores

**CC3067 Redes — Universidad del Valle de Guatemala**

Implementación de una arquitectura de capas para transmitir mensajes sobre un canal
no confiable, con algoritmos de detección y corrección de errores.

| | Lenguaje |
|---|---|
| **Emisor** | C++17 |
| **Receptor** | Python 3 |

> El enunciado exige que emisor y receptor estén escritos en lenguajes distintos.

## Integrantes

| Nombre | Algoritmo | Fase |
|---|---|---|
| Angel Merida | Código de Hamming (corrección) | Fase 1 — base |
| Jose Sanchez | CRC-32 (detección) | Fase 2 — ruido, sockets, pruebas |

## Estado del proyecto

- [x] Estructura del repositorio
- [x] Capa de Aplicación (ambos lados)
- [x] Capa de Presentación (ASCII ↔ binario)
- [x] Capa de Enlace + Código de Hamming (emisor y receptor)
- [x] Pruebas unitarias de Hamming
- [x] Prueba end-to-end manual (0, 1 y 2+ errores)
- [x] Segundo algoritmo: CRC-32 *(Persona 2)*
- [x] Capa de Ruido con probabilidad configurable *(Persona 2)*
- [x] Capa de Transmisión con sockets *(Persona 2)*
- [x] Gráficas y reporte final *(Persona 2)* — ver [`docs/REPORTE.md`](docs/REPORTE.md)

## Arquitectura

```
        EMISOR (C++)                                RECEPTOR (Python)
  ┌──────────────────────┐                     ┌──────────────────────┐
  │ APLICACIÓN           │                     │ APLICACIÓN           │
  │ solicitar_mensaje    │                     │ mostrar_mensaje      │
  ├──────────────────────┤                     ├──────────────────────┤
  │ PRESENTACIÓN         │                     │ PRESENTACIÓN         │
  │ codificar_mensaje    │                     │ decodificar_mensaje  │
  ├──────────────────────┤                     ├──────────────────────┤
  │ ENLACE               │                     │ ENLACE               │
  │ calcular_integridad  │                     │ verificar_integridad │
  │ (Hamming | CRC-32)   │                     │ corregir_mensaje     │
  ├──────────────────────┤                     └──────────────────────┘
  │ RUIDO                │                                ▲
  │ aplicar_ruido        │                                │
  │ (bit-flip prob.)     │                                │
  ├──────────────────────┤                     ┌──────────────────────┐
  │ TRANSMISIÓN          │ ───── socket TCP ──► │ TRANSMISIÓN          │
  │ enviar_informacion   │                     │ recibir_informacion  │
  └──────────────────────┘                     └──────────────────────┘
```

## Estructura de carpetas

```
Lab2-Redes/
├── emisor/                     # C++
│   ├── Makefile
│   ├── include/                # headers, uno por capa
│   └── src/                    # implementaciones (hamming.cpp, crc32.cpp, ...)
├── receptor/                   # Python
│   ├── main.py
│   ├── capas/                  # una capa por módulo (transmision.py = sockets)
│   ├── algoritmos/             # hamming.py, crc32.py
│   └── pruebas/                # pruebas unitarias (test_hamming.py, test_crc32.py)
├── herramientas/
│   ├── flip_bit.py             # invierte bits a mano (util para pruebas manuales)
│   └── simulacion.py           # Monte Carlo: genera docs/graficas/*
├── docs/
│   ├── PRUEBAS_FASE1.md        # bitácora de las pruebas manuales (Fase 1)
│   ├── PRUEBAS_FASE2.md        # las mismas pruebas por socket real + CRC-32
│   ├── PROTOCOLO.md            # formato de trama usado por la capa de Transmisión
│   ├── REPORTE.md              # reporte final: análisis, gráficas, comparación
│   └── graficas/               # PNG + CSV generados por herramientas/simulacion.py
└── README.md
```

## Cómo ejecutar

### Compilar el emisor

```bash
cd emisor
make
```

La trama viaja por un **socket TCP real**: el receptor debe estar
escuchando antes de correr el emisor.

### 1. Levantar el receptor (queda escuchando)

```bash
cd receptor
python3 main.py --continuo --verboso
```

### 2. Enviar un mensaje (en otra terminal)

```bash
cd emisor

# Interactivo
./emisor

# No interactivo
./emisor --texto "Hola" --algoritmo hamming --bloque 8 --tasa 0
./emisor --texto "Hola" --algoritmo crc32 --tasa 0.02

# Con ruido probabilistico (bit-flip independiente por bit)
./emisor --texto "Hola" --algoritmo hamming --tasa 0.05

# Con errores forzados en posiciones exactas (reproducible, para demos)
./emisor --texto "Hola" --algoritmo hamming --forzar-errores "3,5"

# Host/puerto alternativos
./emisor --texto "Hola" --host 127.0.0.1 --puerto 6000
```

El algoritmo y el tamaño de bloque viajan dentro del mensaje (protocolo en
[`docs/PROTOCOLO.md`](docs/PROTOCOLO.md)), así que el receptor no necesita
que se le indiquen a mano — a diferencia de la Fase 1.

### Correr las pruebas unitarias

```bash
cd receptor
python3 -m unittest discover -s pruebas -v
```

### Generar las gráficas del reporte

```bash
python3 herramientas/simulacion.py
# genera docs/graficas/*.png y *.csv
```

## Algoritmos implementados

### Fase 1 — Código de Hamming (corrección)

Corrección de un error por bloque (SEC, *Single Error Correction*).

- Para `m` bits de datos se eligen `r` bits de redundancia tales que
  **m + r + 1 ≤ 2^r** (condición pedida en el enunciado).
- Las posiciones potencia de 2 (1, 2, 4, 8, …) son bits de paridad; se usa **paridad par**.
- El mensaje se divide en **bloques configurables** de `m` bits (por defecto 8, es decir
  un carácter ASCII por bloque, resultando en Hamming(12,8) con 50 % de overhead).
  Trabajar por bloques permite corregir un error *por bloque* en lugar de uno en todo
  el mensaje.
- Si el total de bits no es múltiplo de `m`, se rellena con ceros; el receptor descarta
  el padding.

**Importante:** el emisor y el receptor deben usar el mismo `--bloque`.

### Fase 2 — CRC-32 (detección)

Mismo polinomio que usa Ethernet y zlib (`0xEDB88320` reflejado), implementado
a mano en `emisor/src/crc32.cpp` (bit a bit, sin tabla) y verificado en el
receptor contra la librería estándar de Python (`zlib.crc32`).

- Se calculan 32 bits de CRC sobre el mensaje completo y se **concatenan al
  final** (no se intercalan ni se divide en bloques, a diferencia de Hamming).
- **No corrige nada**: si el CRC recalculado no coincide con el recibido, la
  trama entera se descarta.
- El overhead es **fijo en bits absolutos** (siempre 32), por lo que el
  overhead relativo cae con mensajes más largos (ver gráfica en
  [`docs/REPORTE.md`](docs/REPORTE.md)).

### Capa de Ruido

`ruido::aplicar_ruido(trama, tasa_error)` invierte cada bit de la trama de
forma independiente con probabilidad `tasa_error` (0 = canal ideal). También
existe `ruido::forzar_errores(trama, posiciones)`, que invierte bits en
posiciones exactas — no es parte del modelo de ruido, sirve para reproducir
de forma determinista los escenarios de prueba (ver `--forzar-errores` más
arriba y [`docs/PRUEBAS_FASE2.md`](docs/PRUEBAS_FASE2.md)).

### Capa de Transmisión

Socket TCP: el emisor (C++, cliente) se conecta al receptor (Python,
servidor) y envía una línea JSON terminada en `\n` con el formato descrito en
[`docs/PROTOCOLO.md`](docs/PROTOCOLO.md). El receptor siempre está
escuchando (`--continuo` para atender varias tramas sin reiniciar el
proceso).
