#include "Screens.h"
#include <string.h>

void printPairCompact(LiquidCrystal_I2C& lcd, const char* label2, float value) {
  // Метка: ровно 2 символа
  char L[3] = {'N','T','\0'};
  if (label2 && label2[0]) {
    L[0] = label2[0];
    L[1] = (label2[1] ? label2[1] : ' ');
  }
  // Число: печатаем с 1 знаком после запятой, укорачиваем если нужно
  char buf[8]; // макс 7 видимых + '\0'
  dtostrf(value, 0, 1, buf); // например "23.4"
  // Печать "L:val " (с пробелом в конце для разделения колонок)
  lcd.print(L); lcd.print(':'); lcd.print(buf); lcd.print(' ');
}

// -------- StartScreen --------

StartScreen::StartScreen() {
  for (uint8_t i=0;i<4;i++){
    _lbl[i][0]='N'; _lbl[i][1]='T'; _lbl[i][2]='\0';
    _val[i]=0.0f;
  }
}

void StartScreen::init(const char* labels[4], const float values[4]) {
  for (uint8_t i=0;i<4;i++) {
    const char* s = (labels ? labels[i] : nullptr);
    _lbl[i][0] = (s && s[0]) ? s[0] : 'N';
    _lbl[i][1] = (s && s[1]) ? s[1] : 'T';
    _lbl[i][2] = '\0';
    _val[i] = values ? values[i] : 0.0f;
  }
}

void StartScreen::updateValues(const float values[4]) {
  if (!values) return;
  for (uint8_t i=0;i<4;i++) _val[i]=values[i];
}

void StartScreen::render(LiquidCrystal_I2C& lcd) {
  lcd.clear();
  lcd.setCursor(0,0);
  // пара 1 и 2
  printPairCompact(lcd, _lbl[0], _val[0]);
  printPairCompact(lcd, _lbl[1], _val[1]);

  lcd.setCursor(0,1);
  // пара 3 и 4
  printPairCompact(lcd, _lbl[2], _val[2]);
  printPairCompact(lcd, _lbl[3], _val[3]);
}

void StartScreen::onEnter(LiquidCrystal_I2C& lcd) { render(lcd); }
void StartScreen::onExit (LiquidCrystal_I2C& )    {}

void StartScreen::onKey(LiquidCrystal_I2C& lcd, const KeyEvent& ev) {
  // Пример: по нажатию S1 обновить экран (ручной refresh)
  if (ev.edge == KE_PRESS && ev.code == KC_S1) {
    render(lcd);
  }
}

void StartScreen::onTick(LiquidCrystal_I2C& ) {
  // здесь можно делать автообновление, если нужно
}

// -------- ExampleScreen --------

ExampleScreen::ExampleScreen(const char* title2) {
  _title[0] = (title2 && title2[0]) ? title2[0] : 'E';
  _title[1] = (title2 && title2[1]) ? title2[1] : 'X';
  _title[2] = '\0';
}

void ExampleScreen::onEnter(LiquidCrystal_I2C& lcd) {
  lcd.clear();
  lcd.setCursor(0,0); lcd.print(_title); lcd.print(": Screen");
  lcd.setCursor(0,1); lcd.print("Cnt=");
  _cnt = 0;
}

void ExampleScreen::onExit(LiquidCrystal_I2C& ) {}

void ExampleScreen::onKey(LiquidCrystal_I2C& lcd, const KeyEvent& ev) {
  if (ev.edge == KE_PRESS) {
    // Нажатие любой кнопки перерисует счётчик немедленно
    lcd.setCursor(4,1); lcd.print("     ");
    lcd.setCursor(4,1); lcd.print(_cnt);
  }
}

void ExampleScreen::onTick(LiquidCrystal_I2C& lcd) {
  static unsigned long t0 = 0;
  if (millis() - t0 > 1000) {
    t0 = millis();
    _cnt++;
    lcd.setCursor(4,1); lcd.print("     ");
    lcd.setCursor(4,1); lcd.print(_cnt);
  }
}
