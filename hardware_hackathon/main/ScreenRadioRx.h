#pragma once
#include "DisplayUI.h"
#include "Radio433.h"

class ScreenRadioRx : public IScreen {
public:
  ScreenRadioRx(Radio433& radio) : _radio(radio) {}

  // IScreen
  void onEnter(LiquidCrystal_I2C& lcd) override;
  void onExit (LiquidCrystal_I2C& )   override {}
  void onKey  (LiquidCrystal_I2C& lcd, const KeyEvent& ev) override;
  void onTick (LiquidCrystal_I2C& lcd) override;

  // Новые публичные API
  /** Принять сырое значение (вызывается из main loop при recvRaw) */
  void processPacket(uint32_t v, uint8_t bits);

  /** Отправить тестовые пакеты (можно вызывать из main или onKey) */
  void sendTestPackets();

private:
  Radio433& _radio;

  // накопленные значения
  float _temp = 0.0f, _noise = 0.0f, _vibro = 0.0f;
  uint32_t _rxCnt = 0, _okCnt = 0, _badCnt = 0, _txCnt = 0;
  uint32_t _lastPkt = 0;

  bool _dirty = false;   // <--- НОВОЕ: нужно перерисовать экран  

  // для защиты от ping-pong
  uint32_t _lastSentPkt = 0;
  unsigned long _lastSentMs = 0;

  // Вспомогательные методы
  void renderAll(LiquidCrystal_I2C& lcd);
  static void printPair(LiquidCrystal_I2C& lcd, const char* l2, float v);
  static void logHex24(const char* tag, uint32_t v, uint8_t bits);
};
