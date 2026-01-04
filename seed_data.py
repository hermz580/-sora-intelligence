import logging
from datetime import datetime
from models.database import create_session, init_database
from models.database import Creator, Video, Trend, StyleTag

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def seed():
    session = create_session()
    try:
        # Check if we already have data
        if session.query(Creator).count() > 0:
            logger.info("Database already seeded. Skipping.")
            return

        logger.info("Seeding database with sample data...")

        # Sample creators
        creators = [
            Creator(handle='creatorexample1', profile_url='https://sora.com/@creatorexample1', 
                    total_videos=15, total_views=15000, total_engagement=1200, 
                    avg_engagement_rate=0.08, rank_score=85.5, contact_status='not_contacted'),
            Creator(handle='amazingcreator', profile_url='https://sora.com/@amazingcreator', 
                    total_videos=25, total_views=45000, total_engagement=3600, 
                    avg_engagement_rate=0.12, rank_score=92.3, contact_status='contacted'),
            Creator(handle='sorawizard', profile_url='https://sora.com/@sorawizard', 
                    total_videos=8, total_views=8000, total_engagement=640, 
                    avg_engagement_rate=0.07, rank_score=72.1, contact_status='not_contacted')
        ]
        session.add_all(creators)
        session.commit()

        # Get creators back with IDs
        c1 = session.query(Creator).filter_by(handle='creatorexample1').first()
        c2 = session.query(Creator).filter_by(handle='amazingcreator').first()
        c3 = session.query(Creator).filter_by(handle='sorawizard').first()

        # Sample videos
        videos = [
            Video(video_id='vid123456', url='https://sora.com/v/vid123456', 
                  title='Amazing Landscape Animation', description='Beautiful animated landscape', 
                  prompt='A cinematic landscape with mountains and rivers, animated, 4K', 
                  creator_id=c1.id, view_count=1200, like_count=96, comment_count=12, 
                  share_count=8, duration_seconds=15.5, aspect_ratio='16:9', resolution='1080p', 
                  engagement_rate=0.08),
            Video(video_id='vid789012', url='https://sora.com/v/vid789012', 
                  title='Urban Cityscape', description='Dynamic city scene', 
                  prompt='Busy city street at night, neon lights, people walking', 
                  creator_id=c2.id, view_count=3400, like_count=272, comment_count=34, 
                  share_count=17, duration_seconds=12.3, aspect_ratio='16:9', resolution='1080p', 
                  engagement_rate=0.12),
            Video(video_id='vid345678', url='https://sora.com/v/vid345678', 
                  title='Abstract Art Motion', description='Colorful abstract patterns', 
                  prompt='Abstract geometric patterns flowing and transforming', 
                  creator_id=c3.id, view_count=800, like_count=56, comment_count=7, 
                  share_count=4, duration_seconds=8.7, aspect_ratio='1:1', resolution='720p', 
                  engagement_rate=0.07)
        ]
        session.add_all(videos)
        
        # Sample trends
        trends = [
            Trend(trend_type='theme', trend_value='cinematic', occurrences=45, total_engagement=12000),
            Trend(trend_type='theme', trend_value='landscape', occurrences=32, total_engagement=8500),
            Trend(trend_type='theme', trend_value='abstract', occurrences=28, total_engagement=7200),
            Trend(trend_type='aspect_ratio', trend_value='16:9', occurrences=120, total_engagement=45000),
            Trend(trend_type='aspect_ratio', trend_value='9:16', occurrences=85, total_engagement=32000)
        ]
        session.add_all(trends)
        
        session.commit()
        logger.info("Database seeded successfully!")

    except Exception as e:
        logger.error(f"Error seeding database: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    seed()
