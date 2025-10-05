#pragma once
#include <Arduino.h>

/**
 * @brief Код кнопок 4×4 клавиатуры: S1..S16 (row-major: R1C1=S1, R1C2=S2, ... R4C4=S16)
 */
enum KeyCode : uint8_t {
  KC_NONE = 0,
  KC_S1 = 1,  KC_S2,  KC_S3,  KC_S4,
  KC_S5,      KC_S6,  KC_S7,  KC_S8,
  KC_S9,      KC_S10, KC_S11, KC_S12,
  KC_S13,     KC_S14, KC_S15, KC_S16
};

/**
 * @brief Тип события клавиши (нажатие/отпускание)
 */
enum KeyEdge : uint8_t {
  KE_NONE = 0,
  KE_PRESS,
  KE_RELEASE
};

/**
 * @brief Событие клавиатуры
 */
struct KeyEvent {
  KeyCode code = KC_NONE;
  KeyEdge edge = KE_NONE;
};

/**
 * @brief Опрос 4×4 клавиатуры (матрица C1..C4 × R1..R4).
 * Колонки — выходы, строки — входы с подтяжкой.
 * activeLow=true для типичных плат (замыкают на землю).
 */
class Keypad4x4 {
public:
  Keypad4x4(const uint8_t colPins[4], const uint8_t rowPins[4], bool activeLow = true);

  void begin();
  bool poll(KeyEvent& ev);   // вернуть true, если появилось новое событие (edge)

private:
  uint8_t _col[4];
  uint8_t _row[4];
  bool    _activeLow;
  uint16_t _stateNow = 0;     // 16 бит: текущая матрица (1=нажата)
  uint16_t _statePrev = 0;    // предыдущая матрица
  unsigned long _lastScanMs = 0;
  static constexpr uint8_t  DEBOUNCE_MS = 20;
  static constexpr uint16_t MASK_ALL = 0xFFFF;

  void driveCol(uint8_t c, bool active);
  uint16_t scanOnce();
  static KeyCode rcToKey(uint8_t r, uint8_t c); // row/col -> S1..S16
};
