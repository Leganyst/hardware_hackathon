#pragma once
#include "DisplayUI.h"


/**
* @brief Базовый одно-параметрический «детальный» экран датчика.
* Показывает заголовок и актуальное значение с меткой.
*
* Управление:
* - S5 = BACK (вернуться к меню датчиков)
* - S1 / S4 = глобальное листание экранов (Prev/Next)
*/
class SensorDetailScreen : public IScreen {
public:
SensorDetailScreen(DisplayUI& ui,
const char* title, // заголовок (до 16 симв.)
const char* label2, // 2-символьная метка (например, "T")
const float* valuePtr, // указатель на актуальное значение
uint8_t backIndex) // куда возвращаться по S5
: _ui(ui), _title(title), _label2(label2), _pv(valuePtr), _back(backIndex) {}


void onEnter(LiquidCrystal_I2C& lcd) override;
void onExit (LiquidCrystal_I2C& ) override {}
void onKey (LiquidCrystal_I2C& lcd, const KeyEvent& ev) override;
void onTick (LiquidCrystal_I2C& lcd) override;


private:
DisplayUI& _ui; const char* _title; const char* _label2; const float* _pv; uint8_t _back;
float _lastDrawn = 1e9f;
unsigned long _t0 = 0;
void render(LiquidCrystal_I2C& lcd, bool force=false);
};