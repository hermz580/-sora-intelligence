#!/usr/bin/env python3
"""
Sora Market Intelligence System - Main Entry Point

This script provides a command-line interface to run the various components
of the Sora Intelligence system.
"""

import argparse
import logging
import sys
from datetime import datetime

from datetime import datetime
import os

from scraper.sora_scraper import SoraScraper
# Lazy imports to facilitate CLI usage without full DB setup
# from models.database import init_database, create_session
# from analytics.trend_analyzer import TrendAnalyzer
# from outreach.collaboration_manager import CollaborationManager
# from scheduler.tasks import init_scheduler, shutdown_scheduler, run_all_jobs_now

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def init_db(args):
    """Initialize the database schema"""
    try:
        from models.database import init_database
        logger.info("Initializing database...")
        init_database()
        logger.info("Database initialized successfully!")
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        sys.exit(1)

def run_scraper(args):
    """Run the Sora web scraper"""
    try:
        logger.info(f"Starting scraper (max_videos={args.max_videos}, browser={args.browser})")
        
        scraper = SoraScraper(headless=not args.no_headless, timeout=args.timeout, browser=args.browser)
        
        # specific hardcoded credentials for this session as per user request
        email = args.email or os.getenv('SORA_EMAIL') or "hermanharp@gmail.com"
        password = args.password or os.getenv('SORA_PASSWORD') or "Nasgoth580"
        
        if email and password:
            scraper.set_credentials(email, password)
            
        videos = scraper.scrape_with_retry(max_videos=args.max_videos, max_retries=args.retries)
        
        if videos:
            logger.info(f"Successfully scraped {len(videos)} videos")
            
            # Print summary
            print(f"\n=== SCRAPING SUMMARY ===")
            print(f"Videos collected: {len(videos)}")
            
            # Show top 5 videos by engagement
            top_videos = sorted(videos, key=lambda x: x.get('engagement_rate', 0), reverse=True)[:5]
            print(f"\nTop 5 videos by engagement rate:")
            for i, video in enumerate(top_videos, 1):
                title = video.get('title', 'No title')[:50]
                engagement = video.get('engagement_rate', 0)
                creator = video.get('creator_handle', 'Unknown')
                print(f"{i}. {title}... (by @{creator}) - {engagement:.3f} engagement")
        else:
            logger.warning("No videos scraped")
            
    except Exception as e:
        logger.error(f"Error running scraper: {e}")
        sys.exit(1)

def run_analytics(args):
    """Run analytics on existing data"""
    try:
        from models.database import create_session
        from analytics.trend_analyzer import TrendAnalyzer
        logger.info("Starting analytics analysis...")
        
        db = create_session()
        analyzer = TrendAnalyzer(db)
        
        if args.full_report:
            # Generate full report
            report = analyzer.generate_trend_report()
            
            if report:
                print(f"\n=== SORA INTELLIGENCE REPORT ===")
                print(f"Generated: {report.get('generated_at')}")
                
                metrics = report.get('engagement_metrics', {})
                print(f"\n=== ENGAGEMENT METRICS ===")
                print(f"Total Videos: {metrics.get('total_videos', 0)}")
                print(f"Average Engagement Rate: {metrics.get('avg_engagement_rate', 0):.3f}")
                print(f"Total Views: {metrics.get('total_views', 0):,}")
                print(f"Total Likes: {metrics.get('total_likes', 0):,}")
                
                trending_themes = report.get('trending_themes', [])
                print(f"\n=== TOP 10 TRENDING THEMES ===")
                for i, theme in enumerate(trending_themes[:10], 1):
                    print(f"{i}. {theme.value}: {theme.occurrences} videos, {theme.total_engagement} engagement")
                
                top_creators = report.get('top_creators', [])
                print(f"\n=== TOP 10 CREATORS ===")
                for i, creator in enumerate(top_creators[:10], 1):
                    print(f"{i}. @{creator['handle']}: {creator['rank_score']:.1f} score, {creator['total_videos']} videos")
            else:
                logger.warning("No analytics report generated")
        else:
            # Run specific analysis
            if args.viral:
                viral_videos = analyzer.identify_viral_content(threshold_percentile=args.threshold)
                print(f"\n=== VIRAL CONTENT (Top {args.threshold}%) ===")
                for i, video in enumerate(viral_videos[:10], 1):
                    print(f"{i}. {video['title'][:50]}... by @{video['creator_handle']} - {video['engagement_rate']:.3f} engagement")
            
            if args.trends:
                trends = analyzer.extract_trending_themes(limit=20)
                print(f"\n=== TRENDING THEMES ===")
                for i, theme in enumerate(trends[:10], 1):
                    print(f"{i}. {theme.value}: {theme.occurrences} occurrences")
            
            if args.ranking:
                ranked_creators = analyzer.rank_creators()
                print(f"\n=== CREATOR RANKINGS ===")
                for i, creator in enumerate(ranked_creators[:10], 1):
                    print(f"{i}. @{creator['handle']}: {creator['rank_score']:.1f} score")
        
        db.close()
        
    except Exception as e:
        logger.error(f"Error running analytics: {e}")
        sys.exit(1)

def run_outreach(args):
    """Run outreach operations"""
    try:
        from models.database import create_session
        from outreach.collaboration_manager import CollaborationManager
        logger.info("Starting outreach operations...")
        
        db = create_session()
        manager = CollaborationManager(db)
        
        if args.recommendations:
            # Generate recommendations
            recommendations = manager.generate_outreach_recommendations(limit=args.limit)
            
            print(f"\n=== OUTREACH RECOMMENDATIONS ===")
            print(f"Found {len(recommendations)} recommended creators\n")
            
            for i, rec in enumerate(recommendations, 1):
                print(f"{i}. @{rec['handle']}")
                print(f"   Rank Score: {rec['rank_score']:.1f}")
                print(f"   Total Videos: {rec['total_videos']}")
                print(f"   Avg Engagement: {(rec['avg_engagement_rate'] * 100):.1f}%")
                print(f"   Niche: {rec['niche']}")
                print(f"   Recommended Template: {rec['recommended_template']}")
                print(f"   Contact Status: {rec['contact_status']}")
                print()
        
        if args.effectiveness:
            # Show effectiveness metrics
            effectiveness = manager.analyze_outreach_effectiveness()
            
            print(f"\n=== OUTREACH EFFECTIVENESS ===")
            print(f"Total Outreach Sent: {effectiveness.get('total_outreach_sent', 0)}")
            print(f"Total Responses: {effectiveness.get('total_responses', 0)}")
            print(f"Overall Response Rate: {(effectiveness.get('overall_response_rate', 0) * 100):.1f}%")
            print(f"Average Response Time: {effectiveness.get('avg_response_time_hours', 0):.1f} hours")
            
            templates = effectiveness.get('template_effectiveness', {})
            print(f"\n=== TEMPLATE PERFORMANCE ===")
            for template, stats in templates.items():
                print(f"{template.upper()}: {stats['sent']} sent, {stats['responses']} responses, {(stats['response_rate'] * 100):.1f}% rate")
        
        db.close()
        
    except Exception as e:
        logger.error(f"Error running outreach: {e}")
        sys.exit(1)

def run_scheduler(args):
    """Run the task scheduler"""
    try:
        if args.run_now:
            # Run all jobs immediately
            from scheduler.tasks import run_all_jobs_now
            logger.info("Running all scheduled jobs now...")
            run_all_jobs_now()
        else:
            # Start scheduler in background
            from scheduler.tasks import init_scheduler, shutdown_scheduler
            logger.info("Starting task scheduler...")
            init_scheduler()
            
            print("Scheduler is running. Press Ctrl+C to stop.")
            try:
                # Keep running until interrupted
                import time
                while True:
                    time.sleep(60)
            except KeyboardInterrupt:
                print("\nShutting down scheduler...")
                shutdown_scheduler()
                
    except Exception as e:
        logger.error(f"Error running scheduler: {e}")
        sys.exit(1)

def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Sora Market Intelligence System - CLI Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python main.py init-db                    # Initialize database
  python main.py scrape --max-videos 100    # Scrape 100 videos
  python main.py analytics --full-report    # Generate full analytics report
  python main.py outreach --recommendations # Get outreach recommendations
  python main.py scheduler                  # Start task scheduler
        '''
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Database initialization
    parser_init = subparsers.add_parser('init-db', help='Initialize database schema')
    parser_init.set_defaults(func=init_db)
    
    # Scraper command
    parser_scrape = subparsers.add_parser('scrape', help='Run the web scraper')
    parser_scrape.add_argument('--max-videos', type=int, default=100, help='Maximum videos to scrape')
    parser_scrape.add_argument('--retries', type=int, default=3, help='Number of retry attempts')
    parser_scrape.add_argument('--timeout', type=int, default=15, help='Selenium timeout in seconds')
    parser_scrape.add_argument('--no-headless', action='store_true', help='Run browser in non-headless mode')
    parser_scrape.add_argument('--browser', type=str, default='chrome', choices=['chrome', 'edge'], help='Browser to use (chrome or edge)')
    parser_scrape.add_argument('--email', type=str, help='Sora account email')
    parser_scrape.add_argument('--password', type=str, help='Sora account password')
    parser_scrape.set_defaults(func=run_scraper)
    
    # Analytics command
    parser_analytics = subparsers.add_parser('analytics', help='Run analytics analysis')
    parser_analytics.add_argument('--full-report', action='store_true', help='Generate full report')
    parser_analytics.add_argument('--viral', action='store_true', help='Show viral content analysis')
    parser_analytics.add_argument('--trends', action='store_true', help='Show trending themes')
    parser_analytics.add_argument('--ranking', action='store_true', help='Show creator rankings')
    parser_analytics.add_argument('--threshold', type=int, default=90, help='Viral content threshold percentile')
    parser_analytics.set_defaults(func=run_analytics)
    
    # Outreach command
    parser_outreach = subparsers.add_parser('outreach', help='Run outreach operations')
    parser_outreach.add_argument('--recommendations', action='store_true', help='Generate outreach recommendations')
    parser_outreach.add_argument('--effectiveness', action='store_true', help='Show effectiveness metrics')
    parser_outreach.add_argument('--limit', type=int, default=20, help='Limit number of recommendations')
    parser_outreach.set_defaults(func=run_outreach)
    
    # Scheduler command
    parser_scheduler = subparsers.add_parser('scheduler', help='Run the task scheduler')
    parser_scheduler.add_argument('--run-now', action='store_true', help='Run all jobs immediately')
    parser_scheduler.set_defaults(func=run_scheduler)
    
    # Parse arguments
    args = parser.parse_args()
    
    if hasattr(args, 'func'):
        args.func(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()