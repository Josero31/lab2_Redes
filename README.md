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

| Nombre | Carné | Algoritmo | Fase |
|---|---|---|---|
| *(Persona 1)* | | Código de Hamming (corrección) | Fase 1 — base |
| *(Persona 2)* | | CRC-32 (detección) | Fase 2 — ruido, sockets, pruebas |

## Estado del proyecto

- [x] Estructura del repositorio
- [x] Capa de Aplicación (ambos lados)
- [x] Capa de Presentación (ASCII ↔ binario)
- [x] Capa de Enlace + Código de Hamming (emisor y receptor)
- [x] Pruebas unitarias de Hamming
- [x] Prueba end-to-end manual (0, 1 y 2+ errores)
- [ ] Segundo algoritmo: CRC-32 *(Persona 2)*
- [ ] Capa de Ruido con probabilidad configurable *(Persona 2)*
- [ ] Capa de Transmisión con sockets *(Persona 2)*
- [ ] Gráficas y reporte final *(Persona 2)*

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
  │                      │                     │ corregir_mensaje     │
  ├──────────────────────┤                     └──────────────────────┘
  │ RUIDO                │                                ▲
  │ aplicar_ruido        │                                │
  ├──────────────────────┤                     ┌──────────────────────┐
  │ TRANSMISIÓN          │ ──────────────────► │ TRANSMISIÓN          │
  │ enviar_informacion   │                     │ recibir_informacion  │
  └──────────────────────┘                     └──────────────────────┘
```

## Estructura de carpetas

```
Lab2-Redes/
├── emisor/                     # C++
│   ├── Makefile
│   ├── include/                # headers, uno por capa
│   └── src/                    # implementaciones
├── receptor/                   # Python
│   ├── main.py
│   ├── capas/                  # una capa por módulo
│   ├── algoritmos/             # hamming.py (+ crc32.py, Persona 2)
│   └── pruebas/                # pruebas unitarias
├── herramientas/
│   └── flip_bit.py             # invierte bits a mano para las pruebas
├── docs/
│   ├── PRUEBAS_FASE1.md        # bitácora de las pruebas manuales
│   └── PROTOCOLO.md            # formato de trama propuesto para sockets
├── NOTAS.md                    # traspaso Persona 1 → Persona 2
└── README.md
```

## Cómo ejecutar

### Compilar el emisor

```bash
cd emisor
make
```

### Enviar un mensaje

```bash
# Interactivo
./emisor

# No interactivo
./emisor --texto "Hola" --algoritmo hamming --bloque 8 --tasa 0

# Solo la trama, para tuberías
./emisor --texto "Hola" --solo-trama
```

### Recibir un mensaje

```bash
cd receptor

# Pegando la trama a mano
python3 main.py --algoritmo hamming --bloque 8

# Por tubería (prueba end-to-end en un solo comando)
../emisor/emisor --texto "Hola" --solo-trama | python3 main.py --bloque 8
```

### Correr las pruebas unitarias

```bash
cd receptor
python3 -m unittest discover -s pruebas -v
```

## Algoritmo implementado en la Fase 1: Código de Hamming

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
