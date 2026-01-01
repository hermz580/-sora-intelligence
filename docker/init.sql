-- Initialize database for Sora Intelligence System
-- This script runs when the PostgreSQL container starts for the first time

-- Create extensions if they don't exist
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_videos_creator_id ON videos(creator_id);
CREATE INDEX IF NOT EXISTS idx_videos_engagement_rate ON videos(engagement_rate);
CREATE INDEX IF NOT EXISTS idx_videos_scraped_at ON videos(scraped_at);
CREATE INDEX IF NOT EXISTS idx_videos_view_count ON videos(view_count);
CREATE INDEX IF NOT EXISTS idx_videos_like_count ON videos(like_count);

CREATE INDEX IF NOT EXISTS idx_creators_handle ON creators(handle);
CREATE INDEX IF NOT EXISTS idx_creators_rank_score ON creators(rank_score);
CREATE INDEX IF NOT EXISTS idx_creators_contact_status ON creators(contact_status);

CREATE INDEX IF NOT EXISTS idx_outreach_log_creator_id ON outreach_log(creator_id);
CREATE INDEX IF NOT EXISTS idx_outreach_log_sent_at ON outreach_log(sent_at);
CREATE INDEX IF NOT EXISTS idx_outreach_log_response_status ON outreach_log(response_status);

CREATE INDEX IF NOT EXISTS idx_style_tags_video_id ON style_tags(video_id);
CREATE INDEX IF NOT EXISTS idx_style_tags_tag ON style_tags(tag);

CREATE INDEX IF NOT EXISTS idx_trends_trend_type ON trends(trend_type);
CREATE INDEX IF NOT EXISTS idx_trends_trend_value ON trends(trend_value);
CREATE INDEX IF NOT EXISTS idx_trends_last_seen ON trends(last_seen);

-- Insert sample data for testing (optional)
-- This can be removed in production

-- Sample creators
INSERT INTO creators (handle, profile_url, total_videos, total_views, total_engagement, avg_engagement_rate, rank_score, contact_status) VALUES 
('creatorexample1', 'https://sora.com/@creatorexample1', 15, 15000, 1200, 0.08, 85.5, 'not_contacted'),
('amazingcreator', 'https://sora.com/@amazingcreator', 25, 45000, 3600, 0.12, 92.3, 'contacted'),
('sorawizard', 'https://sora.com/@sorawizard', 8, 8000, 640, 0.07, 72.1, 'not_contacted')
ON CONFLICT (handle) DO NOTHING;

-- Sample videos (linked to creators above)
INSERT INTO videos (video_id, url, title, description, prompt, creator_id, view_count, like_count, comment_count, share_count, duration_seconds, aspect_ratio, resolution, engagement_rate) VALUES 
('vid123456', 'https://sora.com/v/vid123456', 'Amazing Landscape Animation', 'Beautiful animated landscape created with Sora', 'A cinematic landscape with mountains and rivers, animated, 4K quality', 1, 1200, 96, 12, 8, 15.5, '16:9', '1080p', 0.08),
('vid789012', 'https://sora.com/v/vid789012', 'Urban Cityscape', 'Dynamic city scene with moving elements', 'Busy city street at night, neon lights, people walking, cinematic', 2, 3400, 272, 34, 17, 12.3, '16:9', '1080p', 0.12),
('vid345678', 'https://sora.com/v/vid345678', 'Abstract Art Motion', 'Colorful abstract patterns in motion', 'Abstract geometric patterns flowing and transforming, vibrant colors', 3, 800, 56, 7, 4, 8.7, '1:1', '720p', 0.07)
ON CONFLICT (video_id) DO NOTHING;

-- Grant permissions (if needed for specific users)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO sora_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO sora_user;