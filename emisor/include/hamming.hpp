#ifndef HAMMING_HPP
#define HAMMING_HPP

#include <string>

/**
 * ALGORITMO DE CORRECCION DE ERRORES: Codigo de Hamming (SEC)
 *
 * Cumple la condicion pedida en el enunciado: para m bits de datos se
 * escogen r bits de redundancia tales que (m + r + 1) <= 2^r.
 *
 * Convenciones usadas (el receptor DEBE usar las mismas):
 *   - Posiciones numeradas desde 1.
 *   - Las posiciones que son potencia de 2 (1, 2, 4, 8, ...) son bits de paridad.
 *   - Paridad PAR (even parity).
 *   - El mensaje se divide en bloques de m bits; cada bloque se codifica por
 *     separado. Esto permite corregir 1 error POR BLOQUE en vez de 1 error en
 *     todo el mensaje.
 *   - Si el total de bits no es multiplo de m, se rellena con ceros al final
 *     (padding). El receptor descarta el padding al reconstruir los caracteres.
 */
namespace hamming {

/// Calcula la cantidad minima de bits de redundancia r tal que m + r + 1 <= 2^r.
int calcular_r(int m);

/// Codifica UN bloque de m bits de datos y devuelve el bloque de n = m + r bits.
std::string codificar_bloque(const std::string& datos);

/// Codifica una cadena completa de bits dividiendola en bloques de tam_bloque.
std::string codificar(const std::string& bits, int tam_bloque);

}  // namespace hamming

#endif  // HAMMING_HPP
