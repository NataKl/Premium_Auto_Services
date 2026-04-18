-- lead_behavior: JSONB → TEXT (button_clicks, cursor_hover, aggregated_metrics, tech_info).

BEGIN;

ALTER TABLE lead_behavior ADD COLUMN IF NOT EXISTS button_clicks TEXT;
ALTER TABLE lead_behavior ADD COLUMN IF NOT EXISTS cursor_hover TEXT;
ALTER TABLE lead_behavior ADD COLUMN IF NOT EXISTS aggregated_metrics TEXT;
ALTER TABLE lead_behavior ADD COLUMN IF NOT EXISTS tech_info TEXT;

DO $$
BEGIN
  IF EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_schema = 'public' AND table_name = 'lead_behavior' AND column_name = 'button_clicks_json'
  ) THEN
    UPDATE lead_behavior SET
      button_clicks = COALESCE(button_clicks, button_clicks_json::text),
      cursor_hover = COALESCE(cursor_hover, cursor_hover_json::text),
      aggregated_metrics = COALESCE(aggregated_metrics, aggregated_metrics_json::text),
      tech_info = COALESCE(tech_info, tech_info_json::text);
    ALTER TABLE lead_behavior DROP COLUMN button_clicks_json;
    ALTER TABLE lead_behavior DROP COLUMN cursor_hover_json;
    ALTER TABLE lead_behavior DROP COLUMN aggregated_metrics_json;
    ALTER TABLE lead_behavior DROP COLUMN tech_info_json;
  END IF;
END $$;

COMMIT;
