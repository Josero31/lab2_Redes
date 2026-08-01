#ifndef PRESENTACION_HPP
#define PRESENTACION_HPP

#include <string>

/**
 * CAPA DE PRESENTACION (lado emisor)
 * Servicio: codificar_mensaje
 *
 * Convierte cada caracter del mensaje a su representacion ASCII binaria
 * de 8 bits. Ej: "A" -> "01000001"
 */
namespace presentacion {

/// Codifica un texto ASCII a una cadena de bits ('0'/'1'), 8 bits por caracter.
std::string codificar_mensaje(const std::string& texto);

/// (Auxiliar, solo para depuracion del emisor) revierte codificar_mensaje.
std::string decodificar_mensaje(const std::string& bits);

}  // namespace presentacion

#endif  // PRESENTACION_HPP
