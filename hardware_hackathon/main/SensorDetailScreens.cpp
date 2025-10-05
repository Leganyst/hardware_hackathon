#include "SensorDetailScreens.h"
#include <string.h>


static void printPair(LiquidCrystal_I2C& lcd, const char* L2, float v) {
char L0 = (L2 && L2[0]) ? L2[0] : 'N';
char L1 = (L2 && L2[1]) ? L2[1] : 'T';
char nb[10]; dtostrf(v, 0, 1, nb);
lcd.print(L0); lcd.print(L1); lcd.print(':'); lcd.print(nb);
}


void SensorDetailScreen::render(LiquidCrystal_I2C& lcd, bool force) {
float v = _pv ? *_pv : 0.0f;
if (!force && fabs(v - _lastDrawn) < 0.05f) return; // мелкие колебания можно не перерисовывать
_lastDrawn = v;


lcd.clear();
// Строка 0 — заголовок
lcd.setCursor(0,0);
if (_title && _title[0]) {
char buf[17]; uint8_t i=0; for (; i<16 && _title[i]; ++i) buf[i]=_title[i];
for (; i<16; ++i) buf[i]=' ';
buf[16]='\0'; lcd.print(buf);
} else {
lcd.print("Sensor detail ");
}


// Строка 1 — значение
lcd.setCursor(0,1);
printPair(lcd, _label2, v);
lcd.print(" S5<"); // подсказка «назад»
}


void SensorDetailScreen::onEnter(LiquidCrystal_I2C& lcd) {
_lastDrawn = 1e9f; _t0 = 0; render(lcd, true);
}


void SensorDetailScreen::onKey(LiquidCrystal_I2C& lcd, const KeyEvent& ev) {
if (ev.edge != KE_PRESS) return;
if (ev.code == KC_S5) { _ui.show(_back); return; } // BACK к меню датчиков
}


void SensorDetailScreen::onTick(LiquidCrystal_I2C& lcd) {
if (millis() - _t0 > 500) { _t0 = millis(); render(lcd); }
}