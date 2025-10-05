#pragma once
#include "DisplayUI.h"


/**
* @brief Экран-меню (дерево). Показывает текущий выбранный пункт и подсказки.
*
* Управление (кнопки Sx — см. нумерацию R1C1=S1 … R4C4=S16):
* - S2 = ▲ предыдущий пункт меню
* - S3 = ▼ следующий пункт меню
* - S6 = ENTER (перейти к экрану пункта)
* - S5 = BACK (вернуться к backIndex)
* - S1 / S4 = листание экранов уровня «активити» (глобальные Prev/Next)
*/
class MenuScreen : public IScreen {
public:
struct Item { const char* name; uint8_t gotoIndex; };


MenuScreen(DisplayUI& ui, const Item* items, uint8_t count, uint8_t backIndex)
: _ui(ui), _items(items), _count(count), _back(backIndex) {}


void onEnter(LiquidCrystal_I2C& lcd) override;
void onExit (LiquidCrystal_I2C& ) override {}
void onKey (LiquidCrystal_I2C& lcd, const KeyEvent& ev) override;
void onTick (LiquidCrystal_I2C& ) override {}


private:
DisplayUI& _ui;
const Item* _items;
uint8_t _count;
uint8_t _sel = 0; // текущий выбранный пункт
uint8_t _back; // индекс экрана «назад»


void render(LiquidCrystal_I2C& lcd);
};