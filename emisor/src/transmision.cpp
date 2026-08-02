#include "transmision.hpp"

#include <cstdint>
#include <sstream>
#include <stdexcept>

#ifdef _WIN32
    // getaddrinfo()/freeaddrinfo() solo se declaran en ws2tcpip.h si
    // _WIN32_WINNT >= 0x0501 (Windows XP). El propio <sstream> ya deja
    // _WIN32_WINNT definido a un valor viejo (via los headers internos de
    // MinGW), asi que un simple #ifndef no alcanza: hay que sobrescribirlo.
    #ifdef _WIN32_WINNT
        #undef _WIN32_WINNT
    #endif
    #define _WIN32_WINNT 0x0501
    #include <winsock2.h>
    #include <ws2tcpip.h>
    #pragma comment(lib, "ws2_32.lib")
    using socket_t = SOCKET;
    static const socket_t SOCKET_INVALIDO = INVALID_SOCKET;
    static void cerrar_socket(socket_t s) { closesocket(s); }
#else
    #include <arpa/inet.h>
    #include <netdb.h>
    #include <netinet/in.h>
    #include <sys/socket.h>
    #include <unistd.h>
    using socket_t = int;
    static const socket_t SOCKET_INVALIDO = -1;
    static void cerrar_socket(socket_t s) { close(s); }
#endif

namespace transmision {

namespace {

#ifdef _WIN32
struct WinsockGuard {
    WinsockGuard() {
        WSADATA wsa;
        if (WSAStartup(MAKEWORD(2, 2), &wsa) != 0) {
            throw std::runtime_error("No se pudo inicializar Winsock");
        }
    }
    ~WinsockGuard() { WSACleanup(); }
};
#else
struct WinsockGuard {};
#endif

// Arma la linea JSON del protocolo descrito en docs/PROTOCOLO.md.
std::string armar_linea_json(const std::string& trama,
                             const std::string& algoritmo,
                             int tam_bloque,
                             double tasa_error) {
    std::ostringstream json;
    json << "{\"algoritmo\":\"" << algoritmo << "\","
        << "\"bloque\":" << tam_bloque << ","
        << "\"trama\":\"" << trama << "\","
        << "\"tasa\":" << tasa_error << "}\n";
    return json.str();
}

}  // namespace

bool enviar_informacion(const std::string& trama,
                        const std::string& host,
                        int puerto,
                        const std::string& algoritmo,
                        int tam_bloque,
                        double tasa_error) {
    WinsockGuard winsock_guard;
    (void)winsock_guard;

    // Se usa getaddrinfo() en vez de inet_pton() para resolver el host:
    // funciona igual en Windows y POSIX y de paso acepta nombres de host
    // ademas de direcciones IPv4/IPv6 literales.
    addrinfo pistas{};
    pistas.ai_family = AF_INET;
    pistas.ai_socktype = SOCK_STREAM;

    addrinfo* resultado = nullptr;
    const std::string puerto_str = std::to_string(puerto);
    if (getaddrinfo(host.c_str(), puerto_str.c_str(), &pistas, &resultado) != 0 ||
        resultado == nullptr) {
        throw std::runtime_error("No se pudo resolver el host: " + host);
    }

    socket_t sock = socket(resultado->ai_family, resultado->ai_socktype,
                           resultado->ai_protocol);
    if (sock == SOCKET_INVALIDO) {
        freeaddrinfo(resultado);
        throw std::runtime_error("No se pudo crear el socket");
    }

    if (connect(sock, resultado->ai_addr,
               static_cast<int>(resultado->ai_addrlen)) != 0) {
        freeaddrinfo(resultado);
        cerrar_socket(sock);
        throw std::runtime_error(
            "No se pudo conectar a " + host + ":" + std::to_string(puerto) +
            ". ¿Esta el receptor escuchando? (python3 main.py)");
    }
    freeaddrinfo(resultado);

    const std::string mensaje =
        armar_linea_json(trama, algoritmo, tam_bloque, tasa_error);

    size_t enviado_total = 0;
    while (enviado_total < mensaje.size()) {
        const int n = send(sock, mensaje.c_str() + enviado_total,
                           static_cast<int>(mensaje.size() - enviado_total), 0);
        if (n <= 0) {
            cerrar_socket(sock);
            throw std::runtime_error("Error enviando datos por el socket");
        }
        enviado_total += static_cast<size_t>(n);
    }

    cerrar_socket(sock);
    return true;
}

}  // namespace transmision
