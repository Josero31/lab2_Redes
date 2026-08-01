#include "hamming.hpp"

#include <stdexcept>
#include <vector>

namespace hamming {

int calcular_r(int m) {
    int r = 0;
    // Se busca el menor r que satisfaga m + r + 1 <= 2^r
    while ((m + r + 1) > (1 << r)) {
        ++r;
    }
    return r;
}

static bool es_potencia_de_dos(int x) {
    return x > 0 && (x & (x - 1)) == 0;
}

std::string codificar_bloque(const std::string& datos) {
    const int m = static_cast<int>(datos.size());
    if (m == 0) {
        throw std::invalid_argument("Bloque de datos vacio");
    }
    const int r = calcular_r(m);
    const int n = m + r;

    // trama[0] no se usa: se trabaja con indices desde 1.
    std::vector<char> trama(n + 1, '0');

    // 1) Colocar los bits de datos en las posiciones que NO son potencia de 2.
    int j = 0;
    for (int i = 1; i <= n; ++i) {
        if (es_potencia_de_dos(i)) continue;
        trama[i] = datos[j++];
    }

    // 2) Calcular cada bit de paridad.
    //    El bit de paridad en la posicion 2^p cubre todas las posiciones i
    //    cuyo bit p esta encendido (i & 2^p != 0), excluyendose a si mismo.
    for (int p = 0; (1 << p) <= n; ++p) {
        const int pos = 1 << p;
        int paridad = 0;
        for (int i = 1; i <= n; ++i) {
            if (i == pos) continue;          // no se incluye a si mismo
            if ((i & pos) != 0) {
                paridad ^= (trama[i] - '0');
            }
        }
        trama[pos] = paridad ? '1' : '0';    // paridad PAR
    }

    return std::string(trama.begin() + 1, trama.end());
}

std::string codificar(const std::string& bits, int tam_bloque) {
    if (tam_bloque <= 0) {
        throw std::invalid_argument("El tamano de bloque debe ser positivo");
    }

    // Padding con ceros para completar el ultimo bloque.
    std::string datos = bits;
    const int resto = static_cast<int>(datos.size()) % tam_bloque;
    if (resto != 0) {
        datos.append(tam_bloque - resto, '0');
    }

    std::string trama;
    for (size_t i = 0; i < datos.size(); i += tam_bloque) {
        trama += codificar_bloque(datos.substr(i, tam_bloque));
    }
    return trama;
}

}  // namespace hamming
