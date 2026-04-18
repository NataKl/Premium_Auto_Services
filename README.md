# Warm Leads — Docker-стек

Полноценное приложение: **React (Vite) SPA**, **FastAPI backend**, **PostgreSQL** для заявок и настроек. Единая точка входа — **Nginx** (статика + прокси API). Дополнительно в compose: **pgAdmin**, **Docker Registry**, **Watchtower**. Имя проекта Compose: `warm-leads-stack`.

## Архитектура приложения

| Слой | Технологии | Роль |
|------|------------|------|
| **Фронтенд** | React 18, TypeScript, Vite, React Router | Публичная форма заявки (`/`), панель администратора (`/admin`) |
| **Бэкенд** | FastAPI (Python 3.12), SQLAlchemy 2.x, Uvicorn | REST API под префиксом `/api`, документация `/docs` |
| **БД** | PostgreSQL 16 | Постоянное хранение: заявки, поведение формы, строки настроек услуг/бюджета |

Статика собирается в **`frontend/dist`** и монтируется в Nginx как корень сайта. Бэкенд **не** публикует порт наружу: доступ только из сети Docker; снаружи запросы идут через **`http://<хост>/api/...`**.

## Состав сервисов Docker

| Сервис | Назначение |
|--------|------------|
| **nginx** | Раздача SPA из `./frontend/dist`, прокси `/api/` и `/health` на backend, прокси `/pgadmin/` на pgAdmin. Порт наружу: `HTTP_PORT` (по умолчанию 80). |
| **backend** | Сборка из `./backend`, переменная `DATABASE_URL` → PostgreSQL. |
| **postgres** | База данных. Порт 5432 **не** публикуется наружу. Том **`postgres_data`** — здесь живут все таблицы приложения. |
| **pgadmin** | Веб-интерфейс к PostgreSQL. Том `pgadmin_data`. |
| **registry** | Локальный Docker Registry (опционально). Порт: `REGISTRY_PORT`. |
| **watchtower** | Автообновление образов (опционально). |

## Данные в PostgreSQL

При старте backend создаёт таблицы через `Base.metadata.create_all` (если их ещё нет). Основные сущности:

| Таблица / область | Назначение |
|-------------------|------------|
| **`lead_application`** | Заявки с публичной формы (контакты, бизнес, задача, бюджет и т.д.). |
| **`lead_behavior`** | События поведения на форме (метрики), привязка к заявке. |
| **`admin_config`** | Строки настроек: поля **`services`** и **`budget`** (текст в ячейке; несколько значений в одной ячейке можно разделять `;`, `|` или переводом строки). Список услуг и варианты бюджета для формы собираются **со всех строк** таблицы. |

Данные сохраняются в томе **`postgres_data`**. Команда `docker compose down` **не** удаляет том — БД сохраняется. Удаление тома вручную (`docker volume rm ...`) приведёт к потере данных.

## API (через Nginx)

Базовый префикс: **`/api`**.

| Метод и путь | Описание |
|--------------|----------|
| `GET /health` | Проверка живости backend |
| `GET /api/public/lead-ui-options` | Публичные опции для формы: услуги и бюджеты из `admin_config` (без авторизации) |
| `POST /api/leads/` | Создание заявки |
| `POST /api/lead-behavior/` | Сохранение метрик поведения |
| `GET/POST/PATCH/DELETE /api/admin-config/...` | CRUD настроек (используется админкой; при необходимости ограничьте доступ на уровне Nginx или приложения) |

Интерактивная документация: **`http://<хост>/docs`** (Swagger).

## Требования

- Docker Engine и **Docker Compose** v2
- Файл **`.env`** в корне `docker-stack`
- Для сборки фронта: **Node.js** и **npm** (на машине разработчика или CI)

## Быстрый старт

```bash
cd docker-stack
# Создайте .env (см. таблицу переменных ниже)

docker compose --env-file .env up -d
docker compose ps
```

Соберите фронтенд и при необходимости обновите backend:

```bash
# из каталога docker-stack
npm run install:frontend   # один раз: зависимости во frontend/
npm run build              # сборка в frontend/dist — Nginx сразу отдаёт новую статику

# пересборка образа backend после изменений в backend/
docker compose --env-file .env build backend
docker compose --env-file .env up -d --no-deps backend
```

Одной командой (сборка SPA + образ и перезапуск backend):

```bash
npm run deploy
```

Остановка контейнеров (тома БД не трогаются):

```bash
docker compose down
```

## Переменные окружения (`.env`)

| Переменная | Описание |
|------------|----------|
| `HTTP_PORT` | Порт Nginx (HTTP). |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Учётные данные и имя БД при **первой** инициализации тома `postgres_data`. |
| `PGADMIN_EMAIL`, `PGADMIN_PASSWORD` | Вход в pgAdmin. |
| `REGISTRY_PORT` | Порт Registry на хосте. |
| `REGISTRY_HTTP_SECRET` | Секрет Registry (например: `openssl rand -hex 32`). |

Backend в контейнере получает **`DATABASE_URL`** из compose (подстановка `POSTGRES_*`), локальная разработка может использовать `backend/.env` с `database_url` (см. `app/core/config.py`).

**Важно про PostgreSQL:** значения `POSTGRES_*` применяются при **пустом** томе `postgres_data`. Смена строк в `.env` не пересоздаёт пользователей в уже существующем кластере без ручного вмешательства или удаления тома (с потерей данных).

## Доступ из браузера

- **Клиентское приложение:** `http://<хост>/` — SPA из `frontend/dist`
- **Админ-страница (в текущей версии без отдельной авторизации):** `http://<хост>/admin`
- **pgAdmin:** `http://<хост>/pgadmin/`

Подключение к БД из pgAdmin: **Host** `postgres`, **Port** `5432`, пользователь и база — из вашего `POSTGRES_*`.

## Nginx

Конфигурация: `nginx/conf.d/default.conf`.

- Статика: `location ^~ /assets/` и `location /` с `try_files` для SPA
- **`location /api/`** и **`/health`** — прокси на `backend:8000`
- Редирект `/pgadmin` → `/pgadmin/`, прокси на pgAdmin

## Разработка фронтенда

```bash
cd docker-stack
npm run install:frontend
npm run dev    # Vite, порт 5173; /api проксируется на 127.0.0.1:80 — стек должен быть запущен
```

Подробнее: `frontend/README.md`.

## Docker Registry

1. Пользователь для `docker login` хранится в `registry/auth/htpasswd`.

**Ручное создание (см. также `registry/auth/README-registry.txt`):**

```bash
mkdir -p registry/auth
docker run --rm --entrypoint htpasswd httpd:2 -Bbn ЛОГИН 'ПАРОЛЬ' > registry/auth/htpasswd
chmod 600 registry/auth/htpasswd
```

**Скрипт:**

```bash
cd registry/auth
./create-user.sh ЛОГИН
./create-user.sh --append ДРУГОЙ_ЛОГИН
```

После изменения `htpasswd`: `docker compose --env-file .env up -d registry`.

Проверка: `http://<хост>:<REGISTRY_PORT>/v2/` — при авторизации без логина возможен ответ **401** (нормально). Для HTTP без TLS на клиенте Docker см. `README-registry.txt`.

## Watchtower

Если Watchtower падает из‑за старого API-клиента Docker: `docker compose pull watchtower && docker compose up -d watchtower`.

## Структура каталога

```
docker-stack/
├── docker-compose.yml
├── package.json           # npm run build, deploy, dev (обёртки над frontend/)
├── scripts/               # frontend.sh, deploy-stack.sh, install-frontend.sh
├── .env                   # не коммитьте секреты
├── README.md
├── frontend/              # React + Vite → сборка в dist/
├── backend/               # FastAPI приложение (Dockerfile)
├── nginx/
│   └── conf.d/default.conf
└── registry/
    └── auth/
```

## Полезные команды

```bash
docker compose exec nginx nginx -t
docker compose exec nginx nginx -s reload

docker compose logs -f backend
docker compose logs -f postgres
docker compose logs -f pgadmin

curl -s http://127.0.0.1/api/public/lead-ui-options
curl -s http://127.0.0.1/health
```
