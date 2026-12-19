-- 待审核草稿
SELECT id, content_type, language, title, created_at
FROM content_drafts
WHERE status = 'REVIEW_REQUIRED'
ORDER BY created_at DESC;

-- 最近 7 天每日增长
SELECT metric_date, followers_total, new_followers, impressions, engagements
FROM growth_daily
WHERE metric_date >= CURRENT_DATE - INTERVAL '6 days'
ORDER BY metric_date;

-- 推文表现
SELECT * FROM v_post_performance
ORDER BY published_at DESC NULLS LAST;

-- 情报候选池
SELECT id, title, summary, verification_status, collected_at
FROM sources
WHERE verification_status IN ('VERIFIED','CLAIM')
ORDER BY collected_at DESC
LIMIT 20;
