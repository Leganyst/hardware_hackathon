#include "DisplayUI.h"

DisplayUI::DisplayUI(uint8_t lcdAddr, uint8_t cols, uint8_t rows)
: _lcd(lcdAddr, cols, rows) {
  for (uint8_t i=0;i<MAX_SCREENS;i++) _screens[i]=nullptr;
}

void DisplayUI::begin() {
  _lcd.init();       // для твоей версии библиотеки
  _lcd.backlight();
  _lcd.clear();
  _lcd.setCursor(0,0); _lcd.print("UI Ready");
  _lcd.setCursor(0,1); _lcd.print("S4<  S6>");
}

bool DisplayUI::addScreen(IScreen& screen) {
  if (_count >= MAX_SCREENS) return false;
  _screens[_count++] = &screen;
  return true;
}

void DisplayUI::renderEnter(uint8_t idx) {
  if (idx < _count && _screens[idx]) {
    _lcd.clear();
    _screens[idx]->onEnter(_lcd);
  }
}

void DisplayUI::show(uint8_t index) {
  if (_count == 0) return;
  if (index >= _count) index = 0;
  if (_current >= 0 && _screens[_current]) {
    _screens[_current]->onExit(_lcd);
  }
  _current = index;
  renderEnter(_current);
}

void DisplayUI::next() {
  if (_count == 0) return;
  uint8_t n = (_current + 1) % _count;
  show(n);
}

void DisplayUI::prev() {
  if (_count == 0) return;
  int8_t p = _current - 1;
  if (p < 0) p = _count - 1;
  show(static_cast<uint8_t>(p));
}

void DisplayUI::handleKey(const KeyEvent& ev) {
  if (_current < 0 || !_screens[_current]) return;

  // Отдаём событие текущему экрану
  _screens[_current]->onKey(_lcd, ev);

  // Если событие — «крайние» листалки, реагируем на PRESS
  if (ev.edge == KE_PRESS) {
    if (ev.code == _nextKey)      next();
    else if (ev.code == _prevKey) prev();
  }
}

void DisplayUI::tick() {
  if (_current >= 0 && _screens[_current]) {
    _screens[_current]->onTick(_lcd);
  }
}

void DisplayUI::setPagingKeys(KeyCode prevKey, KeyCode nextKey) {
  _prevKey = prevKey;
  _nextKey = nextKey;
}
