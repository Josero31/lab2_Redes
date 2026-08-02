#include "ruido.hpp"

#include <chrono>
#include <random>
#include <stdexcept>

namespace ruido {

std::string aplicar_ruido(const std::string& trama, double tasa_error) {
    if (tasa_error < 0.0 || tasa_error > 1.0) {
        throw std::invalid_argument("La tasa de error debe estar entre 0 y 1");
    }
    if (tasa_error == 0.0) {
        return trama;  // canal ideal, ahorra generar numeros aleatorios
    }

    std::string resultado = trama;

    // std::random_device esta rota en el MinGW de este equipo: siempre
    // devuelve el mismo valor (bug conocido de MinGW.org, no de C++). Para
    // no depender de eso se siembra con el reloj de alta resolucion, que
    // cambia en cada ejecucion; es semilla mas que suficiente para simular
    // ruido de canal (no hace falta que sea criptograficamente aleatoria).
    const auto semilla = static_cast<unsigned int>(
        std::chrono::high_resolution_clock::now().time_since_epoch().count());
    std::mt19937 gen(semilla);
    std::bernoulli_distribution moneda(tasa_error);

    for (char& bit : resultado) {
        if (moneda(gen)) {
            bit = (bit == '0') ? '1' : '0';
        }
    }
    return resultado;
}

std::string forzar_errores(const std::string& trama,
                           const std::vector<int>& posiciones) {
    std::string resultado = trama;
    for (int pos : posiciones) {
        if (pos < 1 || static_cast<size_t>(pos) > resultado.size()) {
            throw std::invalid_argument(
                "Posicion de error forzado fuera de rango (1.." +
                std::to_string(resultado.size()) + "): " + std::to_string(pos));
        }
        char& bit = resultado[pos - 1];
        bit = (bit == '0') ? '1' : '0';
    }
    return resultado;
}

}  // namespace ruido
