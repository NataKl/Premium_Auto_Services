-- Переход admin_config: без JSON, поля services, budget, created_at, updated_at.
-- Выполнить от имени пользователя БД (например через psql или pgAdmin), база app_db.

BEGIN;

ALTER TABLE admin_config
  DROP COLUMN IF EXISTS services_json,
  DROP COLUMN IF EXISTS budget_range_json,
  DROP COLUMN IF EXISTS extra_ui_json;

ALTER TABLE admin_config
  ADD COLUMN IF NOT EXISTS services VARCHAR(512) NOT NULL DEFAULT '';

ALTER TABLE admin_config
  ADD COLUMN IF NOT EXISTS budget VARCHAR(255) NOT NULL DEFAULT '';

-- Если колонка created_at уже есть (повторный запуск), ошибки не будет с IF NOT EXISTS в PG15+
-- В PG < 15 для ADD COLUMN используйте проверку вручную.
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'admin_config' AND column_name = 'created_at'
  ) THEN
    ALTER TABLE admin_config
      ADD COLUMN created_at TIMESTAMPTZ NOT NULL DEFAULT NOW();
  END IF;
END $$;

DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'admin_config' AND column_name = 'updated_at'
  ) THEN
    ALTER TABLE admin_config
      ADD COLUMN updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW();
  END IF;
END $$;

COMMIT;
