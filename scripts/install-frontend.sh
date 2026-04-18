#!/bin/sh
# Только npm install во frontend/; лишние аргументы из командной строки игнорируются.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/frontend"
exec npm install
