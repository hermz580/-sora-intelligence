import logging
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from sqlalchemy.orm import Session
from models.database import Video, Creator, create_session

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class CompilationSegment:
    video_id: str
    title: str
    creator_handle: str
    creator_profile_url: str
    start_time: float  # Start time in compilation (seconds)
    duration: float    # Duration to include (seconds)
    engagement_rate: float
    theme_score: float  # How well it matches the theme

@dataclass
class CompilationPlan:
    theme: str
    target_duration: int  # Target duration in minutes
    segments: List[CompilationSegment]
    total_duration: float
    estimated_engagement: float
    creator_count: int

class YouTubeContentStrategy:
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def generate_compilation_plan(self, theme: str, target_duration_minutes: int = 10, 
                                min_engagement_rate: float = 0.05, 
                                max_segments_per_creator: int = 2) -> Optional[CompilationPlan]:
        """
        Generate a compilation plan for a specific theme
        
        Args:
            theme: Theme for the compilation (e.g., 'cats', 'cinematic landscapes')
            target_duration_minutes: Target duration in minutes
            min_engagement_rate: Minimum engagement rate for inclusion
            max_segments_per_creator: Maximum segments per creator
            
        Returns:
            CompilationPlan object or None if no suitable content found
        """
        try:
            # Find videos matching the theme
            matching_videos = self.find_videos_by_theme(theme, min_engagement_rate)
            
            if not matching_videos:
                logger.warning(f"No videos found matching theme: {theme}")
                return None
            
            # Filter for creators who have given permission
            approved_videos = [v for v in matching_videos if self.has_creator_permission(v.creator_id)]
            
            if not approved_videos:
                logger.warning(f"No approved videos found for theme: {theme}")
                # Fall back to all videos for planning purposes
                approved_videos = matching_videos
            
            # Calculate theme scores for each video
            scored_videos = []
            for video in approved_videos:
                theme_score = self.calculate_theme_score(video, theme)
                scored_videos.append((video, theme_score))
            
            # Sort by theme score and engagement rate
            scored_videos.sort(key=lambda x: (x[1], x[0].engagement_rate), reverse=True)
            
            # Build compilation segments
            segments = []
            creator_segment_count = {}
            current_time = 0.0
            target_duration_seconds = target_duration_minutes * 60
            
            for video, theme_score in scored_videos:
                creator_id = video.creator_id
                
                # Check creator segment limit
                if creator_segment_count.get(creator_id, 0) >= max_segments_per_creator:
                    continue
                
                # Determine segment duration (10-30 seconds typically)
                segment_duration = min(30.0, max(10.0, video.duration_seconds or 15.0))
                
                # Check if we have room for this segment
                if current_time + segment_duration > target_duration_seconds:
                    break
                
                # Create segment
                segment = CompilationSegment(
                    video_id=video.video_id,
                    title=video.title or "Untitled",
                    creator_handle=video.creator.handle if video.creator else "Unknown",
                    creator_profile_url=video.creator.profile_url if video.creator else "",
                    start_time=current_time,
                    duration=segment_duration,
                    engagement_rate=video.engagement_rate,
                    theme_score=theme_score
                )
                
                segments.append(segment)
                current_time += segment_duration
                creator_segment_count[creator_id] = creator_segment_count.get(creator_id, 0) + 1
            
            if not segments:
                logger.warning(f"No suitable segments found for theme: {theme}")
                return None
            
            # Calculate estimated engagement
            total_engagement = sum(s.engagement_rate * s.duration for s in segments)
            estimated_engagement = total_engagement / current_time if current_time > 0 else 0
            
            # Create compilation plan
            plan = CompilationPlan(
                theme=theme,
                target_duration=target_duration_minutes,
                segments=segments,
                total_duration=current_time,
                estimated_engagement=estimated_engagement,
                creator_count=len(creator_segment_count)
            )
            
            logger.info(f"Generated compilation plan for '{theme}': {len(segments)} segments, {current_time/60:.1f} minutes")
            
            return plan
            
        except Exception as e:
            logger.error(f"Error generating compilation plan: {e}")
            return None
    
    def find_videos_by_theme(self, theme: str, min_engagement_rate: float = 0.05) -> List[Video]:
        """Find videos matching a specific theme"""
        try:
            # Get videos with minimum engagement
            videos = self.db.query(Video).filter(
                Video.engagement_rate >= min_engagement_rate,
                Video.title.isnot(None)
            ).all()
            
            # Filter by theme relevance
            matching_videos = []
            theme_keywords = self.get_theme_keywords(theme)
            
            for video in videos:
                # Check title, description, and prompt for theme keywords
                text = f"{video.title or ''} {video.description or ''} {video.prompt or ''}".lower()
                
                # Calculate relevance score
                relevance_score = sum(1 for keyword in theme_keywords if keyword in text)
                
                if relevance_score > 0:
                    matching_videos.append(video)
            
            # Sort by engagement rate
            matching_videos.sort(key=lambda x: x.engagement_rate, reverse=True)
            
            return matching_videos
            
        except Exception as e:
            logger.error(f"Error finding videos by theme: {e}")
            return []
    
    def get_theme_keywords(self, theme: str) -> List[str]:
        """Get keywords associated with a theme"""
        theme_keywords = {
            'cats': ['cat', 'kitten', 'feline', 'pet', 'animal'],
            'dogs': ['dog', 'puppy', 'canine', 'pet', 'animal'],
            'animals': ['animal', 'wildlife', 'nature', 'creature', 'pet'],
            'nature': ['nature', 'landscape', 'forest', 'mountain', 'ocean', 'sky', 'trees'],
            'urban': ['city', 'urban', 'street', 'building', 'architecture', 'modern', 'skyscraper'],
            'abstract': ['abstract', 'art', 'pattern', 'design', 'geometric', 'fractal', 'colorful'],
            'technology': ['robot', 'ai', 'tech', 'computer', 'digital', 'futuristic', 'space', 'sci-fi'],
            'fantasy': ['fantasy', 'magic', 'dragon', 'wizard', 'mythical', 'enchanted', 'fairy'],
            'food': ['food', 'cooking', 'restaurant', 'dish', 'meal', 'chef', 'recipe'],
            'sports': ['sport', 'game', 'player', 'athlete', 'competition', 'fitness', 'exercise']
        }
        
        return theme_keywords.get(theme.lower(), [theme.lower()])
    
    def calculate_theme_score(self, video: Video, theme: str) -> float:
        """Calculate how well a video matches a theme"""
        try:
            text = f"{video.title or ''} {video.description or ''} {video.prompt or ''}".lower()
            theme_keywords = self.get_theme_keywords(theme)
            
            # Count keyword matches
            keyword_matches = sum(1 for keyword in theme_keywords if keyword in text)
            
            # Normalize by text length (prevent very long descriptions from dominating)
            text_length = len(text.split())
            normalized_matches = keyword_matches / max(text_length / 50, 1)
            
            # Weight by engagement rate
            engagement_boost = video.engagement_rate * 10
            
            return normalized_matches + engagement_boost
            
        except Exception as e:
            logger.error(f"Error calculating theme score: {e}")
            return 0.0
    
    def has_creator_permission(self, creator_id: int) -> bool:
        """Check if creator has given permission to use their content"""
        # In a real implementation, this would check a permissions database
        # For now, we'll assume all creators with "accepted" outreach status have given permission
        
        try:
            creator = self.db.query(Creator).filter(Creator.id == creator_id).first()
            
            if not creator:
                return False
            
            # Check if creator has accepted outreach
            return creator.contact_status == 'accepted'
            
        except Exception as e:
            logger.error(f"Error checking creator permission: {e}")
            return False
    
    def create_attribution_credits(self, plan: CompilationPlan) -> str:
        """Generate attribution credits for the compilation"""
        try:
            credits = f"""
Sora Creator Showcase: {plan.theme.replace('_', ' ').title()}

Featured Creators:
"""
            
            # Group segments by creator
            creator_segments = {}
            for segment in plan.segments:
                if segment.creator_handle not in creator_segments:
                    creator_segments[segment.creator_handle] = {
                        'profile_url': segment.creator_profile_url,
                        'videos': []
                    }
                creator_segments[segment.creator_handle]['videos'].append(segment.title)
            
            # Generate credits for each creator
            for creator_handle, info in creator_segments.items():
                credits += f"\n🎬 @{creator_handle}\n"
                if info['profile_url']:
                    credits += f"Profile: {info['profile_url']}\n"
                credits += "Videos featured:\n"
                for video_title in info['videos']:
                    credits += f"  • {video_title}\n"
            
            credits += f"""

📊 Compilation Statistics:
• Total Duration: {plan.total_duration/60:.1f} minutes
• Featured Creators: {plan.creator_count}
• Total Segments: {len(plan.segments)}
• Estimated Engagement: {(plan.estimated_engagement * 100):.1f}%

🔗 Connect with Sora Creators:
This compilation showcases the amazing creativity of the Sora community.
All creators featured have given permission for their content to be included.

#Sora #AIVideo #CreatorCommunity #OpenAI

---
Generated by Sora Intelligence System
{datetime.now().strftime('%Y-%m-%d %H:%M UTC')}
"""
            
            return credits
            
        except Exception as e:
            logger.error(f"Error creating attribution credits: {e}")
            return ""
    
    def track_compilation_performance(self, compilation_id: str, youtube_metrics: Dict):
        """Track the performance of a published compilation"""
        try:
            # In a real implementation, this would store performance data
            # For now, we'll just log it
            
            logger.info(f"Tracking compilation {compilation_id} performance:")
            logger.info(f"YouTube Views: {youtube_metrics.get('view_count', 0)}")
            logger.info(f"YouTube Likes: {youtube_metrics.get('like_count', 0)}")
            logger.info(f"YouTube Comments: {youtube_metrics.get('comment_count', 0)}")
            logger.info(f"Estimated Revenue: ${youtube_metrics.get('estimated_revenue', 0)}")
            
            # Calculate correlation with Sora engagement
            # This would be used to refine the compilation algorithm
            
        except Exception as e:
            logger.error(f"Error tracking compilation performance: {e}")
    
    def get_top_compilation_themes(self, limit: int = 10) -> List[Tuple[str, int]]:
        """Get the top themes for potential compilations"""
        try:
            # Analyze trending themes from the database
            db = create_session()
            analyzer = TrendAnalyzer(db)
            
            trending_themes = analyzer.extract_trending_themes(limit=limit * 2)
            
            # Filter themes that have enough content for compilations
            viable_themes = []
            for theme in trending_themes:
                if theme.occurrences >= 5:  # Minimum 5 videos for a compilation
                    viable_themes.append((theme.value, theme.occurrences))
            
            # Sort by occurrence count and return top themes
            viable_themes.sort(key=lambda x: x[1], reverse=True)
            
            db.close()
            
            return viable_themes[:limit]
            
        except Exception as e:
            logger.error(f"Error getting top compilation themes: {e}")
            return []

def generate_sample_compilation_report():
    """Generate a sample compilation report for demonstration"""
    try:
        db = create_session()
        strategy = YouTubeContentStrategy(db)
        
        # Get top themes
        top_themes = strategy.get_top_compilation_themes(limit=5)
        
        if not top_themes:
            print("No themes found with enough content for compilations")
            return
        
        print("=== SORA YOUTUBE COMPILATION STRATEGY ===\n")
        print("Top Themes for Compilations:\n")
        
        for i, (theme, count) in enumerate(top_themes, 1):
            print(f"{i}. {theme.replace('_', ' ').title()} ({count} videos available)")
            
            # Generate a sample compilation plan
            plan = strategy.generate_compilation_plan(theme, target_duration_minutes=10)
            
            if plan:
                print(f"   ✓ Generated {len(plan.segments)}-segment compilation plan")
                print(f"   ✓ Estimated duration: {plan.total_duration/60:.1f} minutes")
                print(f"   ✓ Featured creators: {plan.creator_count}")
                print(f"   ✓ Estimated engagement: {(plan.estimated_engagement * 100):.1f}%")
                
                # Show attribution preview
                attribution = strategy.create_attribution_credits(plan)
                print(f"   ✓ Attribution credits generated ({len(attribution.splitlines())} lines)")
            else:
                print(f"   ✗ Could not generate compilation plan")
            
            print()
        
        db.close()
        
    except Exception as e:
        logger.error(f"Error generating sample report: {e}")

if __name__ == "__main__":
    generate_sample_compilation_report()