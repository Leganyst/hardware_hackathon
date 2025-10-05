#include "MenuScreen.h"


static void printTrim16(LiquidCrystal_I2C& lcd, const char* s) {
char buf[17];
uint8_t i=0; if (s) { for (; i<16 && s[i]; ++i) buf[i]=s[i]; }
for (; i<16; ++i) buf[i] = ' ';
buf[16] = '\0';
lcd.print(buf);
}


void MenuScreen::render(LiquidCrystal_I2C& lcd) {
lcd.clear();
lcd.setCursor(0,0);
// Строка 0: "Menu: <NAME>"
lcd.print("Menu: ");
if (_count) printTrim16(lcd, _items[_sel].name);


// Строка 1: подсказки по кнопкам
// S2▲ S3▼ S6> S5< (влезает в 16 с учётом пробелов)
lcd.setCursor(0,1);
lcd.print("S2^"); lcd.print(' ');
lcd.print("S3v"); lcd.print(' ');
lcd.print("S6>"); lcd.print(' ');
lcd.print("S5<");
}


void MenuScreen::onEnter(LiquidCrystal_I2C& lcd) { render(lcd); }


void MenuScreen::onKey(LiquidCrystal_I2C& lcd, const KeyEvent& ev) {
if (ev.edge != KE_PRESS || _count == 0) return;


if (ev.code == KC_S2) { // ▲ вверх по меню
_sel = (_sel + _count - 1) % _count; render(lcd); return;
}
if (ev.code == KC_S3) { // ▼ вниз по меню
_sel = (_sel + 1) % _count; render(lcd); return;
}
if (ev.code == KC_S6) { // ENTER -> перейти к экрану
_ui.show(_items[_sel].gotoIndex); return;
}
if (ev.code == KC_S5) { // BACK -> назад к указанному индексу
_ui.show(_back); return;
}
}