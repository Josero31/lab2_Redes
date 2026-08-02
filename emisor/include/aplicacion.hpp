#ifndef APLICACION_HPP
#define APLICACION_HPP

#include <string>
#include <vector>

/**
 * CAPA DE APLICACION (lado emisor)
 * Servicio: solicitar_mensaje
 */
namespace aplicacion {

/// Datos que la capa de aplicacion recolecta del usuario.
struct Solicitud {
    std::string texto;       // mensaje a enviar
    std::string algoritmo;   // "hamming" | "crc32"
    int tam_bloque = 8;      // bits de datos por bloque (hamming)
    double tasa_error = 0.0; // probabilidad de bit-flip (capa de ruido)
    std::string host = "127.0.0.1";
    int puerto = 5000;
    std::vector<int> forzar_errores;  // posiciones (1-indexadas) a invertir
                                      // a la fuerza, para reproducir
                                      // escenarios deterministas de prueba
};

/// Pide interactivamente el mensaje, el algoritmo y la tasa de error.
Solicitud solicitar_mensaje();

}  // namespace aplicacion

#endif  // APLICACION_HPP
