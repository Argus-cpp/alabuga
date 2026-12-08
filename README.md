# Веб-приложение «Экспресс-расписание» с ИИ-помощником

Тестовое задание на позицию Fullstack-разработчика (Python + React).
Разработчик: **Чупин Олег Сергеевич**.

Приложение позволяет просматривать расписание занятий для студентов, управлять им (в режиме администратора) и задавать вопросы о занятиях встроенному ИИ-помощнику.

## 🚀 Быстрый старт (Docker)

Все компоненты (база данных, бэкенд, фронтенд и локальная LLM) запускаются одной командой через Docker Compose.

### 1. Требования
* Установленный и запущенный **Docker Desktop**.
* Свободное место на диске: ~5 ГБ (из них ~2 ГБ займет модель ИИ).
* Рекомендуется минимум 8 ГБ оперативной памяти (для комфортной работы).
* **Windows:** включенный WSL 2 (Docker Desktop обычно настраивает это автоматически).

### 2. Запуск проекта

1. Склонируйте репозиторий и перейдите в корневую папку (где лежит `docker-compose.yml`).
2. Создайте файл `.env` на основе примера (или просто скопируйте файл `.env.example` и переименуйте его в `.env`):

    cp .env.example .env

3. Запустите сборку и подъем контейнеров:

    docker-compose up -d --build

⏳ **Важно:** При первом запуске контейнер `ollama-pull` начнет скачивание языковой модели `qwen2.5:3b` (около 2 ГБ). Это может занять от 2 до 10 минут в зависимости от скорости интернета.
Следить за процессом скачивания можно командой:

    docker-compose logs -f ollama-pull

Дождитесь появления надписи `success`.

### 3. Адреса для доступа
* **Веб-интерфейс:** http://localhost:3000
* **Swagger API (документация):** http://localhost:8000/docs
* **pgAdmin (БД):** http://localhost:5050 (Логин: `admin@local.com`, Пароль: `admin`)

---

## 🧠 Использование ИИ-помощника

В правом нижнем углу интерфейса находится кнопка вызова чата. 
Вы можете задавать вопросы на естественном языке, например:
* *"Что у меня завтра в 9:00? Я из группы ИУ7-11Б."*
* *"Когда следующая пара у группы ИУ7-12Б?"*
* *"А в какой аудитории?"* (уточняющий вопрос, работает благодаря памяти диалога).

**Как это работает:** LLM (локальная модель Qwen 2.5) не выдумывает данные, а сама решает, какой инструмент вызвать (получение расписания, поиск ближайшего занятия или получение списка групп), запрашивает данные из PostgreSQL и на их основе формирует ответ.

---

## 👑 Режим администратора

По умолчанию интерфейс доступен только для чтения.
Чтобы получить доступ к управлению:
1. Нажмите кнопку **«Войти как администратор»** в правом верхнем углу.
2. В открывшемся окне нажмите **«Войти»** (пароль не требуется, это демонстрационный режим).
3. После входа станут доступны:
   * Кнопки добавления, редактирования и удаления занятий.
   * Кнопка **«Справочники»** для управления списком преподавателей и дисциплин.
   * Кнопка **«Выйти»** для возврата в режим чтения.

---

## 🏎️ Выбор модели ИИ и ускорение на GPU

По умолчанию в проекте используется модель **`qwen2.5:3b`**. Она легкая (~2 ГБ) и быстро работает даже на слабых машинах (особенно с включенным GPU).

### Если у вас мощный ПК и вы хотите более умную модель

Вы можете заменить модель на **`qwen2.5:7b`** (около 4.7 ГБ). Она дает более качественные ответы, но требует больше памяти (рекомендуется от 8 ГБ ОЗУ + видеопамять, если хотите полное ускорение).

Для этого:
1. Откройте `docker-compose.yml`.
2. В сервисе `backend` найдите `llm_model` и измените на `qwen2.5:7b`.
3. В сервисе `ollama-pull` измените `entrypoint` на `["ollama", "pull", "qwen2.5:7b"]`.
4. Перезапустите: `docker-compose up -d --build`.

### Ускорение на GPU NVIDIA

По умолчанию Ollama работает на CPU, что может делать ответы ИИ медленными. Если у вас есть видеокарта NVIDIA, вы можете включить аппаратное ускорение.

**Что нужно сделать:**

1. Убедитесь, что в Windows установлены актуальные драйверы NVIDIA и **NVIDIA Container Toolkit** (обычно уже включен в Docker Desktop с поддержкой WSL 2).
2. Откройте файл `docker-compose.yml`.
3. Найдите сервис `ollama` и добавьте в него блок `deploy`:

```yaml
  ollama:
    image: ollama/ollama:latest
    container_name: schedule-ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    restart: unless-stopped
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    healthcheck:
      test: ["CMD", "ollama", "list"]
      interval: 10s
      timeout: 5s
      retries: 10
      start_period: 30s
```

4. Перезапустите контейнеры:

    docker-compose up -d --build ollama

5. Проверьте, что GPU задействован:

    docker-compose logs ollama | Select-String "nvidia"

В логах должно быть упоминание найденной видеокарты. После этого генерация ответов займет доли секунды.

---

## 🏗️ Архитектура проекта

Проект реализован с использованием **луковой архитектуры (Onion Architecture)**.

* **`backend/app/domain/`** — Чистые бизнес-сущности (Lesson, Group и т.д.) без зависимостей от БД или фреймворков.
* **`backend/app/application/`** — Слой бизнес-логики (Use Cases, порты/интерфейсы, инструменты ИИ-агента).
* **`backend/app/infrastructure/`** — Реализация работы с БД (SQLAlchemy), миграции (Alembic), память диалога.
* **`backend/app/presentation/`** — FastAPI роутеры, Pydantic-схемы, Dependency Injection.
* **`frontend/`** — React + TypeScript + Material UI. Взаимодействие с бэкендом вынесено в отдельный слой `api/`.

**Стек технологий:**
* **Backend:** Python 3.11, FastAPI, SQLAlchemy (async), PostgreSQL 16, Alembic, Pydantic.
* **Frontend:** React 18, TypeScript, Vite, Material UI.
* **AI:** Ollama (Qwen 2.5), OpenAI SDK (tool calling).

---

## 🧪 Тестирование

Бэкенд покрыт unit-тестами (доменная логика, use cases и инструменты ИИ-агента). Тесты используют фейковые репозитории и не требуют запущенной базы данных.

Запуск тестов (локально в виртуальном окружении `venv`):

    cd backend
    pytest tests/ -v

Ожидаемый результат: **13 passed**.

---

## 📝 Примечание о разработке
В качестве улучшения отказоустойчивости можно запускать сразу несколько реплик каждого Docker-образа.
Это не рекомендуется делать для ИИ модели, так как иначе будет потребляться очень много ОЗУ и без мощной видеокарты упадет производительность.

При создании проекта активно использовался ИИ (DeepSeek) в качестве ассистента. Разработка была в PyCharm без встроенного ИИ. Весь сгенерированный код был тщательно проверен, протестирован и оптимизирован вручную. Особое внимание уделялось безопасности (изоляция слоев, валидация данных) и производительности запросов к базе данных.


СКРИНШОТЫ:
<img width="1867" height="930" alt="image" src="https://github.com/user-attachments/assets/c94379a5-847d-4cf1-9959-4f6e785ef824" />
<img width="1887" height="933" alt="image" src="https://github.com/user-attachments/assets/fe08716b-53bb-44cc-a9df-b6324779c334" />
<img width="1869" height="938" alt="image" src="https://github.com/user-attachments/assets/8ae11f1e-cbfd-4ca3-a180-32243e914e6a" />
<img width="1846" height="921" alt="image" src="https://github.com/user-attachments/assets/e18963b3-36ac-449c-b512-4f4b8c31b7f9" />
<img width="397" height="516" alt="image" src="https://github.com/user-attachments/assets/5145a3c5-30b6-45ed-a696-c4251b86d7c5" />
<img width="1487" height="921" alt="image" src="https://github.com/user-attachments/assets/3d5e5fed-0fcd-4ebb-93be-3b786723b74d" />
<img width="1871" height="925" alt="image" src="https://github.com/user-attachments/assets/a06a6182-09e1-4d2b-83cf-4ab4e8cbf4b8" />
<img width="1845" height="929" alt="image" src="https://github.com/user-attachments/assets/5a95cb1c-f180-4c8d-9b39-cdf2209fc96d" />
<img width="1280" height="727" alt="image" src="https://github.com/user-attachments/assets/32999b56-fc19-4d9b-9937-32460a4297e6" />




АДМИН-ПАНЕЛЬ:
<img width="1333" height="935" alt="image" src="https://github.com/user-attachments/assets/3cb65912-457c-495a-af82-1bb94687b349" />
<img width="1149" height="673" alt="image" src="https://github.com/user-attachments/assets/07eb7f70-c600-444b-bd00-c1175b995063" />
<img width="1329" height="775" alt="image" src="https://github.com/user-attachments/assets/1fed12d0-9a11-4065-ae0f-262a7e083407" />
<img width="1346" height="801" alt="image" src="https://github.com/user-attachments/assets/d83910f8-826b-4e9f-b6de-33e1c32dff53" />
<img width="1837" height="935" alt="image" src="https://github.com/user-attachments/assets/e6231fbd-819c-4480-bf77-e547ec413acc" />






