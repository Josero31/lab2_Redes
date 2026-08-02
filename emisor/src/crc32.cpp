#include "crc32.hpp"

#include <bitset>
#include <cstdint>
#include <stdexcept>

namespace crc32 {

namespace {

uint32_t actualizar(uint32_t crc, unsigned char byte) {
    crc ^= byte;
    for (int i = 0; i < 8; ++i) {
        const uint32_t mascara = -(crc & 1u);
        crc = (crc >> 1) ^ (0xEDB88320u & mascara);
    }
    return crc;
}

}  // namespace

std::string calcular(const std::string& bits) {
    if (bits.empty() || bits.size() % 8 != 0) {
        throw std::invalid_argument(
            "CRC-32 requiere una cantidad de bits multiplo de 8");
    }

    uint32_t crc = 0xFFFFFFFFu;
    for (size_t i = 0; i < bits.size(); i += 8) {
        const unsigned char byte = static_cast<unsigned char>(
            std::bitset<8>(bits.substr(i, 8)).to_ulong());
        crc = actualizar(crc, byte);
    }
    crc ^= 0xFFFFFFFFu;

    return std::bitset<32>(crc).to_string();
}

}  // namespace crc32
