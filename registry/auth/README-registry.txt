Файл htpasswd обязателен для docker login.

1) Создайте пользователя и пароль для Registry (одна строка в файле htpasswd):

   mkdir -p registry/auth
   docker run --rm --entrypoint htpasswd httpd:2 -Bbn ВАШ_ЛОГИН 'ВАШ_НАДЁЖНЫЙ_ПАРОЛЬ' > registry/auth/htpasswd

2) Права:
   chmod 600 registry/auth/htpasswd

3) Запуск compose и вход:
   docker compose --env-file .env up -d registry
   docker login ВАШ_IP_ИЛИ_ДОМЕН:5000

HTTP без TLS: на машине, с которой пушите, в /etc/docker/daemon.json (Linux) или Docker Desktop → Settings:

   "insecure-registries": ["ВАШ_IP:5000"]

Перезапуск Docker. Для продакшена лучше поставить reverse-proxy с Let's Encrypt (HTTPS) перед Registry
и убрать insecure-registries.
