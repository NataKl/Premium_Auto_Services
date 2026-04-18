#!/bin/sh
# Запуск команд во frontend/ без проброса лишних аргументов из корня (например «npm run build в /path»).
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/frontend"
case "$1" in
  build) exec npm run build ;;
  dev) exec npm run dev ;;
  preview) exec npm run preview ;;
  *)
    echo "Usage: $0 build|dev|preview" >&2
    exit 1
    ;;
esac
