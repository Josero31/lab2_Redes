#include "aplicacion.hpp"

#include <iostream>
#include <limits>
#include <string>

namespace aplicacion {

static std::string leer_linea(const std::string& prompt) {
    std::cout << prompt;
    std::string linea;
    std::getline(std::cin, linea);
    return linea;
}

Solicitud solicitar_mensaje() {
    Solicitud s;

    s.texto = leer_linea("Mensaje a enviar: ");

    std::string alg = leer_linea("Algoritmo [hamming/crc32] (hamming): ");
    s.algoritmo = alg.empty() ? "hamming" : alg;

    if (s.algoritmo == "hamming") {
        std::string bloque =
            leer_linea("Bits de datos por bloque (8): ");
        s.tam_bloque = bloque.empty() ? 8 : std::stoi(bloque);
    }

    // La tasa se pide desde ya porque el enunciado indica que debe solicitarse
    // al momento de enviar. Es la probabilidad de bit-flip que aplica la
    // capa de Ruido a cada bit de la trama (0 = canal ideal).
    std::string tasa = leer_linea(
        "Tasa de error, errores por bit transmitido, ej. 0.01 (0): ");
    s.tasa_error = tasa.empty() ? 0.0 : std::stod(tasa);

    return s;
}

}  // namespace aplicacion
