import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass
from sqlalchemy.orm import Session
from sqlalchemy import desc
from models.database import Creator, OutreachLog, Video

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class OutreachMessage:
    subject: str
    body: str
    template_used: str
    personalization_data: Dict

class CollaborationManager:
    def __init__(self, db_session: Session):
        self.db = db_session
        
        # Message templates for different creator tiers
        self.templates = {
            "permission_request": {
                "subject": "Permission Request - Your Sora Video for Compilation",
                "body": """Hi {creator_name},

I'm reaching out to request permission to feature your Sora video "{video_title}" in an upcoming YouTube compilation showcasing amazing {theme} content from the Sora community.

**What this means:**
• Your video would be included in a curated compilation (10-15 seconds)
• Full attribution with your Sora handle and profile link
• No editing of your original content
• You retain all rights to your work

**What you get:**
• Increased visibility for your Sora profile
• Connection with other top creators in the space
• Credit in the video description and end credits

If you're interested, simply reply with "YES" and I'll include your work. If not, no worries at all - just let me know and I'll make sure not to feature it.

Thanks for considering!

Best regards,
{sender_name}

P.S. You can see examples of our previous compilations at [your-channel-link] - we always give full credit to creators."""
            },
            
            "top_tier": {
                "subject": "Collaboration Opportunity - Featuring Your Amazing Sora Work",
                "body": """Hi {creator_name},

I've been following your work on Sora - your "{video_title}" was absolutely incredible! The {theme} content you create really stands out in the community.

I'm building a collaborative creator community focused on showcasing the best of what Sora creators are making. We're creating compilation content for YouTube that highlights exceptional work from creators like you, with full attribution and links back to your original content.

Would you be interested in being featured in our upcoming "{compilation_theme}" compilation? We'd include your work prominently and connect you with other top creators in this space.

This is completely free - we just want to celebrate great Sora content and help creators get more visibility.

Let me know if you're interested!

Best regards,
{sender_name}

P.S. You can see our previous compilations at [your-channel-link] - we always give full credit to creators."""
            },
            
            "mid_tier": {
                "subject": "Love Your Sora Videos - Feature Opportunity",
                "body": """Hey {creator_name},

Just discovered your Sora content and I'm really impressed with your "{video_title}" video! Your approach to {theme} content is unique.

I'm curating a showcase of talented Sora creators for a YouTube series. Would you be open to having your work featured with full credit and a link to your profile?

We're building a community that celebrates creativity on Sora, and we'd love to include your work in our upcoming compilation.

Thanks for considering!

{sender_name}"""
            },
            
            "rising_star": {
                "subject": "Your Sora Content is Great - Let's Feature You!",
                "body": """Hi {creator_name},

I came across your Sora videos and really like your creative approach! The {theme} content you're making shows a lot of potential.

I'm building a community of emerging creators and would love to feature your work in our upcoming YouTube showcase. It's a great way to get more eyes on your content and connect with other creators.

Interested in being included? We'd feature your best work with full attribution.

Cheers,
{sender_name}"""
            },
            
            "follow_up": {
                "subject": "Quick Follow-up: Sora Creator Collaboration",
                "body": """Hi {creator_name},

I hope you're doing well! I wanted to follow up on my message about featuring your Sora work in our YouTube compilation series.

We're specifically highlighting creators who make great {theme} content, and your videos would be a perfect fit.

If you're interested, I'd love to include "{video_title}" in our next compilation. We handle all the editing and just need your permission to feature it.

Let me know either way!

Best,
{sender_name}"""
            }
        }
    
    def identify_creator_tier(self, creator: Creator) -> str:
        """Identify which tier a creator belongs to based on their metrics"""
        # Get creator's top video
        top_video = self.db.query(Video).filter(
            Video.creator_id == creator.id
        ).order_by(desc(Video.engagement_rate)).first()
        
        if not top_video:
            return "rising_star"
        
        # Calculate metrics
        total_videos = len(creator.videos)
        avg_engagement_rate = creator.avg_engagement_rate or 0
        total_engagement = creator.total_engagement or 0
        
        # Tier classification logic
        if total_engagement > 10000 and avg_engagement_rate > 0.1:
            return "top_tier"
        elif total_engagement > 1000 and avg_engagement_rate > 0.05:
            return "mid_tier"
        else:
            return "rising_star"
    
    def generate_permission_message(self, creator: Creator, video: Video, sender_name: str = "Harp") -> OutreachMessage:
        """Generate permission request message for a creator"""
        try:
            template = self.templates['permission_request']
            
            # Get creator's niche/theme
            theme = self.identify_creator_niche(creator)
            
            # Personalize message
            personalization_data = {
                'creator_name': creator.handle,
                'video_title': video.title or "your video",
                'theme': theme,
                'sender_name': sender_name
            }
            
            # Format message
            subject = template['subject'].format(**personalization_data)
            body = template['body'].format(**personalization_data)
            
            return OutreachMessage(
                subject=subject,
                body=body,
                template_used='permission_request',
                personalization_data=personalization_data
            )
            
        except Exception as e:
            logger.error(f"Error generating permission message: {e}")
            return None
    
    def identify_creator_niche(self, creator: Creator) -> str:
        """Identify the creator's main content theme/niche"""
        # Get all video titles and prompts for this creator
        videos = self.db.query(Video).filter(Video.creator_id == creator.id).all()
        
        if not videos:
            return "general"
        
        # Extract themes from all videos
        themes = []
        for video in videos:
            text = f"{video.title or ''} {video.prompt or ''}"
            # Simple theme extraction - look for common keywords
            theme_keywords = self.extract_content_themes(text)
            themes.extend(theme_keywords)
        
        # Return most common theme
        if themes:
            from collections import Counter
            most_common = Counter(themes).most_common(1)
            return most_common[0][0] if most_common else "general"
        
        return "general"
    
    def extract_content_themes(self, text: str) -> List[str]:
        """Extract content themes from text"""
        if not text:
            return []
        
        text = text.lower()
        
        # Define theme categories and keywords
        theme_keywords = {
            'nature': ['landscape', 'nature', 'forest', 'mountain', 'ocean', 'sky', 'trees', 'wildlife'],
            'animals': ['cat', 'dog', 'animal', 'pet', 'bird', 'fish', 'horse', 'wildlife'],
            'people': ['person', 'people', 'man', 'woman', 'child', 'portrait', 'face'],
            'abstract': ['abstract', 'art', 'pattern', 'design', 'geometric', 'fractal'],
            'technology': ['robot', 'ai', 'tech', 'computer', 'digital', 'futuristic', 'space'],
            'fantasy': ['fantasy', 'magic', 'dragon', 'wizard', 'mythical', 'enchanted'],
            'urban': ['city', 'urban', 'street', 'building', 'architecture', 'modern'],
            'vintage': ['vintage', 'retro', 'classic', 'old', 'historical', 'nostalgic'],
            'food': ['food', 'cooking', 'restaurant', 'dish', 'meal', 'chef'],
            'sports': ['sport', 'game', 'player', 'athlete', 'competition', 'fitness']
        }
        
        found_themes = []
        for theme, keywords in theme_keywords.items():
            if any(keyword in text for keyword in keywords):
                found_themes.append(theme)
        
        return found_themes
    
    def get_creator_top_video(self, creator_id: int) -> Optional[Video]:
        """Get the creator's top performing video"""
        return self.db.query(Video).filter(
            Video.creator_id == creator_id
        ).order_by(desc(Video.engagement_rate)).first()
    
    def generate_outreach_message(self, creator: Creator, template_type: str = None, 
                                custom_theme: str = None, sender_name: str = "Harp") -> OutreachMessage:
        """Generate personalized outreach message for a creator"""
        
        # Determine template type if not specified
        if not template_type:
            template_type = self.identify_creator_tier(creator)
        
        # Get creator's niche/theme
        if not custom_theme:
            theme = self.identify_creator_niche(creator)
        else:
            theme = custom_theme
        
        # Get creator's top video
        top_video = self.get_creator_top_video(creator.id)
        video_title = top_video.title if top_video else "your recent video"
        
        # Get template
        template = self.templates.get(template_type, self.templates['mid_tier'])
        
        # Personalize message
        personalization_data = {
            'creator_name': creator.handle,
            'video_title': video_title,
            'theme': theme,
            'sender_name': sender_name,
            'compilation_theme': f"Best {theme} Content"
        }
        
        # Format message
        subject = template['subject'].format(**personalization_data)
        body = template['body'].format(**personalization_data)
        
        return OutreachMessage(
            subject=subject,
            body=body,
            template_used=template_type,
            personalization_data=personalization_data
        )
    
    def send_outreach(self, creator: Creator, message: OutreachMessage, 
                     platform: str = "email") -> bool:
        """Send outreach message and log it"""
        try:
            # In a real implementation, this would actually send the message
            # For now, we'll just log it as "sent"
            
            # Create outreach log entry
            outreach_log = OutreachLog(
                creator_id=creator.id,
                message_template=message.template_used,
                message_sent=message.body,
                response_status='pending',
                sent_at=datetime.now()
            )
            
            self.db.add(outreach_log)
            
            # Update creator contact status
            creator.contact_status = 'contacted'
            creator.updated_at = datetime.now()
            
            self.db.commit()
            
            logger.info(f"Outreach sent to {creator.handle} using {message.template_used} template")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send outreach to {creator.handle}: {e}")
            self.db.rollback()
            return False
    
    def batch_outreach(self, creators: List[Creator], template_type: str = None, 
                      sender_name: str = "Harp", limit: int = 10) -> Dict:
        """Send outreach to multiple creators"""
        results = {
            'total_attempted': len(creators),
            'successful': 0,
            'failed': 0,
            'skipped': 0,
            'errors': []
        }
        
        for i, creator in enumerate(creators[:limit]):
            try:
                # Skip if already contacted recently (within 7 days)
                recent_outreach = self.db.query(OutreachLog).filter(
                    OutreachLog.creator_id == creator.id,
                    OutreachLog.sent_at >= datetime.now() - timedelta(days=7)
                ).first()
                
                if recent_outreach:
                    logger.info(f"Skipping {creator.handle} - contacted recently")
                    results['skipped'] += 1
                    continue
                
                # Generate and send message
                message = self.generate_outreach_message(creator, template_type, sender_name=sender_name)
                success = self.send_outreach(creator, message)
                
                if success:
                    results['successful'] += 1
                else:
                    results['failed'] += 1
                
                # Add delay between sends to avoid rate limiting
                import time
                time.sleep(2)
                
            except Exception as e:
                logger.error(f"Error in batch outreach for {creator.handle}: {e}")
                results['failed'] += 1
                results['errors'].append(str(e))
        
        return results
    
    def track_response(self, creator_id: int, response_text: str, 
                      status: str = 'accepted') -> bool:
        """Track a response from a creator"""
        try:
            # Find the most recent outreach to this creator
            recent_outreach = self.db.query(OutreachLog).filter(
                OutreachLog.creator_id == creator_id
            ).order_by(OutreachLog.sent_at.desc()).first()
            
            if not recent_outreach:
                logger.warning(f"No recent outreach found for creator {creator_id}")
                return False
            
            # Update outreach log
            recent_outreach.response_status = status
            recent_outreach.response_text = response_text
            recent_outreach.responded_at = datetime.now()
            
            # Update creator status
            creator = self.db.query(Creator).filter(Creator.id == creator_id).first()
            if creator:
                creator.contact_status = status
                creator.updated_at = datetime.now()
            
            self.db.commit()
            
            logger.info(f"Response tracked for {creator.handle}: {status}")
            return True
            
        except Exception as e:
            logger.error(f"Error tracking response: {e}")
            self.db.rollback()
            return False
    
    def analyze_outreach_effectiveness(self) -> Dict:
        """Analyze the effectiveness of outreach campaigns"""
        try:
            # Get all outreach logs from last 30 days
            thirty_days_ago = datetime.now() - timedelta(days=30)
            outreach_logs = self.db.query(OutreachLog).filter(
                OutreachLog.sent_at >= thirty_days_ago
            ).all()
            
            if not outreach_logs:
                return {"message": "No outreach data available"}
            
            # Analyze by template
            template_stats = {}
            for log in outreach_logs:
                template = log.message_template
                if template not in template_stats:
                    template_stats[template] = {
                        'sent': 0,
                        'responses': 0,
                        'accepted': 0,
                        'declined': 0,
                        'pending': 0
                    }
                
                template_stats[template]['sent'] += 1
                
                if log.response_status == 'accepted':
                    template_stats[template]['accepted'] += 1
                    template_stats[template]['responses'] += 1
                elif log.response_status == 'declined':
                    template_stats[template]['declined'] += 1
                    template_stats[template]['responses'] += 1
                elif log.response_status == 'pending':
                    template_stats[template]['pending'] += 1
            
            # Calculate response rates
            for template, stats in template_stats.items():
                stats['response_rate'] = stats['responses'] / max(stats['sent'], 1)
                stats['acceptance_rate'] = stats['accepted'] / max(stats['responses'], 1)
            
            # Time-based analysis
            response_times = []
            for log in outreach_logs:
                if log.responded_at and log.sent_at:
                    response_time = (log.responded_at - log.sent_at).total_seconds() / 3600  # Hours
                    response_times.append(response_time)
            
            analysis = {
                'total_outreach_sent': len(outreach_logs),
                'total_responses': sum(1 for log in outreach_logs if log.response_status in ['accepted', 'declined']),
                'overall_response_rate': sum(1 for log in outreach_logs if log.response_status in ['accepted', 'declined']) / max(len(outreach_logs), 1),
                'template_effectiveness': template_stats,
                'avg_response_time_hours': np.mean(response_times) if response_times else 0,
                'recent_activity': {
                    'last_7_days': sum(1 for log in outreach_logs if log.sent_at >= datetime.now() - timedelta(days=7)),
                    'last_30_days': len(outreach_logs)
                }
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing outreach effectiveness: {e}")
            return {}
    
    def generate_outreach_recommendations(self, limit: int = 20) -> List[Dict]:
        """Generate list of creators recommended for outreach"""
        try:
            # Get creators who haven't been contacted or haven't responded
            creators = self.db.query(Creator).filter(
                Creator.rank_score > 0,  # Has some ranking
                Creator.contact_status.in_(['not_contacted', 'no_response'])
            ).order_by(desc(Creator.rank_score)).limit(limit).all()
            
            recommendations = []
            for creator in creators:
                top_video = self.get_creator_top_video(creator.id)
                niche = self.identify_creator_niche(creator)
                tier = self.identify_creator_tier(creator)
                
                recommendations.append({
                    'creator_id': creator.id,
                    'handle': creator.handle,
                    'rank_score': creator.rank_score,
                    'total_videos': creator.total_videos,
                    'avg_engagement_rate': creator.avg_engagement_rate,
                    'top_video_title': top_video.title if top_video else None,
                    'niche': niche,
                    'recommended_template': tier,
                    'profile_url': creator.profile_url,
                    'contact_status': creator.contact_status
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating outreach recommendations: {e}")
            return []
    
    def add_creator_notes(self, creator_id: int, notes: str) -> bool:
        """Add notes to a creator's profile"""
        try:
            creator = self.db.query(Creator).filter(Creator.id == creator_id).first()
            if not creator:
                return False
            
            # Append new notes to existing notes
            existing_notes = creator.notes or ""
            if existing_notes:
                existing_notes += "\n\n"
            
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
            creator.notes = existing_notes + f"[{timestamp}] {notes}"
            creator.updated_at = datetime.now()
            
            self.db.commit()
            return True
            
        except Exception as e:
            logger.error(f"Error adding creator notes: {e}")
            self.db.rollback()
            return False

# Usage example
if __name__ == "__main__":
    from models.database import create_session
    
    db = create_session()
    manager = CollaborationManager(db)
    
    # Get some creators to test with
    creators = db.query(Creator).limit(5).all()
    
    print("=== GENERATING OUTREACH RECOMMENDATIONS ===")
    recommendations = manager.generate_outreach_recommendations(limit=10)
    
    for rec in recommendations:
        print(f"\nCreator: {rec['handle']}")
        print(f"Rank Score: {rec['rank_score']:.1f}")
        print(f"Niche: {rec['niche']}")
        print(f"Recommended Template: {rec['recommended_template']}")
        print(f"Top Video: {rec['top_video_title']}")
    
    print("\n=== SAMPLE OUTREACH MESSAGE ===")
    if creators:
        sample_message = manager.generate_outreach_message(creators[0], sender_name="Harp")
        print(f"Subject: {sample_message.subject}")
        print(f"Body:\n{sample_message.body}")