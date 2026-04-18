# Фронтенд Warm Leads

## Установка и сборка (выполните у себя локально)

```bash
cd docker-stack/frontend
npm install
npm run build
```

Готовые файлы появятся в **`dist/`**.

## Выложить на сайт (Nginx в docker-stack)

В `docker-compose.yml` смонтирован каталог **`frontend/dist`**. Достаточно собрать фронт и пересоздать контейнер Nginx (подхватит новые файлы):

```bash
cd docker-stack/frontend
npm install
npm run build
cd ..
docker compose up -d --force-recreate nginx
```

Дополнительно копировать в `nginx/html` **не нужно** (если только вы сами не отдаёте статику без Docker).

Опционально: `npm run deploy:nginx` — копирует `dist` в `nginx/html` для ручной раздачи без тома `frontend/dist`.

## Разработка с hot-reload

```bash
npm run dev
```

Запросы `/api` и `/health` проксируются на `http://127.0.0.1:80` — поднимите стек `docker compose up` заранее.

