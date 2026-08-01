#include "presentacion.hpp"

#include <bitset>
#include <sstream>

namespace presentacion {

std::string codificar_mensaje(const std::string& texto) {
    std::ostringstream salida;
    for (unsigned char c : texto) {
        // ASCII de 8 bits. Se usa unsigned char para evitar sorpresas
        // con caracteres fuera del rango 0-127.
        salida << std::bitset<8>(c).to_string();
    }
    return salida.str();
}

std::string decodificar_mensaje(const std::string& bits) {
    std::string texto;
    for (size_t i = 0; i + 8 <= bits.size(); i += 8) {
        std::bitset<8> byte(bits.substr(i, 8));
        texto.push_back(static_cast<char>(byte.to_ulong()));
    }
    return texto;
}

}  // namespace presentacion
