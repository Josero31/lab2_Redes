#!/usr/bin/env python3
"""
Simulacion Monte Carlo para las graficas de docs/REPORTE.md (Fase 2).

Esto NO reemplaza las pruebas reales por sockets (docs/PRUEBAS_FASE2.md);
sirve para generar suficientes muestras estadisticas rapido, sin tener que
levantar el emisor en C++ y el receptor en Python miles de veces.

Reutiliza:
  - receptor/algoritmos/hamming.py y crc32.py PARA VERIFICAR: exactamente
    el mismo codigo que corre en el receptor real (nunca se reimplementa
    la verificacion aqui).
  - un codificador de Hamming en Python que es un espejo exacto del emisor
    en C++ (la misma logica ya probada en
    receptor/pruebas/test_hamming.py::test_hamming_12_8).
  - receptor/algoritmos/crc32.calcular para el CRC-32 (la misma funcion
    que usa el receptor para verificar; el emisor en C++ produce bit a
    bit el mismo resultado, confirmado en docs/PRUEBAS_FASE2.md).

Genera en docs/graficas/:
  overhead_vs_tamano.png       - overhead (%) vs tamano del mensaje
  overhead_vs_bloque.png       - overhead (%) de Hamming vs tamano de bloque m
  desempeno_vs_tasa.png        - % de mensajes correctos vs tasa de error
  enganio_vs_tasa.png          - % de corrupcion silenciosa (no detectada) vs tasa
  + un .csv por experimento con los datos crudos.

Uso:
    python3 herramientas/simulacion.py
"""
import csv
import os
import random
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "receptor"))

from algoritmos import hamming, crc32  # noqa: E402

GRAFICAS_DIR = os.path.join(RAIZ, "docs", "graficas")
os.makedirs(GRAFICAS_DIR, exist_ok=True)

# Paleta validada del proyecto (ver skill de dataviz): orden categorico fijo,
# slot 1 = azul, slot 2 = naranja. Hamming SIEMPRE azul, CRC-32 SIEMPRE
# naranja en todas las graficas, para que la identidad visual sea consistente.
AZUL = "#2a78d6"     # Hamming
NARANJA = "#eb6834"  # CRC-32
SUPERFICIE = "#fcfcfb"
TINTA_PRIMARIA = "#0b0b0b"
TINTA_SECUNDARIA = "#52514e"
GRIS_GRILLA = "#e1e0d9"
EJE = "#c3c2b7"


# ---------------------------------------------------------------------
# Codificadores (espejo del emisor en C++; solo para GENERAR tramas). La
# VERIFICACION de cada trama generada usa siempre el modulo real del
# receptor (algoritmos.hamming / algoritmos.crc32), nunca una version propia.
# ---------------------------------------------------------------------

def hamming_codificar_bloque(datos: str) -> str:
    m = len(datos)
    r = hamming.calcular_r(m)
    n = m + r
    bits = [0] * (n + 1)
    j = 0
    for i in range(1, n + 1):
        if not hamming.es_potencia_de_dos(i):
            bits[i] = int(datos[j])
            j += 1
    p = 0
    while (1 << p) <= n:
        pos = 1 << p
        paridad = 0
        for i in range(1, n + 1):
            if i != pos and (i & pos):
                paridad ^= bits[i]
        bits[pos] = paridad
        p += 1
    return "".join(str(b) for b in bits[1:])


def hamming_codificar(bits: str, m: int) -> str:
    relleno = (-len(bits)) % m
    bits = bits + "0" * relleno
    return "".join(hamming_codificar_bloque(bits[i:i + m])
                   for i in range(0, len(bits), m))


def crc32_codificar(bits: str) -> str:
    return bits + crc32.calcular(bits)


def texto_a_bits(texto: str) -> str:
    return "".join(format(ord(c), "08b") for c in texto)


def aplicar_ruido(trama: str, tasa: float, rng: random.Random) -> str:
    if tasa <= 0:
        return trama
    return "".join(
        ("1" if b == "0" else "0") if rng.random() < tasa else b
        for b in trama
    )


# ---------------------------------------------------------------------
# Experimento A: overhead vs tamano del mensaje
# ---------------------------------------------------------------------

def experimento_overhead_vs_tamano(bloque=8, max_caracteres=60):
    filas = []
    for n_chars in range(1, max_caracteres + 1):
        bits = texto_a_bits("x" * n_chars)
        trama_h = hamming_codificar(bits, bloque)
        trama_c = crc32_codificar(bits)
        filas.append({
            "caracteres": n_chars,
            "bits_datos": len(bits),
            "hamming_overhead_pct": 100.0 * (len(trama_h) - len(bits)) / len(bits),
            "crc32_overhead_pct": 100.0 * (len(trama_c) - len(bits)) / len(bits),
        })
    return filas


# ---------------------------------------------------------------------
# Experimento B: overhead de Hamming vs tamano de bloque m
# ---------------------------------------------------------------------

def experimento_overhead_vs_bloque(m_max=64):
    filas = []
    for m in range(1, m_max + 1):
        r = hamming.calcular_r(m)
        filas.append({
            "bloque_m": m,
            "redundancia_r": r,
            "overhead_pct": 100.0 * r / m,
        })
    return filas


# ---------------------------------------------------------------------
# Experimento C: tasa de error vs desempeno (Monte Carlo)
# ---------------------------------------------------------------------

def clasificar_hamming(bits_originales, trama_ruido, bloque):
    estado, datos, _bloques = hamming.verificar(trama_ruido, bloque)
    correcto = datos == bits_originales
    if estado == "no_corregible":
        return "detectado_descartado"
    return "correcto" if correcto else "enganio_silencioso"


def clasificar_crc32(bits_originales, trama_ruido):
    ok, datos = crc32.verificar(trama_ruido)
    if not ok:
        return "detectado_descartado"
    return "correcto" if datos == bits_originales else "enganio_silencioso"


def experimento_tasa_vs_desempeno(texto, bloque=8, n_trials=3000, semilla=2026):
    bits_originales = texto_a_bits(texto)
    trama_h = hamming_codificar(bits_originales, bloque)
    trama_c = crc32_codificar(bits_originales)

    tasas = [0.0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.07, 0.1, 0.15, 0.2]
    rng = random.Random(semilla)

    filas = []
    for tasa in tasas:
        conteo_h = {"correcto": 0, "detectado_descartado": 0, "enganio_silencioso": 0}
        conteo_c = {"correcto": 0, "detectado_descartado": 0, "enganio_silencioso": 0}
        for _ in range(n_trials):
            ruido_h = aplicar_ruido(trama_h, tasa, rng)
            conteo_h[clasificar_hamming(bits_originales, ruido_h, bloque)] += 1

            ruido_c = aplicar_ruido(trama_c, tasa, rng)
            conteo_c[clasificar_crc32(bits_originales, ruido_c)] += 1

        filas.append({
            "tasa_error": tasa,
            "hamming_correcto_pct": 100.0 * conteo_h["correcto"] / n_trials,
            "hamming_descartado_pct": 100.0 * conteo_h["detectado_descartado"] / n_trials,
            "hamming_enganio_pct": 100.0 * conteo_h["enganio_silencioso"] / n_trials,
            "crc32_correcto_pct": 100.0 * conteo_c["correcto"] / n_trials,
            "crc32_descartado_pct": 100.0 * conteo_c["detectado_descartado"] / n_trials,
            "crc32_enganio_pct": 100.0 * conteo_c["enganio_silencioso"] / n_trials,
        })
    return filas


# ---------------------------------------------------------------------
# CSV + graficas
# ---------------------------------------------------------------------

def escribir_csv(nombre, filas):
    ruta = os.path.join(GRAFICAS_DIR, nombre)
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)
    print(f"  csv:  {ruta}")


def estilo_ejes(ax):
    ax.set_facecolor(SUPERFICIE)
    ax.figure.set_facecolor(SUPERFICIE)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(EJE)
    ax.tick_params(colors=TINTA_SECUNDARIA, labelsize=9)
    ax.yaxis.grid(True, color=GRIS_GRILLA, linewidth=1, zorder=0)
    ax.set_axisbelow(True)
    ax.title.set_color(TINTA_PRIMARIA)
    ax.xaxis.label.set_color(TINTA_SECUNDARIA)
    ax.yaxis.label.set_color(TINTA_SECUNDARIA)


def graficar_overhead_vs_tamano(filas):
    import matplotlib.pyplot as plt

    x = [f["caracteres"] for f in filas]
    h = [f["hamming_overhead_pct"] for f in filas]
    c = [f["crc32_overhead_pct"] for f in filas]

    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=150)
    ax.plot(x, h, color=AZUL, linewidth=2, label="Hamming (bloque=8, overhead fijo 50%)")
    ax.plot(x, c, color=NARANJA, linewidth=2, label="CRC-32 (overhead fijo: 32 bits)")
    ax.set_xlabel("Tamaño del mensaje (caracteres)")
    ax.set_ylabel("Overhead (%)")
    ax.set_title("Overhead vs. tamaño de la trama")
    estilo_ejes(ax)
    ax.legend(frameon=False, fontsize=9, labelcolor=TINTA_SECUNDARIA)
    fig.tight_layout()
    ruta = os.path.join(GRAFICAS_DIR, "overhead_vs_tamano.png")
    fig.savefig(ruta, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  png:  {ruta}")


def graficar_overhead_vs_bloque(filas):
    import matplotlib.pyplot as plt

    x = [f["bloque_m"] for f in filas]
    y = [f["overhead_pct"] for f in filas]

    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=150)
    ax.step(x, y, color=AZUL, linewidth=2, where="post")
    ax.axvline(8, color=EJE, linewidth=1, linestyle="--")
    ax.annotate("m=8 (usado en este proyecto)", xy=(8, 50), xytext=(12, 80),
               fontsize=8, color=TINTA_SECUNDARIA,
               arrowprops=dict(arrowstyle="->", color=TINTA_SECUNDARIA, lw=1))
    ax.set_xlabel("Bits de datos por bloque (m)")
    ax.set_ylabel("Overhead de Hamming (%)")
    ax.set_title("Overhead de Hamming vs. tamaño de bloque")
    estilo_ejes(ax)
    fig.tight_layout()
    ruta = os.path.join(GRAFICAS_DIR, "overhead_vs_bloque.png")
    fig.savefig(ruta, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  png:  {ruta}")


def graficar_desempeno_vs_tasa(filas):
    import matplotlib.pyplot as plt

    x = [f["tasa_error"] * 100 for f in filas]
    h = [f["hamming_correcto_pct"] for f in filas]
    c = [f["crc32_correcto_pct"] for f in filas]

    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=150)
    ax.plot(x, h, color=AZUL, linewidth=2, marker="o", markersize=5,
           label="Hamming (bloque=8)")
    ax.plot(x, c, color=NARANJA, linewidth=2, marker="o", markersize=5,
           label="CRC-32")
    ax.set_xlabel("Tasa de error del canal (%, bit-flip independiente)")
    ax.set_ylabel("Mensajes entregados correctos (%)")
    ax.set_title("Desempeño vs. tasa de error")
    estilo_ejes(ax)
    ax.set_ylim(-2, 102)
    ax.legend(frameon=False, fontsize=9, labelcolor=TINTA_SECUNDARIA)
    fig.tight_layout()
    ruta = os.path.join(GRAFICAS_DIR, "desempeno_vs_tasa.png")
    fig.savefig(ruta, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  png:  {ruta}")


def graficar_enganio_vs_tasa(filas):
    import matplotlib.pyplot as plt

    x = [f["tasa_error"] * 100 for f in filas]
    h = [max(f["hamming_enganio_pct"], 1e-3) for f in filas]
    c = [max(f["crc32_enganio_pct"], 1e-3) for f in filas]

    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=150)
    ax.plot(x, h, color=AZUL, linewidth=2, marker="o", markersize=5,
           label="Hamming (bloque=8)")
    ax.plot(x, c, color=NARANJA, linewidth=2, marker="o", markersize=5,
           label="CRC-32")
    ax.set_yscale("log")
    ax.set_xlabel("Tasa de error del canal (%, bit-flip independiente)")
    ax.set_ylabel("Corrupción silenciosa no detectada (%, escala log)")
    ax.set_title("¿Se puede \"engañar\" al algoritmo? (mensaje corrupto entregado como válido)")
    estilo_ejes(ax)
    ax.legend(frameon=False, fontsize=9, labelcolor=TINTA_SECUNDARIA)
    ax.annotate("CRC-32: 0% en las 30 000 pruebas\n(graficado en el piso del eje log; no es un valor real)",
               xy=(x[-1], c[-1]), xytext=(x[3], 3e-3),
               fontsize=8, color=NARANJA,
               arrowprops=dict(arrowstyle="->", color=NARANJA, lw=1))
    fig.tight_layout()
    ruta = os.path.join(GRAFICAS_DIR, "enganio_vs_tasa.png")
    fig.savefig(ruta, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  png:  {ruta}")


def main():
    print("Experimento A: overhead vs tamaño del mensaje")
    filas_a = experimento_overhead_vs_tamano()
    escribir_csv("overhead_vs_tamano.csv", filas_a)
    graficar_overhead_vs_tamano(filas_a)

    print("Experimento B: overhead de Hamming vs tamaño de bloque")
    filas_b = experimento_overhead_vs_bloque()
    escribir_csv("overhead_vs_bloque.csv", filas_b)
    graficar_overhead_vs_bloque(filas_b)

    print("Experimento C: tasa de error vs desempeño (Monte Carlo, esto tarda unos segundos)")
    filas_c = experimento_tasa_vs_desempeno("Universidad del Valle de Guatemala 2026")
    escribir_csv("tasa_vs_desempeno.csv", filas_c)
    graficar_desempeno_vs_tasa(filas_c)
    graficar_enganio_vs_tasa(filas_c)

    print("\nListo. Resumen de la corrida Monte Carlo (tasa_error -> % correcto / % descartado / % engaño):")
    print(f"{'tasa':>6} | {'Ham correcto':>13} {'Ham descart':>12} {'Ham engaño':>11} | "
         f"{'CRC correcto':>13} {'CRC descart':>12} {'CRC engaño':>11}")
    for f in filas_c:
        print(f"{f['tasa_error']*100:5.1f}% | "
             f"{f['hamming_correcto_pct']:12.2f}% {f['hamming_descartado_pct']:11.2f}% "
             f"{f['hamming_enganio_pct']:10.3f}% | "
             f"{f['crc32_correcto_pct']:12.2f}% {f['crc32_descartado_pct']:11.2f}% "
             f"{f['crc32_enganio_pct']:10.3f}%")


if __name__ == "__main__":
    main()
