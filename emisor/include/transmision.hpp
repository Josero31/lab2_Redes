#ifndef TRANSMISION_HPP
#define TRANSMISION_HPP

#include <string>

/**
 * CAPA DE TRANSMISION (lado emisor)
 * Servicio: enviar_informacion
 *
 * Abre un socket TCP cliente, arma la linea JSON del protocolo descrito en
 * docs/PROTOCOLO.md y la envia al receptor (que debe estar escuchando).
 * El JSON de encabezado (algoritmo, bloque, tasa) NO pasa por la capa de
 * ruido: solo el campo "trama" recibido ya trae los bits (potencialmente)
 * corrompidos.
 */
namespace transmision {

/// Envia la trama (ya con ruido aplicado) al receptor via TCP.
/// Devuelve true si el envio fue exitoso.
bool enviar_informacion(const std::string& trama,
                        const std::string& host,
                        int puerto,
                        const std::string& algoritmo,
                        int tam_bloque,
                        double tasa_error);

}  // namespace transmision

#endif  // TRANSMISION_HPP
