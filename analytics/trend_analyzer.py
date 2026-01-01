import re
import logging
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
from models.database import Video, Creator, Trend, StyleTag, AnalyticsSnapshot

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class TrendData:
    value: str
    occurrences: int
    total_engagement: int
    avg_engagement_rate: float
    first_seen: datetime
    last_seen: datetime

class TrendAnalyzer:
    def __init__(self, db_session: Session):
        self.db = db_session
        
    def calculate_engagement_metrics(self) -> Dict:
        """Calculate comprehensive engagement metrics"""
        try:
            # Basic statistics
            total_videos = self.db.query(Video).count()
            total_views = self.db.query(func.sum(Video.view_count)).scalar() or 0
            total_likes = self.db.query(func.sum(Video.like_count)).scalar() or 0
            total_comments = self.db.query(func.sum(Video.comment_count)).scalar() or 0
            total_shares = self.db.query(func.sum(Video.share_count)).scalar() or 0
            
            # Average metrics
            avg_views = total_views / max(total_videos, 1)
            avg_likes = total_likes / max(total_videos, 1)
            avg_comments = total_comments / max(total_videos, 1)
            avg_shares = total_shares / max(total_videos, 1)
            
            # Engagement rate statistics
            engagement_rates = [v.engagement_rate for v in self.db.query(Video.engagement_rate).all() if v.engagement_rate]
            
            metrics = {
                'total_videos': total_videos,
                'total_views': int(total_views),
                'total_likes': int(total_likes),
                'total_comments': int(total_comments),
                'total_shares': int(total_shares),
                'avg_views_per_video': avg_views,
                'avg_likes_per_video': avg_likes,
                'avg_comments_per_video': avg_comments,
                'avg_shares_per_video': avg_shares,
                'avg_engagement_rate': np.mean(engagement_rates) if engagement_rates else 0,
                'median_engagement_rate': np.median(engagement_rates) if engagement_rates else 0,
                'top_engagement_rate': np.percentile(engagement_rates, 90) if engagement_rates else 0,
                'engagement_rate_std': np.std(engagement_rates) if engagement_rates else 0
            }
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error calculating engagement metrics: {e}")
            return {}
    
    def identify_viral_content(self, threshold_percentile: int = 90) -> List[Dict]:
        """Identify viral content based on engagement percentile"""
        try:
            # Get all videos with engagement data
            videos = self.db.query(Video).filter(
                Video.engagement_rate.isnot(None),
                Video.view_count > 100  # Minimum threshold
            ).all()
            
            if not videos:
                return []
            
            # Calculate percentile threshold
            engagement_rates = [v.engagement_rate for v in videos]
            percentile_threshold = np.percentile(engagement_rates, threshold_percentile)
            
            # Filter viral videos
            viral_videos = [
                {
                    'video_id': v.video_id,
                    'title': v.title,
                    'creator_handle': v.creator.handle if v.creator else 'Unknown',
                    'view_count': v.view_count,
                    'like_count': v.like_count,
                    'engagement_rate': v.engagement_rate,
                    'prompt': v.prompt,
                    'url': v.url
                }
                for v in videos 
                if v.engagement_rate >= percentile_threshold
            ]
            
            # Sort by engagement rate
            viral_videos.sort(key=lambda x: x['engagement_rate'], reverse=True)
            
            return viral_videos
            
        except Exception as e:
            logger.error(f"Error identifying viral content: {e}")
            return []
    
    def extract_trending_themes(self, limit: int = 20) -> List[TrendData]:
        """Extract trending themes from video titles and descriptions"""
        try:
            # Get recent videos (last 30 days)
            thirty_days_ago = datetime.now() - timedelta(days=30)
            recent_videos = self.db.query(Video).filter(
                Video.scraped_at >= thirty_days_ago,
                Video.title.isnot(None)
            ).all()
            
            if not recent_videos:
                return []
            
            # Extract words from titles and descriptions
            theme_counter = Counter()
            theme_engagement = defaultdict(int)
            theme_dates = defaultdict(list)
            
            for video in recent_videos:
                text = f"{video.title or ''} {video.description or ''} {video.prompt or ''}"
                words = self.extract_theme_words(text)
                
                for word in words:
                    theme_counter[word] += 1
                    theme_engagement[word] += video.like_count + video.comment_count + video.share_count
                    theme_dates[word].append(video.scraped_at)
            
            # Create trend data
            trends = []
            for theme, count in theme_counter.most_common(limit):
                dates = theme_dates[theme]
                trend = TrendData(
                    value=theme,
                    occurrences=count,
                    total_engagement=theme_engagement[theme],
                    avg_engagement_rate=theme_engagement[theme] / max(count, 1),
                    first_seen=min(dates),
                    last_seen=max(dates)
                )
                trends.append(trend)
            
            return trends
            
        except Exception as e:
            logger.error(f"Error extracting trending themes: {e}")
            return []
    
    def extract_theme_words(self, text: str) -> List[str]:
        """Extract meaningful theme words from text"""
        if not text:
            return []
        
        # Convert to lowercase and clean
        text = text.lower()
        
        # Remove URLs, mentions, hashtags
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        text = re.sub(r'@\w+', '', text)
        text = re.sub(r'#\w+', '', text)
        
        # Extract meaningful words (nouns, verbs, adjectives)
        # Simple approach - extract words that are likely to be themes
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text)
        
        # Filter out common stop words
        stop_words = {
            'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
            'this', 'that', 'these', 'those', 'is', 'are', 'was', 'were', 'be', 'been',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
            'may', 'might', 'must', 'can', 'video', 'sora', 'openai', 'create', 'created',
            'using', 'use', 'make', 'made', 'show', 'showing', 'display', 'displaying'
        }
        
        filtered_words = [word for word in words if word not in stop_words]
        
        return filtered_words
    
    def analyze_prompt_patterns(self) -> Dict:
        """Analyze successful prompts to identify patterns"""
        try:
            # Get videos with prompts and high engagement
            high_engagement_videos = self.db.query(Video).filter(
                Video.prompt.isnot(None),
                Video.engagement_rate > 0.05  # Top 5% engagement
            ).all()
            
            if not high_engagement_videos:
                return {}
            
            prompt_lengths = []
            prompt_starters = Counter()
            technical_terms = Counter()
            
            for video in high_engagement_videos:
                prompt = video.prompt.lower()
                
                # Analyze prompt length
                words = prompt.split()
                prompt_lengths.append(len(words))
                
                # Analyze starting words
                if words:
                    starter = ' '.join(words[:3])  # First 3 words
                    prompt_starters[starter] += 1
                
                # Extract technical terms
                tech_terms = self.extract_technical_terms(prompt)
                for term in tech_terms:
                    technical_terms[term] += 1
            
            analysis = {
                'total_prompts_analyzed': len(high_engagement_videos),
                'avg_prompt_length': np.mean(prompt_lengths) if prompt_lengths else 0,
                'median_prompt_length': np.median(prompt_lengths) if prompt_lengths else 0,
                'common_starters': dict(prompt_starters.most_common(10)),
                'technical_terms': dict(technical_terms.most_common(15))
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing prompt patterns: {e}")
            return {}
    
    def extract_technical_terms(self, text: str) -> List[str]:
        """Extract technical terms from prompt text"""
        if not text:
            return []
        
        # Common technical terms in video generation
        technical_patterns = [
            r'\b4k\b', r'\b8k\b', r'\b1080p\b', r'\b720p\b', r'\bhd\b',
            r'\bcinematic\b', r'\bprofessional\b', r'\bhigh quality\b',
            r'\banime\b', r'\brealistic\b', r'\bphotorealistic\b',
            r'\b3d\b', r'\b2d\b', r'\bcartoon\b', r'\bstyle\b',
            r'\bwidescreen\b', r'\bvertical\b', r'\bhorizontal\b',
            r'\bslow motion\b', r'\btimelapse\b', r'\bhyperlapse\b',
            r'\bdrone\b', r'\baerial\b', r'\bgimbal\b', r'\bsteady\b'
        ]
        
        found_terms = []
        for pattern in technical_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            found_terms.extend(matches)
        
        return found_terms
    
    def detect_aspect_ratio_trends(self) -> List[Dict]:
        """Analyze which aspect ratios perform best"""
        try:
            # Group videos by aspect ratio
            videos = self.db.query(Video).filter(
                Video.aspect_ratio.isnot(None),
                Video.view_count > 0
            ).all()
            
            ratio_stats = defaultdict(lambda: {'count': 0, 'total_views': 0, 'total_engagement': 0})
            
            for video in videos:
                ratio = video.aspect_ratio
                ratio_stats[ratio]['count'] += 1
                ratio_stats[ratio]['total_views'] += video.view_count
                ratio_stats[ratio]['total_engagement'] += video.like_count + video.comment_count + video.share_count
            
            # Calculate averages and sort by performance
            ratio_performance = []
            for ratio, stats in ratio_stats.items():
                avg_views = stats['total_views'] / stats['count']
                avg_engagement = stats['total_engagement'] / stats['count']
                engagement_rate = avg_engagement / max(avg_views, 1)
                
                ratio_performance.append({
                    'aspect_ratio': ratio,
                    'video_count': stats['count'],
                    'avg_views': avg_views,
                    'avg_engagement': avg_engagement,
                    'engagement_rate': engagement_rate
                })
            
            # Sort by engagement rate
            ratio_performance.sort(key=lambda x: x['engagement_rate'], reverse=True)
            
            return ratio_performance
            
        except Exception as e:
            logger.error(f"Error detecting aspect ratio trends: {e}")
            return []
    
    def rank_creators(self) -> List[Dict]:
        """Rank creators based on multiple factors"""
        try:
            creators = self.db.query(Creator).all()
            
            ranked_creators = []
            for creator in creators:
                # Calculate metrics
                videos = creator.videos
                if not videos:
                    continue
                
                total_engagement = sum(v.like_count + v.comment_count + v.share_count for v in videos)
                avg_engagement_rate = np.mean([v.engagement_rate for v in videos if v.engagement_rate]) or 0
                
                # Calculate consistency (standard deviation of engagement rates)
                engagement_rates = [v.engagement_rate for v in videos if v.engagement_rate]
                consistency = 1 / (1 + np.std(engagement_rates)) if engagement_rates else 0
                
                # Calculate growth trajectory (compare recent vs older videos)
                if len(videos) >= 3:
                    videos_sorted = sorted(videos, key=lambda v: v.scraped_at)
                    recent_half = videos_sorted[len(videos)//2:]
                    older_half = videos_sorted[:len(videos)//2]
                    
                    recent_avg = np.mean([v.engagement_rate for v in recent_half if v.engagement_rate]) or 0
                    older_avg = np.mean([v.engagement_rate for v in older_half if v.engagement_rate]) or 0
                    
                    growth = (recent_avg - older_avg) / max(older_avg, 0.001)
                else:
                    growth = 0
                
                # Calculate rank score (weighted average)
                rank_score = (
                    (total_engagement * 0.4) +
                    (avg_engagement_rate * 1000 * 0.3) +
                    (consistency * 500 * 0.2) +
                    (max(growth, 0) * 200 * 0.1)
                )
                
                # Update creator in database
                creator.total_videos = len(videos)
                creator.total_views = sum(v.view_count for v in videos)
                creator.total_engagement = total_engagement
                creator.avg_engagement_rate = avg_engagement_rate
                creator.rank_score = rank_score
                
                ranked_creators.append({
                    'id': creator.id,
                    'handle': creator.handle,
                    'total_videos': len(videos),
                    'total_views': creator.total_views,
                    'total_engagement': total_engagement,
                    'avg_engagement_rate': avg_engagement_rate,
                    'consistency': consistency,
                    'growth': growth,
                    'rank_score': rank_score,
                    'contact_status': creator.contact_status,
                    'profile_url': creator.profile_url
                })
            
            # Sort by rank score
            ranked_creators.sort(key=lambda x: x['rank_score'], reverse=True)
            
            # Commit updates to database
            self.db.commit()
            
            return ranked_creators
            
        except Exception as e:
            logger.error(f"Error ranking creators: {e}")
            self.db.rollback()
            return []
    
    def generate_trend_report(self) -> Dict:
        """Generate comprehensive trend analysis report"""
        try:
            report = {
                'generated_at': datetime.now(),
                'engagement_metrics': self.calculate_engagement_metrics(),
                'viral_content': self.identify_viral_content(),
                'trending_themes': self.extract_trending_themes(),
                'prompt_analysis': self.analyze_prompt_patterns(),
                'aspect_ratio_trends': self.detect_aspect_ratio_trends(),
                'top_creators': self.rank_creators()[:20]  # Top 20
            }
            
            # Save snapshot to database
            snapshot = AnalyticsSnapshot(
                total_videos=report['engagement_metrics'].get('total_videos', 0),
                total_creators=len(report['top_creators']),
                avg_engagement_rate=report['engagement_metrics'].get('avg_engagement_rate', 0),
                top_themes={'themes': [t.value for t in report['trending_themes'][:10]]},
                top_styles={'styles': []},  # Could be extended
                growth_metrics=report['engagement_metrics']
            )
            
            self.db.add(snapshot)
            self.db.commit()
            
            return report
            
        except Exception as e:
            logger.error(f"Error generating trend report: {e}")
            self.db.rollback()
            return {}

# Usage example
if __name__ == "__main__":
    from models.database import create_session
    
    db = create_session()
    analyzer = TrendAnalyzer(db)
    
    # Generate report
    report = analyzer.generate_trend_report()
    
    print("=== SORA MARKET INTELLIGENCE REPORT ===")
    print(f"Generated: {report.get('generated_at')}")
    print(f"Total Videos: {report.get('engagement_metrics', {}).get('total_videos')}")
    print(f"Average Engagement Rate: {report.get('engagement_metrics', {}).get('avg_engagement_rate'):.3f}")
    
    print("\n=== TOP TRENDING THEMES ===")
    for theme in report.get('trending_themes', [])[:10]:
        print(f"{theme.value}: {theme.occurrences} videos, {theme.total_engagement} engagement")
    
    print("\n=== TOP CREATORS ===")
    for creator in report.get('top_creators', [])[:10]:
        print(f"{creator['handle']}: {creator['rank_score']:.1f} score, {creator['total_videos']} videos")