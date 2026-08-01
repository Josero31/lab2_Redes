#ifndef RUIDO_HPP
#define RUIDO_HPP

#include <string>

/**
 * CAPA DE RUIDO (lado emisor)
 * Servicio: aplicar_ruido
 *
 */
namespace ruido {

/// Devuelve la trama con bit-flips aleatorios segun la tasa dada.
std::string aplicar_ruido(const std::string& trama, double tasa_error);

}  // namespace ruido

#endif  // RUIDO_HPP
