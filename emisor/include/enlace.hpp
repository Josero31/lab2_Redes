#ifndef ENLACE_HPP
#define ENLACE_HPP

#include <string>

/**
 * CAPA DE ENLACE (lado emisor)
 * Servicio: calcular_integridad
 *
 * Recibe el mensaje binario de la capa de presentacion, calcula la
 * informacion de integridad con el algoritmo indicado y la concatena
 * (o intercala, en el caso de Hamming) al mensaje original.
 *
 * Algoritmos soportados:
 *   - "hamming": corrige 1 error por bloque (ver hamming.hpp).
 *   - "crc32"  : detecta errores, no corrige (ver crc32.hpp).
 */
namespace enlace {

/**
 * @param bits        mensaje binario proveniente de la capa de presentacion
 * @param algoritmo   "hamming" (implementado) | "crc32" (pendiente, Persona 2)
 * @param tam_bloque  tamano de bloque de datos en bits (solo aplica a hamming)
 * @return            trama lista para bajar a la capa de ruido/transmision
 */
std::string calcular_integridad(const std::string& bits,
                                const std::string& algoritmo,
                                int tam_bloque);

}  // namespace enlace

#endif  // ENLACE_HPP
