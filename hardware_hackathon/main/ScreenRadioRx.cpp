#include "ScreenRadioRx.h"
#include <stdio.h>

void ScreenRadioRx::logHex24(const char* tag, uint32_t v, uint8_t bits) {
  char buf[9];
  snprintf(buf, sizeof(buf), "%06lX", (unsigned long)(v & 0xFFFFFFUL));
  Serial.print(tag); Serial.print(" v=0x"); Serial.print(buf);
  Serial.print(" bits="); Serial.println(bits);
}

void ScreenRadioRx::printPair(LiquidCrystal_I2C& lcd, const char* l2, float v) {
  char L0 = l2 && l2[0] ? l2[0] : 'N';
  char L1 = l2 && l2[1] ? l2[1] : 'T';
  char nb[10]; dtostrf(v, 0, 1, nb);
  lcd.print(L0); lcd.print(L1); lcd.print(':'); lcd.print(nb); lcd.print(' ');
}

void ScreenRadioRx::renderAll(LiquidCrystal_I2C& lcd) {
  lcd.clear();
  lcd.setCursor(0,0);
  printPair(lcd, "T", _temp);
  printPair(lcd, "N", _noise);
  lcd.setCursor(0,1);
  printPair(lcd, "V", _vibro);
  lcd.print("R:"); lcd.print(_okCnt); lcd.print('/'); lcd.print(_badCnt);
}

/** IScreen */
void ScreenRadioRx::onEnter(LiquidCrystal_I2C& lcd) {
  renderAll(lcd);
  Serial.println(F("[RF] ScreenRadioRx enter"));
}

void ScreenRadioRx::onKey(LiquidCrystal_I2C& lcd, const KeyEvent& ev) {
  if (ev.edge != KE_PRESS) return;

  if (ev.code == KC_S2) {
    sendTestPackets();
    renderAll(lcd);
  } else if (ev.code == KC_S3) {
    // сброс
    _temp=_noise=_vibro=0.0f; _rxCnt=_okCnt=_badCnt=_txCnt=0;
    Serial.println(F("[RF] counters reset"));
    renderAll(lcd);
  }
}

void ScreenRadioRx::onTick(LiquidCrystal_I2C& lcd) {
  if (_dirty) {
    renderAll(lcd);
    _dirty = false;
  }
}

void ScreenRadioRx::processPacket(uint32_t v, uint8_t bits) {
  _rxCnt++;
  logHex24("[RF][RX]", v, bits);

  // Защита от эха собственного пакета: если получили пакет, который мы сами недавно отправили,
  // и время с момента отправки < 700 ms, пропускаем его как self-echo.
  if (v == _lastSentPkt && (millis() - _lastSentMs) < 700) {
    Serial.println(F("[RF] Ignored self-echo"));
    return;
  }

  bool ok = false;
  if (bits == 24) {
    uint8_t k,s; uint16_t d;
    ok = Radio433::unpack(v, k, s, d);
    if (ok) {
      float val = (s==0) ? (float)d : ((float)d / powf(10.0f, s));
      switch (k) {
        case 1: _temp = val; Serial.print(F("[RF] TEMP=")); Serial.println(val,1); break;
        case 2: _noise = val; Serial.print(F("[RF] NOISE=")); Serial.println(val,1); break;
        case 3: _vibro = val; Serial.print(F("[RF] VIBRO=")); Serial.println(val,1); break;
        default:
          Serial.print(F("[RF] KEY=")); Serial.println(k);
          break;
      }
      _okCnt++;
      // render придется вызывать извне (мы не держим lcd тут), но если экран активен — onTick/onEnter вызовут renderAll.
    }
    _dirty = true;   // попросим onTick перерисовать экран (если он активен)
  }

  if (!ok) {
    _badCnt++;
    Serial.println(F("[RF] BAD pkt (CRC/len)"));
  }

  // Эхо: отправим обратно тот же пакет, но не сразу, а с небольшой задержкой/защитой.
  // Сначала проверим, что это не наша собственная передача (см. выше).
  // Для простоты: отправляем одно повторение, и помечаем как lastSent
  if (ok) {
    // Отправим пакет обратно (echo)
    _radio.sendRaw(v, 24, 2, 10);
    _lastSentPkt = v;
    _lastSentMs = millis();
    _txCnt++;
    Serial.println(F("[RF] ECHO sent"));
  }
}

void ScreenRadioRx::sendTestPackets() {
  // Простые тестовые полезные нагрузки: ключи 1..3
  auto pack = [](uint8_t key, float f)->uint32_t {
    int scale = 1;
    int val = (int)roundf(f * 10.0f);
    return Radio433::pack(key, scale, (uint16_t)constrain(val, 0, 0x0FFF));
  };

  float t = 20.0f + (_txCnt % 50) * 0.1f;
  float n = 30.0f + (_txCnt % 30) * 0.1f;
  float v =  5.0f + (_txCnt % 20) * 0.1f;

  uint32_t p1 = pack(1, t);
  uint32_t p2 = pack(2, n);
  uint32_t p3 = pack(3, v);

  // Отправляем и помечаем последний отправленный набор (берём p1 как маркер)
  _radio.sendRaw(p1, 24, 3, 12);
  _radio.sendRaw(p2, 24, 3, 12);
  _radio.sendRaw(p3, 24, 3, 12);

  _lastSentPkt = p1;
  _lastSentMs = millis();
  _txCnt += 3;

  logHex24("[RF][TX] P1", p1, 24);
  logHex24("[RF][TX] P2", p2, 24);
  logHex24("[RF][TX] P3", p3, 24);
}
