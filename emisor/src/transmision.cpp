#include "transmision.hpp"

#include <iostream>

namespace transmision {

bool enviar_informacion(const std::string& trama,
                        const std::string& host,
                        int puerto) {
    // ---------------------------------------------------------------
    // FASE 1: "transmision manual". Se imprime la trama en stdout para
    // copiarla y pegarla en el receptor.
    // >>> PERSONA 2: reemplazar por sockets TCP usando host y puerto.
    // ---------------------------------------------------------------
    (void)host;
    (void)puerto;
    std::cout << trama << std::endl;
    return true;
}

}  // namespace transmision
