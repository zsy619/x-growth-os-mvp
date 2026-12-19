-- Additive migration for existing X Growth OS databases.
-- Does not drop, rebuild, or overwrite existing tables or rows.

ALTER TABLE content_drafts
  ADD COLUMN IF NOT EXISTS visual_metadata JSONB NOT NULL DEFAULT '{}'::jsonb;

CREATE TABLE IF NOT EXISTS content_assets (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  draft_id UUID NOT NULL REFERENCES content_drafts(id) ON DELETE CASCADE,
  asset_type VARCHAR(40) NOT NULL DEFAULT 'IMAGE'
    CHECK (asset_type IN ('IMAGE','INFOGRAPHIC','THUMBNAIL','OTHER')),
  uri TEXT NOT NULL,
  alt_text TEXT,
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_content_assets_draft_id
  ON content_assets(draft_id, created_at DESC);

CREATE UNIQUE INDEX IF NOT EXISTS idx_publish_log_draft_id_unique
  ON publish_log(draft_id)
  WHERE draft_id IS NOT NULL;

CREATE TABLE IF NOT EXISTS schema_migrations (
  version TEXT PRIMARY KEY,
  applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE OR REPLACE FUNCTION enforce_content_draft_status_transition()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
  IF TG_OP = 'INSERT' THEN
    IF NEW.status NOT IN ('DRAFTED', 'REVIEW_REQUIRED') THEN
      RAISE EXCEPTION 'invalid initial content status: %', NEW.status
        USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
  END IF;

  IF NEW.status = OLD.status THEN
    RETURN NEW;
  END IF;

  IF OLD.status = 'DRAFTED' AND NEW.status IN ('REVIEW_REQUIRED', 'REJECTED') THEN
    RETURN NEW;
  ELSIF OLD.status = 'REVIEW_REQUIRED' AND NEW.status IN ('APPROVED', 'NEEDS_REVISION', 'REJECTED') THEN
    RETURN NEW;
  ELSIF OLD.status = 'NEEDS_REVISION' AND NEW.status IN ('REVIEW_REQUIRED', 'REJECTED') THEN
    RETURN NEW;
  ELSIF OLD.status = 'APPROVED' AND NEW.status = 'PUBLISHED' THEN
    RETURN NEW;
  END IF;

  RAISE EXCEPTION 'invalid content status transition: % -> %', OLD.status, NEW.status
    USING ERRCODE = '23514';
END;
$$;

DROP TRIGGER IF EXISTS trg_content_draft_status_transition ON content_drafts;
CREATE TRIGGER trg_content_draft_status_transition
BEFORE INSERT OR UPDATE OF status ON content_drafts
FOR EACH ROW
EXECUTE FUNCTION enforce_content_draft_status_transition();

CREATE OR REPLACE FUNCTION enforce_publish_requires_approved_draft()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
  draft_status VARCHAR(24);
BEGIN
  IF NEW.draft_id IS NULL THEN
    RAISE EXCEPTION 'publication requires draft_id'
      USING ERRCODE = '23514';
  END IF;

  SELECT status INTO draft_status
  FROM content_drafts
  WHERE id = NEW.draft_id;

  IF draft_status IS NULL THEN
    RAISE EXCEPTION 'publication draft not found: %', NEW.draft_id
      USING ERRCODE = '23503';
  END IF;

  IF draft_status <> 'APPROVED' THEN
    RAISE EXCEPTION 'publication requires APPROVED draft, current status: %', draft_status
      USING ERRCODE = '23514';
  END IF;

  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_publish_requires_approved_draft ON publish_log;
CREATE TRIGGER trg_publish_requires_approved_draft
BEFORE INSERT ON publish_log
FOR EACH ROW
EXECUTE FUNCTION enforce_publish_requires_approved_draft();
