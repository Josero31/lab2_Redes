#include "ruido.hpp"

namespace ruido {

std::string aplicar_ruido(const std::string& trama, double tasa_error) {
    // ---------------------------------------------------------------
    // FASE 1: canal ideal. La trama sale tal cual entro.
    // >>> PERSONA 2: reemplazar por el bit-flip probabilistico.
    // ---------------------------------------------------------------
    (void)tasa_error;  // evita warning de parametro sin usar
    return trama;
}

}  // namespace ruido
