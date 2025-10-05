#pragma once
#include <Arduino.h>
#include <LiquidCrystal_I2C.h>
#include "./Keypad4x4.h"

/**
 * @brief Базовый интерфейс экрана («активити»).
 * Экран умеет рисоваться и получать события клавиш.
 */
class IScreen {
public:
  virtual ~IScreen() {}
  virtual void onEnter(LiquidCrystal_I2C& lcd) = 0;
  virtual void onExit(LiquidCrystal_I2C& lcd)  = 0;
  virtual void onKey(LiquidCrystal_I2C& lcd, const KeyEvent& ev) = 0;
  virtual void onTick(LiquidCrystal_I2C& lcd) = 0;
};

/**
 * @brief Менеджер экранов и LCD. Листание: S4 = Prev, S6 = Next (по умолчанию).
 */
class DisplayUI {
public:
  DisplayUI(uint8_t lcdAddr, uint8_t cols, uint8_t rows);

  void begin();
  bool addScreen(IScreen& screen);  // добавить экран (до MAX_SCREENS)
  void show(uint8_t index);         // показать экран по индексу
  void next();                      // следующий экран
  void prev();                      // предыдущий экран
  void handleKey(const KeyEvent& ev); // обработать нажатие
  void tick();                        // периодический вызов

  // Настройка клавиш листания (по умолчанию S4/S6)
  void setPagingKeys(KeyCode prevKey, KeyCode nextKey);

private:
  LiquidCrystal_I2C _lcd;
  static constexpr uint8_t MAX_SCREENS = 8;
  IScreen* _screens[MAX_SCREENS];
  uint8_t  _count = 0;
  int8_t   _current = -1;

  KeyCode _prevKey = KC_S4;
  KeyCode _nextKey = KC_S6;

  void renderEnter(uint8_t idx);
};
