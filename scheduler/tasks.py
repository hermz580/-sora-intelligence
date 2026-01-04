import logging
import time
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.executors.pool import ThreadPoolExecutor
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from sqlalchemy import create_engine

from models.database import get_database_url, create_session
from scraper.sora_scraper import SoraScraper
from analytics.trend_analyzer import TrendAnalyzer
from outreach.collaboration_manager import CollaborationManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TaskScheduler:
    def __init__(self):
        self.scheduler = None
        self.setup_scheduler()
        
    def setup_scheduler(self):
        """Initialize the APScheduler with configuration"""
        try:
            # Job store configuration
            jobstores = {
                'default': SQLAlchemyJobStore(url=get_database_url())
            }
            
            # Executor configuration
            executors = {
                'default': ThreadPoolExecutor(20)
            }
            
            # Job defaults
            job_defaults = {
                'coalesce': False,
                'max_instances': 3
            }
            
            # Create scheduler
            self.scheduler = BackgroundScheduler(
                jobstores=jobstores,
                executors=executors,
                job_defaults=job_defaults
            )
            
            logger.info("Scheduler initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing scheduler: {e}")
            raise
    
    def start(self):
        """Start the scheduler"""
        try:
            self.scheduler.start()
            logger.info("Scheduler started")
        except Exception as e:
            logger.error(f"Error starting scheduler: {e}")
            raise
    
    def shutdown(self):
        """Shutdown the scheduler"""
        try:
            self.scheduler.shutdown()
            logger.info("Scheduler shutdown")
        except Exception as e:
            logger.error(f"Error shutting down scheduler: {e}")
    
    def add_scraping_job(self):
        """Add scheduled scraping job"""
        try:
            # Schedule scraping every 6 hours
            self.scheduler.add_job(
                func=scrape_sora_feed_job,
                trigger='interval',
                hours=6,
                id='scrape_sora_feed',
                name='Scrape Sora Explore Feed',
                replace_existing=True
            )
            logger.info("Scraping job scheduled (every 6 hours)")
            
        except Exception as e:
            logger.error(f"Error adding scraping job: {e}")
    
    def add_analysis_job(self):
        """Add scheduled analysis job"""
        try:
            # Schedule analysis daily at 9 AM
            self.scheduler.add_job(
                func=analyze_trends_job,
                trigger='cron',
                hour=9,
                minute=0,
                id='analyze_trends',
                name='Analyze Trends and Rank Creators',
                replace_existing=True
            )
            logger.info("Analysis job scheduled (daily at 9 AM)")
            
        except Exception as e:
            logger.error(f"Error adding analysis job: {e}")
    
    def add_outreach_job(self):
        """Add scheduled outreach recommendations job"""
        try:
            # Schedule outreach recommendations daily at 10 AM
            self.scheduler.add_job(
                func=generate_outreach_recommendations_job,
                trigger='cron',
                hour=10,
                minute=0,
                id='generate_outreach_recommendations',
                name='Generate Outreach Recommendations',
                replace_existing=True
            )
            logger.info("Outreach job scheduled (daily at 10 AM)")
            
        except Exception as e:
            logger.error(f"Error adding outreach job: {e}")
    
    def add_report_job(self):
        """Add scheduled report generation job"""
        try:
            # Schedule weekly report on Monday at 10 AM
            self.scheduler.add_job(
                func=generate_weekly_report_job,
                trigger='cron',
                day_of_week='mon',
                hour=10,
                minute=0,
                id='generate_weekly_report',
                name='Generate Weekly Report',
                replace_existing=True
            )
            logger.info("Report job scheduled (weekly on Monday at 10 AM)")
            
        except Exception as e:
            logger.error(f"Error adding report job: {e}")

# Standalone worker instance
class TaskWorker:
    def scrape_sora_feed(self):
        """Scrape Sora explore feed"""
        logger.info("Starting scheduled scraping job")
        
        try:
            # Initialize scraper
            scraper = SoraScraper(headless=True, timeout=15)
            
            # Scrape videos
            max_videos = 500  # Configurable via environment variable
            videos = scraper.scrape_with_retry(max_videos=max_videos, max_retries=3)
            
            if videos:
                logger.info(f"Successfully scraped {len(videos)} videos")
                
                # Process and store videos in database
                self.process_scraped_videos(videos)
            else:
                logger.warning("No videos scraped")
                
        except Exception as e:
            logger.error(f"Error during scraping job: {e}")
    
    def process_scraped_videos(self, videos):
        """Process and store scraped videos in database"""
        try:
            db = create_session()
            new_videos_count = 0
            
            for video_data in videos:
                try:
                    # Check if video already exists
                    existing_video = db.query(Video).filter(
                        Video.video_id == video_data['video_id']
                    ).first()
                    
                    if existing_video:
                        # Update existing video
                        existing_video.view_count = video_data.get('view_count', 0)
                        existing_video.like_count = video_data.get('like_count', 0)
                        existing_video.comment_count = video_data.get('comment_count', 0)
                        existing_video.share_count = video_data.get('share_count', 0)
                        existing_video.engagement_rate = video_data.get('engagement_rate', 0)
                        existing_video.updated_at = datetime.now()
                    else:
                        # Create creator if doesn't exist
                        creator = db.query(Creator).filter(
                            Creator.handle == video_data.get('creator_handle')
                        ).first()
                        
                        if not creator and video_data.get('creator_handle'):
                            creator = Creator(
                                handle=video_data.get('creator_handle'),
                                profile_url=video_data.get('creator_profile_url'),
                                contact_status='not_contacted'
                            )
                            db.add(creator)
                            db.commit()
                        
                        # Create new video
                        video = Video(
                            video_id=video_data['video_id'],
                            url=video_data.get('url'),
                            title=video_data.get('title'),
                            description=video_data.get('description'),
                            prompt=video_data.get('prompt'),
                            creator_id=creator.id if creator else None,
                            view_count=video_data.get('view_count', 0),
                            like_count=video_data.get('like_count', 0),
                            comment_count=video_data.get('comment_count', 0),
                            share_count=video_data.get('share_count', 0),
                            duration_seconds=video_data.get('duration_seconds'),
                            aspect_ratio=video_data.get('aspect_ratio'),
                            resolution=video_data.get('resolution'),
                            thumbnail_url=video_data.get('thumbnail_url'),
                            upload_timestamp=video_data.get('upload_timestamp'),
                            engagement_rate=video_data.get('engagement_rate', 0)
                        )
                        db.add(video)
                        new_videos_count += 1
                
                except Exception as e:
                    logger.error(f"Error processing video {video_data.get('video_id')}: {e}")
                    db.rollback()
                    continue
            
            db.commit()
            logger.info(f"Processed {len(videos)} videos, {new_videos_count} new")
            
        except Exception as e:
            logger.error(f"Error processing scraped videos: {e}")
            db.rollback()
        
        finally:
            db.close()
    
    def analyze_trends(self):
        """Analyze trends and rank creators"""
        logger.info("Starting scheduled analysis job")
        
        try:
            db = create_session()
            analyzer = TrendAnalyzer(db)
            
            # Generate comprehensive trend report
            report = analyzer.generate_trend_report()
            
            if report:
                logger.info("Trend analysis completed successfully")
                
                # Log key insights
                total_videos = report.get('engagement_metrics', {}).get('total_videos', 0)
                top_creators = len(report.get('top_creators', []))
                trending_themes = len(report.get('trending_themes', []))
                
                logger.info(f"Analysis Results: {total_videos} videos, {top_creators} top creators, {trending_themes} trending themes")
            else:
                logger.warning("No trend analysis results generated")
                
        except Exception as e:
            logger.error(f"Error during analysis job: {e}")
        
        finally:
            db.close()
    
    def generate_outreach_recommendations(self):
        """Generate outreach recommendations"""
        logger.info("Starting scheduled outreach recommendations job")
        
        try:
            db = create_session()
            manager = CollaborationManager(db)
            
            # Generate recommendations
            recommendations = manager.generate_outreach_recommendations(limit=50)
            
            if recommendations:
                logger.info(f"Generated {len(recommendations)} outreach recommendations")
                
                # Log top recommendations
                for i, rec in enumerate(recommendations[:5]):
                    logger.info(f"Top {i+1}: @{rec['handle']} (Score: {rec['rank_score']:.1f}, Niche: {rec['niche']})")
            else:
                logger.warning("No outreach recommendations generated")
                
        except Exception as e:
            logger.error(f"Error during outreach job: {e}")
        
        finally:
            db.close()
    
    def generate_weekly_report(self):
        """Generate weekly report"""
        logger.info("Starting scheduled weekly report generation")
        
        try:
            db = create_session()
            analyzer = TrendAnalyzer(db)
            
            # Generate comprehensive report
            report = analyzer.generate_trend_report()
            
            if report:
                # Create email summary (simplified for now)
                self.send_email_summary(report)
                logger.info("Weekly report generated and sent")
            else:
                logger.warning("No weekly report generated")
                
        except Exception as e:
            logger.error(f"Error during report generation: {e}")
        
        finally:
            db.close()
    
    def send_email_summary(self, report):
        """Send email summary of weekly report"""
        # In a real implementation, this would send an actual email
        # For now, we'll just log the summary
        
        try:
            metrics = report.get('engagement_metrics', {})
            top_creators = report.get('top_creators', [])[:5]
            trending_themes = report.get('trending_themes', [])[:5]
            
            summary = f"""
Sora Intelligence Weekly Report
Generated: {report.get('generated_at', datetime.now())}

=== KEY METRICS ===
Total Videos: {metrics.get('total_videos', 0)}
Average Engagement Rate: {(metrics.get('avg_engagement_rate', 0) * 100):.2f}%
Total Views: {metrics.get('total_views', 0):,}

=== TOP CREATORS ===
"""
            for i, creator in enumerate(top_creators, 1):
                summary += f"{i}. @{creator['handle']} (Score: {creator['rank_score']:.1f})\n"
            
            summary += "\n=== TRENDING THEMES ===\n"
            for i, theme in enumerate(trending_themes, 1):
                summary += f"{i}. {theme.value} ({theme.occurrences} videos)\n"
            
            logger.info(summary)
            
        except Exception as e:
            logger.error(f"Error generating email summary: {e}")
    
    def run_all_jobs_now(self):
        """Run all scheduled jobs immediately (for testing)"""
        logger.info("Running all jobs immediately")
        
        try:
            self.scrape_sora_feed()
            time.sleep(5)  # Wait between jobs
            
            self.analyze_trends()
            time.sleep(5)
            
            self.generate_outreach_recommendations()
            time.sleep(5)
            
            self.generate_weekly_report()
            
            logger.info("All jobs completed")
            
        except Exception as e:
            logger.error(f"Error running jobs: {e}")

# Helper functions for APScheduler (must be module-level for serialization)
def scrape_sora_feed_job():
    TaskWorker().scrape_sora_feed()

def analyze_trends_job():
    TaskWorker().analyze_trends()

def generate_outreach_recommendations_job():
    TaskWorker().generate_outreach_recommendations()

def generate_weekly_report_job():
    TaskWorker().generate_weekly_report()

def run_all_jobs_now():
    """Module-level function to run all jobs now"""
    scheduler.run_all_jobs_now()

# Global scheduler instance
scheduler = TaskScheduler()

def init_scheduler():
    """Initialize and start the scheduler"""
    try:
        # Add all scheduled jobs
        scheduler.add_scraping_job()
        scheduler.add_analysis_job()
        scheduler.add_outreach_job()
        scheduler.add_report_job()
        
        # Start the scheduler
        scheduler.start()
        
        logger.info("Task scheduler initialized and started")
        
    except Exception as e:
        logger.error(f"Error initializing scheduler: {e}")
        raise

def shutdown_scheduler():
    """Shutdown the scheduler"""
    try:
        scheduler.shutdown()
        logger.info("Task scheduler shutdown")
    except Exception as e:
        logger.error(f"Error shutting down scheduler: {e}")

if __name__ == "__main__":
    # Run scheduler in standalone mode
    logger.info("Starting Sora Intelligence Task Scheduler")
    
    try:
        init_scheduler()
        
        # Keep the script running
        logger.info("Scheduler is running. Press Ctrl+C to stop.")
        
        while True:
            time.sleep(60)  # Sleep for 1 minute
            
    except KeyboardInterrupt:
        logger.info("Shutting down scheduler...")
        shutdown_scheduler()
        logger.info("Scheduler stopped")