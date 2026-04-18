#!/bin/sh
# Сборка SPA в frontend/dist (Nginx монтирует её) и пересборка/перезапуск backend.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/frontend"
npm run build
cd "$ROOT"
docker compose --env-file .env build backend
docker compose --env-file .env up -d --no-deps backend
echo "Готово: статика в frontend/dist, контейнер backend обновлён."
