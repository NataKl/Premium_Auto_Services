#!/usr/bin/env bash
# Создание пользователя для локального Docker Registry (htpasswd).
# См. README-registry.txt в этой же папке.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HTPASSWD_FILE="${SCRIPT_DIR}/htpasswd"
STACK_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"

usage() {
  cat <<EOF
Usage: $(basename "$0") [--append] <login> [password]

  --append, -a   Добавить пользователя к существующему ${HTPASSWD_FILE##*/}
                 (по умолчанию файл перезаписывается одной записью).

  password       Если не указан, пароль запрашивается скрыто (рекомендуется).

После создания пользователя перезапустите registry:
  cd ${STACK_DIR}
  docker compose --env-file .env up -d registry
EOF
}

APPEND=false
while [[ $# -gt 0 ]]; do
  case "$1" in
    --append|-a) APPEND=true; shift ;;
    -h|--help) usage; exit 0 ;;
    *) break ;;
  esac
done

if [[ $# -lt 1 ]] || [[ $# -gt 2 ]]; then
  usage >&2
  exit 1
fi

LOGIN="$1"
PASSWORD="${2:-}"

if [[ -z "${LOGIN// }" ]]; then
  echo "Ошибка: логин не может быть пустым." >&2
  exit 1
fi

if [[ -z "${PASSWORD}" ]]; then
  read -r -s -p "Пароль: " PASSWORD
  echo
  read -r -s -p "Пароль ещё раз: " PASSWORD2
  echo
  if [[ "${PASSWORD}" != "${PASSWORD2}" ]]; then
    echo "Ошибка: пароли не совпадают." >&2
    exit 1
  fi
fi

if [[ -z "${PASSWORD}" ]]; then
  echo "Ошибка: пароль не может быть пустым." >&2
  exit 1
fi

mkdir -p "${SCRIPT_DIR}"

line="$(docker run --rm --entrypoint htpasswd httpd:2 -Bbn "${LOGIN}" "${PASSWORD}")"

if [[ "${APPEND}" == true ]]; then
  echo "${line}" >> "${HTPASSWD_FILE}"
else
  echo "${line}" > "${HTPASSWD_FILE}"
fi

chmod 600 "${HTPASSWD_FILE}"

echo "Готово: запись для «${LOGIN}» записана в ${HTPASSWD_FILE}"
echo "Перезапустите registry: cd ${STACK_DIR} && docker compose --env-file .env up -d registry"
