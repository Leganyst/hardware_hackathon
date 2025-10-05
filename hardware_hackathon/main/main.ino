/**
 * @file Project.ino
 * @brief Главный скетч UI для 16x2 I2C LCD + 4x4 Keypad + 433 МГц.
 *
 * \section purpose Назначение
 *  - Показать сводку с датчиков (стартовый экран) и дерево меню с деталями.
 *  - Переключать экраны как «активити»: глобальная навигация (S1/S4) + локальные
 *    кнопки в меню/деталях (S2/S3/S5/S6).
 *  - Обеспечить лёгкую расширяемость: добавление новых экранов без правок ядра.
 *
 * \section controls Управление (клавиши S1..S16 — нумерация R1C1=S1 … R4C4=S16)
 *  - Глобально по всем экранам (обрабатывается DisplayUI):
 *      S1 = PREV экран,  S4 = NEXT экран.
 *  - Меню датчиков (обрабатывается MenuScreen):
 *      S2 = ▲ (предыдущий пункт),  S3 = ▼ (следующий пункт),
 *      S6 = ENTER (перейти к экрану пункта),  S5 = BACK (назад к Start).
 *  - Детальные экраны (SensorDetailScreen):
 *      S5 = BACK (возврат в меню датчиков).
 *
 * \section structure Файловая структура
 *  Project.ino                — этот файл (главная логика, пины, регистрация экранов)
 *  DisplayUI.h/.cpp           — менеджер экранов («активити»)
 *  Keypad4x4.h/.cpp           — опрос матричной клавиатуры 4×4
 *  Screens.h/.cpp             — StartScreen (сводка 4 датчиков)
 *  MenuScreen.h/.cpp          — экран-меню (дерево)
 *  SensorDetailScreens.h/.cpp — детальные экраны датчиков
 *  Radio433.h/.cpp, ScreenRadioRx.* — экран радио (пример вне меню)
 *
 * \section extend Как расширять (коротко)
 *  1) Добавить новое значение датчика в «модель» (переменная или структура).
 *  2) Создать SensorDetailScreen для него и зарегистрировать через ui.addScreen().
 *  3) Включить пункт в MENU_ITEMS (текст и индекс экрана).
 *  4) При желании показывать его и в StartScreen (метки/значения).
 *
 * \section deps Зависимости
 *  - LiquidCrystal_I2C, RCSwitch (радио), Arduino AVR core.
 *
 * Примечание: листание S1/S4 задаётся ui.setPagingKeys(...). В DisplayUI::handleKey()
 * желательно сначала обрабатывать S1/S4 (next/prev) и только потом делегировать
 * событие текущему экрану (onKey) — чтобы листание всегда имело приоритет.
 */

#include <Wire.h>
#include "Keypad4x4.h"
#include "DisplayUI.h"
#include "Screens.h"             // StartScreen
#include "MenuScreen.h"          // меню датчиков
#include "SensorDetailScreens.h" // детальные экраны
#include "Radio433.h"
#include "ScreenRadioRx.h"

// ========================== Пины и железо ===========================
// Матричная клавиатура (логический порядок): C1..C4 и R1..R4
const uint8_t COL_PINS[4] = {3, 4, 5, 6};   // C1..C4
const uint8_t ROW_PINS[4] = {8, 7, 9, 10};  // R1..R4 (учтена калибровка R1<->R2)

// LCD 16×2 по I2C
constexpr uint8_t LCD_ADDR = 0x27;
constexpr uint8_t LCD_COLS = 16;
constexpr uint8_t LCD_ROWS = 2;

// Радио 433 МГц (FS1000A TX, 080408 RX)
constexpr uint8_t RF_TX_PIN = 11;   // D11 — DATA на передатчик
constexpr uint8_t RF_RX_PIN = 2;    // D2  — DATA на приёмник (INT0)

// =========================== Модули ================================
Keypad4x4 keypad(COL_PINS, ROW_PINS, true); // true = активный LOW
DisplayUI  ui(LCD_ADDR, LCD_COLS, LCD_ROWS);

// «Модель» значений датчиков (упрощённо: глобальные переменные)
static float gTemp  = 23.4f;
static float gVibro =  3.1f;
static float gHum   = 47.0f;
static float gFire  =  0.0f;
static float gSmoke =  0.0f;

StartScreen   startScreen;                 // #0: сводка 4 датчиков
Radio433      radio(RF_TX_PIN, RF_RX_PIN);
ScreenRadioRx screenRF(radio);             // пример «вне меню» (#7)

// ===================== Описание экранов/меню =======================
// Фиксируем индексы, чтобы ссылаться на них из меню/деталей
enum ScreenId : uint8_t {
  SCR_START = 0,
  SCR_MENU,
  SCR_TEMP,
  SCR_VIBRO,
  SCR_HUM,
  SCR_FIRE,
  SCR_SMOKE,
  SCR_RF,
  SCR__COUNT
};

// Пункты меню датчиков → индексы детальных экранов
static const MenuScreen::Item MENU_ITEMS[] = {
  {"Temperature", SCR_TEMP},
  {"Vibration",   SCR_VIBRO},
  {"Humidity",    SCR_HUM},
  {"Fire",        SCR_FIRE},
  {"Smoke",       SCR_SMOKE},
};

MenuScreen menuSensors(ui, MENU_ITEMS,
  sizeof(MENU_ITEMS)/sizeof(MENU_ITEMS[0]), /*backIndex=*/SCR_START);

// Детальные экраны (каждый знает, куда вернуться по S5 — в меню)
SensorDetailScreen tempDetail (ui, "Temperature", "T", &gTemp,  SCR_MENU);
SensorDetailScreen vibroDetail(ui, "Vibration",   "V", &gVibro, SCR_MENU);
SensorDetailScreen humDetail  (ui, "Humidity",    "H", &gHum,   SCR_MENU);
SensorDetailScreen fireDetail (ui, "Fire",        "F", &gFire,  SCR_MENU);
SensorDetailScreen smokeDetail(ui, "Smoke",       "S", &gSmoke, SCR_MENU);

// Включить отладочный вывод нажатий в Serial (опционально)
//#define DEBUG_KEYS 1

// ============================== setup ===============================
void setup() {
  Serial.begin(115200);
Serial.println(F(
  "[BOOT] UNO UI + Keypad + LCD + 433MHz\n"
  "[INFO] S1=Prev, S4=Next; Menu: S2/S3/S6/S5"));


  ui.begin();          // LCD: init + backlight
  keypad.begin();      // клавиатура: инициализация пинов
  radio.begin();       // 433 МГц: TX/RX

  // Стартовый экран: метки + стартовые значения
  const char* labels[4] = {"T","V","H","F"};
  float       values[4] = {gTemp, gVibro, gHum, gFire};
  startScreen.init(labels, values); // если не вызвать — будет NT:ND

  // Регистрация экранов — ПОРЯДОК ДОЛЖЕН СОВПАДАТЬ С enum ScreenId
  ui.addScreen(startScreen);   // 0: сводка
  ui.addScreen(menuSensors);   // 1: меню
  ui.addScreen(tempDetail);    // 2: T детально
  ui.addScreen(vibroDetail);   // 3: V детально
  ui.addScreen(humDetail);     // 4: H детально
  ui.addScreen(fireDetail);    // 5: F детально
  ui.addScreen(smokeDetail);   // 6: Smoke детально
  ui.addScreen(screenRF);      // 7: Радио (вне меню)

  // Глобальная навигация «активити»: S1 = Prev, S4 = Next
  ui.setPagingKeys(KC_S1, KC_S4);

  // Показ стартового экрана
  ui.show(SCR_START);
}

// =============================== loop ===============================
void loop() {
  // 1) Опрос клавиатуры РОВНО ОДИН РАЗ и передача события в UI
  KeyEvent ev;
  if (keypad.poll(ev)) {
#ifdef DEBUG_KEYS
    if (ev.edge == KE_PRESS) {
      const uint8_t idx = (uint8_t)ev.code - 1;
      Serial.print(F("[KEY] P S")); Serial.print((uint8_t)ev.code);
      Serial.print(F("  R")); Serial.print(idx/4 + 1);
      Serial.print(F(" C")); Serial.println(idx%4 + 1);
    }
#endif
    ui.handleKey(ev); // листание S1/S4 + onKey активного экрана
  }

  // 2) Периодический тик активного экрана (перерисовки/анимации)
  ui.tick();

  // 3) Приём радио — делегируем экрану радио (пример интеграции внешних источников)
  uint32_t v; uint8_t bits;
  while (radio.recvRaw(v, bits)) {
    screenRF.processPacket(v, bits);
    // Здесь же при необходимости можно обновлять общую модель:
    // gTemp = ...; gVibro = ...; и т.п., чтобы данные стекались в детали/старт.
  }

  // 4) Демонстрационная динамика (пример: меняем вибрацию раз в 1 с)
  static unsigned long t0 = 0;
  if (millis() - t0 > 1000) {
    t0 = millis();
    gVibro = 2.5f + float((millis()/1000) % 4); // лёгкие изменения для UI
  }
}

/* ===================================================================
 * Как добавить новый датчик и экран
 * -------------------------------------------------------------------
 * 1) Добавь переменную в «модель», например: static float gPressure = 101.3f;
 * 2) Создай детальный экран:
 *      SensorDetailScreen pressDetail(ui, "Pressure", "P", &gPressure, SCR_MENU);
 * 3) Зарегистрируй экран и запомни его индекс в enum ScreenId (вставь SCR_PRESS):
 *      ui.addScreen(pressDetail);
 * 4) Добавь пункт в MENU_ITEMS: {"Pressure", SCR_PRESS}
 * 5) При желании добавь в StartScreen метку/значение (labels/values при init()).
 * 6) В loop() и/или из внешних модулей обновляй gPressure — UI сам перерисуется.
 * -------------------------------------------------------------------
 * Подсказки
 *  - Если меняешь раскладку клавиш листания — используй ui.setPagingKeys(...).
 *  - Кнопки меню (S2/S3/S6/S5) заданы в MenuScreen и не конфликтуют с S1/S4.
 *  - Для «настоящего» стека назад можно расширить DisplayUI push()/pop() позже.
 *  - Включи #define DEBUG_KEYS для быстрой диагностики нажатий.
 * ===================================================================
 */