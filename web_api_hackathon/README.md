# Система мониторинга датчиков

Комплекс сервисов для сбора, хранения и визуализации телеметрии с Arduino/ESP32: FastAPI‑backend, PostgreSQL, React + Vite SPA и Nginx в роли reverse‑proxy.

## Архитектура

- **FastAPI (backend)** — REST API для приёма показаний, YOLO-детекции изображений, агрегации и выдачи данных.
- **PostgreSQL** — долговременное хранилище телеметрии.
- **React + Vite (frontend)** — одностраничная панель с карточками датчиков и графиками.
- **Nginx** — отдаёт статический фронт и проксирует API под `/api/`.

```
ESP32/Arduino → FastAPI → PostgreSQL
                          ↘ Nginx → React dashboard
```

## Быстрый старт (Docker Compose)

```bash
docker compose up --build
```

После сборки доступны сервисы:

- `http://localhost:8080/` — веб‑панель с графиками.
- `http://localhost:8080/api/v1/docs` — Swagger UI.
- `http://localhost:8080/api/v1/health` — проверка состояния.

> Backend считывает настройки из `backend/.env` (в репозитории есть пример `backend/.env.example`).

## Переменные окружения

`backend/.env`:

- `SQLALCHEMY_DATABASE_URI` — строка подключения к БД (по умолчанию `postgresql+asyncpg://postgres:postgres@db:5432/sensordb`).
- `BACKEND_CORS_ORIGINS` — список доменов, которым API разрешает CORS (через запятую).
- `DEFAULT_TIME_WINDOW_HOURS` — окно агрегации для `/sensors/summary` в часах.

`frontend/.env` (опционально):

- `VITE_API_BASE_URL` — базовый URL API, по умолчанию `/api/v1` (работает через Nginx‑прокси).

## Структура проекта

```
backend/
  app/
    api/                # роутеры FastAPI
    core/               # конфигурация
    crud/               # слой доступа к данным
    ml/                 # управление YOLO моделями и CLI
    db/                 # engine, Base, подготовка БД
    models/             # модели SQLAlchemy (Sensor, Reading)
    schemas/            # Pydantic‑схемы
    main.py             # точка входа FastAPI
  Dockerfile
  requirements.txt
frontend/
  src/                  # React‑компоненты и API‑клиент
  package.json
nginx/
  nginx.conf            # reverse proxy + SPA routing
  Dockerfile            # сборка фронта и nginx
```

## API (префикс `/api/v1`)

### Проверка состояния

```http
GET /health
→ {"status": "ok"}
```

### Каталог датчиков

```http
GET    /sensors
POST   /sensors {"name": "Pressure", "slug": "pressure", "unit": "kPa"}
PATCH  /sensors/{id}
DELETE /sensors/{id}
```

### Приём показаний

```http
POST /readings
{
  "sensor_slug": "temperature",
  "value": 24.6,
  "timestamp": "2024-03-10T12:00:00Z"
}

POST /readings/bulk
{
  "items": [
    {"sensor_slug": "temperature", "value": 24.6},
    {"sensor_slug": "humidity",    "value": 48.1}
  ]
}
```

### Получение данных и статистики

```http
GET /readings?sensor_slug=temperature&limit=200&sort=asc
GET /readings/latest?sensor_slug=temperature
GET /sensors/summary?hours=12
```

Ответ `/sensors/summary` включает последние значения, min/max/avg и количество измерений за выбранное окно (по умолчанию 24 часа).

### ML (YOLO-инференс)

```http
GET  /ml/models               # список доступных моделей
POST /ml/detect                # запустить детекцию (multipart/form-data)
```

Пример вызова `POST /ml/detect` (форм-data):

- `file`: изображение (`image/jpeg`, `image/png` и т.п.).
- `model_name` *(опционально)*: имя модели из `/ml/models`.
- `conf`, `iou` *(опционально)*: пороги уверенности и IoU.
- `return_image` *(булево)*: вернуть ли аннотированное изображение в base64.
- `apply_clahe`, `apply_invert` *(булево)*: предобработка изображения (аналогично тестовому скрипту).

## Web‑панель

- Карточки датчиков с последним значением, min/max и числом измерений.
- Интерактивный линейный график (`recharts`), обновление каждые 15 секунд.
- Таблица истории (до 200 последних точек) с форматированием времени и значений.
- Переключатель диапазона агрегации (6/12/24/48 часов).

## Локальная разработка без Docker

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# ML-экстра (YOLO, OpenCV, numpy) ставится отдельно, чтобы не тянуть гигабайты зависимостей, если детекция не нужна
pip install -r requirements-ml.txt
uvicorn app.main:app --reload
```

### Тестирование

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

Тесты используют отдельную SQLite-БД (`backend/tests/test.db`) и покрывают основные сценарии работы API: проверку здоровья, CRUD датчиков, приём и выборку показаний, валидацию пакетной загрузки.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Фронтенд ожидает API по адресу, указанному в `VITE_API_BASE_URL` (для разработки удобно `http://localhost:8000/api/v1`).

## Работа с БД

При старте backend автоматически создаются таблицы и базовый набор датчиков (`temperature`, `humidity`, `smoke`, `fire`, `vibration`). Список можно расширять в `app/db/init_db.py`.

## Отправка данных с микроконтроллера

Пример POST с ESP32 (Wi‑Fi + `HTTPClient`):

```cpp
http.begin(client, "http://<host>:8080/api/v1/readings");
http.addHeader("Content-Type", "application/json");
http.POST("{\"sensor_slug\":\"temperature\",\"value\":23.8}");
```

Для пакетной передачи используйте `/readings/bulk` и отправляйте массив измерений.

## Дополнительно

- Все зависимости backend перечислены в `requirements.txt`.
- ML-инструменты вынесены в `requirements-ml.txt` и подключаются по требованию (`pip install -r requirements-ml.txt`). В Docker-сборке можно передать `--build-arg INSTALL_ML_EXTRAS=true`, чтобы собрать образ с поддержкой YOLO.
- Для production стоит подключить мониторинг БД, метрики и ротацию логов Nginx.
- Возможные расширения: интеграция с Prometheus, авторизация токенами, WebSocket‑канал для live‑графиков.

## ML модели и хранение больших файлов

- Каталог `backend/app/ml/models` не версионируется: внутри лежит `.gitignore`, позволяющий держать веса (`*.pt`) только локально либо в Git LFS/облачном бакете.
- Рекомендуем хранить веса в Git LFS (`git lfs track "*.pt"`) или загружать их из внешнего хранилища скриптом при деплое. В репозитории можно оставить `README.md` с инструкциями и небольшие конфиги.
- Настройки по умолчанию читаются из `.env` (`ML_MODELS_DIR`, `ML_DEFAULT_MODEL`, `ML_CONF_THRESHOLD`, `ML_IOU_THRESHOLD`, `ML_APPLY_CLAHE`, `ML_APPLY_INVERT`).
- Для ручного теста предусмотрен CLI: `python -m app.ml.cli path/to/image.jpg --model my-model --return-image --output annotated.jpg`.

## Лицензия

Проект распространяется по лицензии MIT (см. `LICENSE`).
