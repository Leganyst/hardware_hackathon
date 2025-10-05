# Hackathon Sensor Platform

Комплекс для мониторинга промышленного стенда: включает FastAPI/React веб‑часть, устройства на Arduino/ESP32 с LCD+клавиатурой, а также STL‑модели корпуса. Репозиторий служит единой точкой для команды hardware и web.

## Структура

- `web_api_hackathon/` — бэкенд на FastAPI + фронтенд на React с графиками, Docker‑окружение и Nginx.
- `hardware_hackathon/` — прошивка Arduino с меню на LCD 16×2 и 4×4 клавиатурой, поддержкой 433 МГц канала.
- `models3d/` — 3D‑модели (STL) корпуса и крышки для печати.

## Web API (папка `web_api_hackathon`)

### Архитектура

- **FastAPI backend** принимает показания датчиков, выдаёт агрегированную статистику и предоставляет YOLO‑детекцию изображений.
- **PostgreSQL** хранит телеметрию.
- **React + Vite фронтенд** показывает карточки датчиков, графики и историю.
- **Nginx** отдаёт SPA и проксирует API на `/api/`.

### Запуск через Docker Compose

```bash
cd web_api_hackathon
docker compose up --build
```

После поднятия сервисов:

- `http://localhost:8080/` — веб‑панель.
- `http://localhost:8080/api/v1/docs` — Swagger UI.
- `http://localhost:8080/api/v1/health` — ping.

### Локальная разработка

```bash
cd web_api_hackathon/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# опционально для YOLO
pip install -r requirements-ml.txt
uvicorn app.main:app --reload

# во втором терминале
cd ../frontend
npm install
npm run dev
```

API слушает `http://localhost:8000/api/v1`, фронтенд проксирует запросы согласно `VITE_API_BASE_URL`.

### ML / YOLO

- Весовые файлы кладутся в `backend/app/ml/models` (каталог не коммитится; используйте Git LFS или внешнее хранилище).
- CLI для локальной проверки: `python -m app.ml.cli image.jpg --model my-model --return-image --output annotated.jpg`.
- Для Docker‑образа ML‑зависимости включаются флагом `--build-arg INSTALL_ML_EXTRAS=true`.

## Hardware (папка `hardware_hackathon`)

### Назначение

Мини‑фреймворк для Arduino UNO/Nano: управление LCD 16×2 по I²C, матричной клавиатурой 4×4 и меню, отображение показаний, интеграция радиоканала 433 МГц.

### Возможности

- Менеджер экранов `DisplayUI` с циклическим листанием.
- Стартовый экран 4× «метка:значение», дерево меню и детальные экраны датчиков.
- Обработка клавиатуры S1..S16 (антидребезг 20 мс).
- Пример приёма пакетов по 433 МГц (`Radio433`, `ScreenRadioRx`).
- Код без динамического выделения памяти и класса `String`.

### Аппаратные подключения (пример из `main.ino`)

```cpp
const uint8_t COL_PINS[4] = {3, 4, 5, 6};   // C1..C4
const uint8_t ROW_PINS[4] = {8, 7, 9, 10};  // R1..R4
constexpr uint8_t LCD_ADDR = 0x27;
constexpr uint8_t RF_TX_PIN = 11;           // 433 МГц TX (опция)
constexpr uint8_t RF_RX_PIN = 2;            // 433 МГц RX (INT0)
```

Зависимости: `LiquidCrystal_I2C`, `RCSwitch` (опция). Установите через Arduino IDE → «Управлять библиотеками». Подробная документация лежит в `hardware_hackathon/main/readme.md`.

## 3D‑модели

Каталог `models3d/` содержит STL‑файлы корпуса (`OsnovTelo.stl`) и крышки (`Kryska.stl`) для быстрой печати и монтажа электроники.

## Workflow и хранение весов

- Не коммитьте большие ML‑модели: каталог `backend/app/ml/models` содержит `.gitignore`.
- При необходимости используйте Git LFS (`git lfs track "*.pt"`) либо скрипт загрузки из облака перед деплоем.
- Для аппаратной части держите схемы/фото рядом с прошивкой либо добавьте ссылки в Wiki.

## Лицензия

Проект распространяется по MIT License. См. `web_api_hackathon/LICENSE`.

