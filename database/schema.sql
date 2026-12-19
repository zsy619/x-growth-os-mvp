CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS sources (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source_url TEXT NOT NULL UNIQUE,
  source_type VARCHAR(40) NOT NULL,
  title TEXT,
  author TEXT,
  published_at TIMESTAMPTZ,
  collected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  raw_excerpt TEXT,
  topic_tags TEXT[] NOT NULL DEFAULT '{}',
  verification_status VARCHAR(24) NOT NULL DEFAULT 'UNVERIFIED'
    CHECK (verification_status IN ('UNVERIFIED','VERIFIED','CLAIM','OPINION','REJECTED')),
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS research_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source_id UUID REFERENCES sources(id) ON DELETE SET NULL,
  title TEXT NOT NULL,
  summary TEXT NOT NULL,
  problem_solved TEXT,
  technical_notes TEXT,
  use_cases TEXT,
  limitations TEXT,
  license_notes TEXT,
  relevance_score SMALLINT CHECK (relevance_score BETWEEN 1 AND 5),
  timeliness_score SMALLINT CHECK (timeliness_score BETWEEN 1 AND 5),
  verification_score SMALLINT CHECK (verification_score BETWEEN 1 AND 5),
  audience_score SMALLINT CHECK (audience_score BETWEEN 1 AND 5),
  status VARCHAR(24) NOT NULL DEFAULT 'DISCOVERED'
    CHECK (status IN ('DISCOVERED','RESEARCHED','APPROVED','REJECTED','BLOCKED')),
  checked_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS content_drafts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  research_item_id UUID REFERENCES research_items(id) ON DELETE SET NULL,
  content_type VARCHAR(24) NOT NULL
    CHECK (content_type IN ('SHORT_POST','THREAD','PROJECT_CARD','WEEKLY_DIGEST')),
  language VARCHAR(8) NOT NULL CHECK (language IN ('zh','en')),
  title TEXT,
  body TEXT NOT NULL,
  source_urls TEXT[] NOT NULL DEFAULT '{}',
  visual_brief TEXT,
  quality_score SMALLINT CHECK (quality_score BETWEEN 1 AND 100),
  status VARCHAR(24) NOT NULL DEFAULT 'DRAFTED'
    CHECK (status IN ('DRAFTED','REVIEW_REQUIRED','NEEDS_REVISION','APPROVED','PUBLISHED','REJECTED')),
  reviewer_notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS publish_log (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  draft_id UUID REFERENCES content_drafts(id) ON DELETE SET NULL,
  platform_post_id TEXT,
  post_url TEXT,
  published_at TIMESTAMPTZ,
  language VARCHAR(8),
  impressions BIGINT,
  engagements BIGINT,
  likes BIGINT,
  reposts BIGINT,
  replies BIGINT,
  profile_visits BIGINT,
  follows BIGINT,
  data_source VARCHAR(24) DEFAULT 'MANUAL'
    CHECK (data_source IN ('MANUAL','OFFICIAL_API','CSV_IMPORT')),
  notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS growth_daily (
  metric_date DATE PRIMARY KEY,
  followers_total BIGINT,
  new_followers BIGINT,
  impressions BIGINT,
  engagements BIGINT,
  profile_visits BIGINT,
  posts_published INTEGER,
  data_source VARCHAR(24) DEFAULT 'MANUAL',
  notes TEXT,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_tasks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  task_type VARCHAR(60) NOT NULL,
  assigned_agent VARCHAR(80) NOT NULL,
  title TEXT NOT NULL,
  input_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
  output_path TEXT,
  status VARCHAR(24) NOT NULL DEFAULT 'PENDING'
    CHECK (status IN ('PENDING','RUNNING','DONE','NEEDS_REVIEW','FAILED','BLOCKED')),
  result_summary TEXT,
  error_message TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  started_at TIMESTAMPTZ,
  completed_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_sources_collected_at ON sources(collected_at DESC);
CREATE INDEX IF NOT EXISTS idx_sources_tags ON sources USING GIN(topic_tags);
CREATE INDEX IF NOT EXISTS idx_research_status ON research_items(status, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_drafts_status ON content_drafts(status, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON agent_tasks(status, created_at DESC);

CREATE OR REPLACE VIEW v_post_performance AS
SELECT
  p.id,
  p.post_url,
  p.published_at,
  p.language,
  p.impressions,
  p.engagements,
  CASE WHEN p.impressions > 0
    THEN ROUND((p.engagements::numeric / p.impressions) * 100, 2)
    ELSE NULL END AS engagement_rate_pct,
  p.profile_visits,
  p.follows,
  CASE WHEN p.profile_visits > 0
    THEN ROUND((p.follows::numeric / p.profile_visits) * 100, 2)
    ELSE NULL END AS follow_conversion_pct
FROM publish_log p;
