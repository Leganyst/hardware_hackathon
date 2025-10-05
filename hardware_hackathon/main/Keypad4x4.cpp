#include "Keypad4x4.h"

Keypad4x4::Keypad4x4(const uint8_t colPins[4], const uint8_t rowPins[4], bool activeLow)
: _activeLow(activeLow) {
  for (uint8_t i=0;i<4;i++){ _col[i]=colPins[i]; _row[i]=rowPins[i]; }
}

void Keypad4x4::begin() {
  // Колонки — выходы (высоко-импедансный «HIGH», активируем LOW по одной)
  for (uint8_t i=0;i<4;i++){ pinMode(_col[i], OUTPUT); digitalWrite(_col[i], HIGH); }
  // Строки — входы с подтяжкой (к Vcc)
  for (uint8_t i=0;i<4;i++){ pinMode(_row[i], INPUT_PULLUP); }
  _stateNow = _statePrev = 0;
}

void Keypad4x4::driveCol(uint8_t c, bool active) {
  // active=true -> колонка «активна»: для activeLow подаём LOW
  digitalWrite(_col[c], (active ? (_activeLow ? LOW : HIGH) : (_activeLow ? HIGH : LOW)));
}

uint16_t Keypad4x4::scanOnce() {
  uint16_t bits = 0;
  for (uint8_t c=0;c<4;c++) {
    // активируем одну колонку
    driveCol(c, true);
    delayMicroseconds(50);

    for (uint8_t r=0;r<4;r++) {
      int level = digitalRead(_row[r]);
      bool pressed = _activeLow ? (level == LOW) : (level == HIGH);
      if (pressed) {
        // позиция бита: row-major (R1C1 = S1 -> bit0)
        uint8_t idx = r*4 + c; // 0..15
        bits |= (1u << idx);
      }
    }
    // деактивируем колонку
    driveCol(c, false);
  }
  return bits;
}

KeyCode Keypad4x4::rcToKey(uint8_t r, uint8_t c) {
  // r=0..3, c=0..3 -> 1..16
  return static_cast<KeyCode>(r*4 + c + 1);
}

bool Keypad4x4::poll(KeyEvent& ev) {
  unsigned long now = millis();
  if (now - _lastScanMs < DEBOUNCE_MS) return false;
  _lastScanMs = now;

  _statePrev = _stateNow;
  _stateNow  = scanOnce();

  uint16_t changed = (_statePrev ^ _stateNow) & MASK_ALL;
  if (!changed) return false;

  // Найти первый изменившийся бит -> событие одной клавиши (простая очередь)
  for (uint8_t idx=0; idx<16; idx++) {
    if (changed & (1u<<idx)) {
      bool nowPressed = (_stateNow & (1u<<idx));
      ev.code = static_cast<KeyCode>(idx+1);
      ev.edge = nowPressed ? KE_PRESS : KE_RELEASE;
      return true;
    }
  }
  return false;
}
