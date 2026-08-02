#ifndef CRC32_HPP
#define CRC32_HPP

#include <string>

/**
 * ALGORITMO DE DETECCION DE ERRORES: CRC-32 (polinomio IEEE 802.3 / Ethernet,
 * el mismo que usa zlib -- por eso el receptor en Python puede verificarlo
 * con la libreria estandar y el resultado debe coincidir bit a bit).
 *
 * A diferencia de Hamming, CRC-32 NO corrige: si el CRC recalculado no
 * coincide con el recibido, la unica accion posible es descartar la trama
 * completa.
 *
 * Convenciones:
 *   - Se calcula sobre bytes completos, por lo que `bits` debe tener una
 *     cantidad de bits multiplo de 8 (siempre se cumple porque viene de la
 *     capa de presentacion, que codifica caracteres ASCII de 8 bits).
 *   - Polinomio generador: 0xEDB88320 (forma reflejada de 0x04C11DB7).
 *   - Valor inicial: 0xFFFFFFFF. XOR final: 0xFFFFFFFF.
 *   - El CRC se concatena AL FINAL del mensaje (no se intercala, a
 *     diferencia de Hamming), como 32 caracteres '0'/'1'.
 */
namespace crc32 {

/// Calcula el CRC-32 de `bits` (multiplo de 8) y lo devuelve como 32 bits.
std::string calcular(const std::string& bits);

}  // namespace crc32

#endif  // CRC32_HPP
