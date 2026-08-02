#ifndef RUIDO_HPP
#define RUIDO_HPP

#include <string>
#include <vector>

/**
 * CAPA DE RUIDO (lado emisor)
 * Servicio: aplicar_ruido
 *
 * Simula un canal no confiable: cada bit de la trama se invierte de forma
 * independiente con probabilidad `tasa_error` (0 = canal ideal, 1 = se
 * invierte absolutamente todo). Este es el mecanismo que alimenta las
 * graficas de "tasa de error vs desempeno" del reporte.
 */
namespace ruido {

/// Devuelve la trama con bit-flips aleatorios e independientes, cada uno
/// con probabilidad `tasa_error` (0.0 a 1.0).
std::string aplicar_ruido(const std::string& trama, double tasa_error);

/// Invierte EXACTAMENTE los bits en `posiciones` (numeradas desde 1, igual
/// que en Hamming). No es parte del modelo probabilistico de ruido: existe
/// para reproducir de forma determinista los escenarios de 0/1/2+ errores
/// que pide la guia, ahora que la trama viaja por socket y ya no se puede
/// alterar "a mano" como en la Fase 1 (ver herramientas/flip_bit.py).
std::string forzar_errores(const std::string& trama,
                           const std::vector<int>& posiciones);

}  // namespace ruido

#endif  // RUIDO_HPP
