#include "enlace.hpp"

#include <stdexcept>

#include "hamming.hpp"
// >>> PERSONA 2: #include "crc32.hpp"

namespace enlace {

std::string calcular_integridad(const std::string& bits,
                                const std::string& algoritmo,
                                int tam_bloque) {
    if (algoritmo == "hamming") {
        return hamming::codificar(bits, tam_bloque);
    }

    // >>> PERSONA 2: descomentar / implementar
    // if (algoritmo == "crc32") {
    //     return bits + crc32::calcular(bits);   // CRC concatenado al final
    // }

    throw std::invalid_argument("Algoritmo no soportado todavia: " + algoritmo);
}

}  // namespace enlace
