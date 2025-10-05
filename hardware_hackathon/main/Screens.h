#pragma once
#include "DisplayUI.h"

/**
 * @brief Утилита: печать пары "XX:VAL" с усечением до 8 символов макс.
 * Формат: "T:23.4 " (7..8 знаков), чтобы влезали 2 пары на строку 16×2.
 */
void printPairCompact(LiquidCrystal_I2C& lcd, const char* label2, float value);

/**
 * @brief Стартовый экран с 4 датчиками.
 * По умолчанию показывает "NT:ND" для всех четырёх.
 */
class StartScreen : public IScreen {
public:
  StartScreen();

  /**
   * @brief Инициализация меток и значений.
   * Если labels==nullptr или values==nullptr — устанавливаются "NT"/0.0
   */
  void init(const char* labels[4], const float values[4]);

  /** Обновить только значения (метки остаются) */
  void updateValues(const float values[4]);

  // IScreen
  void onEnter(LiquidCrystal_I2C& lcd) override;
  void onExit(LiquidCrystal_I2C& lcd) override;
  void onKey(LiquidCrystal_I2C& lcd, const KeyEvent& ev) override;
  void onTick(LiquidCrystal_I2C& lcd) override;

private:
  char _lbl[4][3];   // по 2 символа + '\0'
  float _val[4];
  void render(LiquidCrystal_I2C& lcd);
};

/**
 * @brief Пример простого экрана-заглушки (для демонстрации навигации).
 */
class ExampleScreen : public IScreen {
public:
  explicit ExampleScreen(const char* title2);
  void onEnter(LiquidCrystal_I2C& lcd) override;
  void onExit(LiquidCrystal_I2C& lcd) override;
  void onKey(LiquidCrystal_I2C& lcd, const KeyEvent& ev) override;
  void onTick(LiquidCrystal_I2C& lcd) override;
private:
  char _title[3]; // 2 символа + '\0'
  uint16_t _cnt = 0;
};
