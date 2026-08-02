/**
 * EMISOR - Laboratorio 2 (CC3067 Redes)
 * Lenguaje: C++  (el receptor esta en Python, como exige el enunciado)
 *
 * Flujo por capas:
 *   APLICACION  -> solicitar_mensaje
 *   PRESENTACION-> codificar_mensaje   (ASCII -> binario)
 *   ENLACE      -> calcular_integridad (Hamming o CRC-32)
 *   RUIDO       -> aplicar_ruido       (bit-flip probabilistico) [+ forzar_errores]
 *   TRANSMISION -> enviar_informacion  (socket TCP cliente)
 *
 * El receptor (Python) debe estar escuchando ANTES de correr el emisor:
 *   cd receptor && python3 main.py --continuo
 *
 * Modo interactivo:
 *   ./emisor
 * Modo no interactivo (util para scripts y pruebas):
 *   ./emisor --texto "Hola" --algoritmo hamming --bloque 8 --tasa 0
 * Con ruido probabilistico:
 *   ./emisor --texto "Hola" --algoritmo crc32 --tasa 0.05
 * Con errores forzados en posiciones exactas (reproducible, para demos):
 *   ./emisor --texto "Hola" --algoritmo hamming --forzar-errores "5"
 */
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

#include "aplicacion.hpp"
#include "enlace.hpp"
#include "presentacion.hpp"
#include "ruido.hpp"
#include "transmision.hpp"

namespace {

struct Opciones {
    bool interactivo = true;
    bool solo_trama = false;
    aplicacion::Solicitud solicitud;
};

// Convierte "3,5,12" en {3, 5, 12}.
std::vector<int> parsear_lista_enteros(const std::string& csv) {
    std::vector<int> valores;
    std::stringstream ss(csv);
    std::string token;
    while (std::getline(ss, token, ',')) {
        if (!token.empty()) valores.push_back(std::stoi(token));
    }
    return valores;
}

Opciones parsear_argumentos(int argc, char** argv) {
    Opciones op;
    std::vector<std::string> args(argv + 1, argv + argc);

    for (size_t i = 0; i < args.size(); ++i) {
        const std::string& a = args[i];
        if (a == "--texto" && i + 1 < args.size()) {
            op.solicitud.texto = args[++i];
            op.interactivo = false;
        } else if (a == "--algoritmo" && i + 1 < args.size()) {
            op.solicitud.algoritmo = args[++i];
        } else if (a == "--bloque" && i + 1 < args.size()) {
            op.solicitud.tam_bloque = std::stoi(args[++i]);
        } else if (a == "--tasa" && i + 1 < args.size()) {
            op.solicitud.tasa_error = std::stod(args[++i]);
        } else if (a == "--host" && i + 1 < args.size()) {
            op.solicitud.host = args[++i];
        } else if (a == "--puerto" && i + 1 < args.size()) {
            op.solicitud.puerto = std::stoi(args[++i]);
        } else if (a == "--forzar-errores" && i + 1 < args.size()) {
            op.solicitud.forzar_errores = parsear_lista_enteros(args[++i]);
        } else if (a == "--solo-trama") {
            op.solo_trama = true;
        } else if (a == "--ayuda" || a == "-h") {
            std::cout << "Uso: emisor [--texto T] [--algoritmo hamming|crc32]"
                      << " [--bloque N] [--tasa P] [--host H] [--puerto N]"
                      << " [--forzar-errores \"3,5\"] [--solo-trama]\n";
            std::exit(0);
        }
    }
    if (op.solicitud.algoritmo.empty()) op.solicitud.algoritmo = "hamming";
    return op;
}

}  // namespace

int main(int argc, char** argv) {
    try {
        Opciones op = parsear_argumentos(argc, argv);

        // ---------- CAPA DE APLICACION ----------
        aplicacion::Solicitud s =
            op.interactivo ? aplicacion::solicitar_mensaje() : op.solicitud;

        if (s.texto.empty()) {
            std::cerr << "Error: el mensaje esta vacio.\n";
            return 1;
        }

        // ---------- CAPA DE PRESENTACION ----------
        const std::string bits = presentacion::codificar_mensaje(s.texto);

        // ---------- CAPA DE ENLACE ----------
        const std::string trama =
            enlace::calcular_integridad(bits, s.algoritmo, s.tam_bloque);

        // ---------- CAPA DE RUIDO ----------
        std::string trama_ruido = ruido::aplicar_ruido(trama, s.tasa_error);
        if (!s.forzar_errores.empty()) {
            trama_ruido = ruido::forzar_errores(trama_ruido, s.forzar_errores);
        }

        if (!op.solo_trama) {
            std::cout << "\n=================== EMISOR ===================\n";
            std::cout << "Mensaje            : " << s.texto << "\n";
            std::cout << "Algoritmo          : " << s.algoritmo << "\n";
            if (s.algoritmo == "hamming") {
                std::cout << "Bits por bloque (m): " << s.tam_bloque << "\n";
            }
            std::cout << "Tasa de error      : " << s.tasa_error << "\n";
            std::cout << "Binario (presentac): " << bits << "\n";
            std::cout << "  bits de datos    : " << bits.size() << "\n";
            std::cout << "Trama (enlace)     : " << trama << "\n";
            std::cout << "  bits totales     : " << trama.size() << "\n";
            std::cout << "  overhead         : " << (trama.size() - bits.size())
                      << " bits ("
                      << (100.0 * (trama.size() - bits.size()) / bits.size())
                      << "%)\n";
            if (trama_ruido != trama) {
                std::cout << "Trama con ruido    : " << trama_ruido << "\n";
            }
            std::cout << "Destino            : " << s.host << ":" << s.puerto
                      << "\n";
            std::cout << "----------- ENVIANDO TRAMA POR SOCKET -----------\n";
        }

        // ---------- CAPA DE TRANSMISION ----------
        transmision::enviar_informacion(trama_ruido, s.host, s.puerto,
                                        s.algoritmo, s.tam_bloque,
                                        s.tasa_error);

        if (!op.solo_trama) {
            std::cout << "Trama enviada correctamente.\n";
        }
        return 0;

    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << "\n";
        return 1;
    }
}
