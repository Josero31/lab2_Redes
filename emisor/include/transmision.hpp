#ifndef TRANSMISION_HPP
#define TRANSMISION_HPP

#include <string>

/**
 * CAPA DE TRANSMISION (lado emisor)
 * Servicio: enviar_informacion
 */
namespace transmision {

/// Entrega la trama al medio. Devuelve true si el envio fue exitoso.
bool enviar_informacion(const std::string& trama,
                        const std::string& host = "127.0.0.1",
                        int puerto = 5000);

}  // namespace transmision

#endif  // TRANSMISION_HPP
