# Formato de trama para la capa de Transmisión (propuesta para la Fase 2)

En la Fase 1 la trama viaja como texto plano (solo `0` y `1`) y el receptor necesita
que le indiquen a mano el algoritmo y el tamaño de bloque con `--algoritmo` y
`--bloque`. Funciona para la prueba manual, pero con sockets es incómodo.

## Propuesta

Enviar una línea JSON terminada en `\n`:

```json
{"algoritmo": "hamming", "bloque": 8, "trama": "000110011000...", "tasa": 0.01}
```

| Campo | Tipo | Descripción |
|---|---|---|
| `algoritmo` | string | `"hamming"` o `"crc32"` |
| `bloque` | int | bits de datos por bloque (solo aplica a Hamming) |
| `trama` | string | la trama de `0` y `1` **ya con ruido aplicado** |
| `tasa` | float | tasa de error usada; sirve para etiquetar los datos de las gráficas |

## Ventajas

- El receptor deja de depender de banderas manuales: lee el algoritmo del propio
  mensaje. Menos errores humanos al correr decenas de pruebas para las gráficas.
- El campo `tasa` permite que el receptor registre resultados en CSV directamente,
  lo cual facilita generar las gráficas de tasa de error vs. desempeño.
- El delimitador `\n` resuelve el problema clásico de TCP: `recv()` no garantiza que
  llegue el mensaje completo de una sola vez. Hay que leer hasta encontrar el salto
  de línea.

## Advertencia importante

El encabezado JSON **no** debe pasar por la capa de ruido. Solo el campo `trama` lleva
bits sujetos a corrupción; el resto es metadata del experimento. Por eso el orden en
el emisor es:

```
enlace → ruido (solo sobre los bits) → transmisión (arma el JSON y lo envía)
```

Si se aplicara ruido al JSON completo, el receptor no podría ni parsearlo, y eso no
es lo que se está midiendo.

## Alternativa mínima

Si prefieren no meter JSON, la opción más simple que sigue funcionando es mandar la
trama cruda y dejar las banderas `--algoritmo` / `--bloque` en el receptor, tal como
está hoy. Es menos cómodo para automatizar, pero es una línea de código menos.
