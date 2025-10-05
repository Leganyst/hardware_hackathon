#pragma once
#include <Arduino.h>
#include <RCSwitch.h>

/**
 * Конструктор радиолинка для FS1000A (TX) и 080408 (RX) на 433 МГц.
 * Протокол 24 бита: [KEY:5][SCALE:3][DATA:12][CRC4:4].
 */
class Radio433 {
public:
  Radio433(uint8_t txPin, uint8_t rxPin) : _txPin(txPin), _rxPin(rxPin) {}

  void begin() {
    _rc.enableTransmit(_txPin);
    _rc.setRepeatTransmit(1); // повторы делаем сами с паузой
    int intr = digitalPinToInterrupt(_rxPin);
    if (intr == NOT_AN_INTERRUPT) _rc.enableReceive(_rxPin);
    else                          _rc.enableReceive(intr);
  }

  void sendRaw(uint32_t value, uint8_t bits=24, uint8_t repeats=3, uint16_t gapMs=12) {
    for (uint8_t i=0;i<repeats;i++) { _rc.send(value, bits); delay(gapMs); }
  }

  bool available() const { return _rc.available(); }

  bool recvRaw(uint32_t& value, uint8_t& bits) {
    if (!_rc.available()) return false;
    unsigned long v = _rc.getReceivedValue();
    bits = _rc.getReceivedBitlength();
    _rc.resetAvailable();
    value = (uint32_t)v;
    return true;
  }

  static uint32_t pack(uint8_t key, uint8_t scale, uint16_t data) {
    key &= 0x1F; scale &= 0x07; data &= 0x0FFF;
    uint32_t x = (uint32_t(key)<<19) | (uint32_t(scale)<<16) | data;
    uint8_t crc = 0; for (uint8_t i=0;i<5;i++) crc ^= (x>>(i*4)) & 0x0F;
    return (x<<4) | (crc & 0x0F);
  }

  static bool unpack(uint32_t pkt, uint8_t& key, uint8_t& scale, uint16_t& data) {
    uint8_t crc = pkt & 0x0F; uint32_t x = pkt >> 4; uint8_t calc=0;
    for (uint8_t i=0;i<5;i++) calc ^= (x>>(i*4)) & 0x0F;
    if ((calc&0x0F) != crc) return false;
    key=(x>>19)&0x1F; scale=(x>>16)&0x07; data=x&0x0FFF; return true;
  }

private:
  RCSwitch _rc;
  uint8_t _txPin, _rxPin;
};
