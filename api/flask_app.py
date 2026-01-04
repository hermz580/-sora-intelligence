import os
import logging
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc, func
from werkzeug.exceptions import BadRequest, NotFound

from models.database import (
    create_session, init_database, Video, Creator, Trend, 
    OutreachLog, AnalyticsSnapshot, StyleTag
)
from analytics.trend_analyzer import TrendAnalyzer
from outreach.collaboration_manager import CollaborationManager
from api.routes import download_bp, curation_bp

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key')

# Enable CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Database session management
def get_db() -> Session:
    """Get database session"""
    return create_session()

# API Routes

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

# Video endpoints
@app.route('/api/videos', methods=['GET'])
def get_videos():
    """Get videos with pagination and filtering"""
    try:
        db = get_db()
        
        # Get query parameters
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 50))
        creator_id = request.args.get('creator_id', type=int)
        min_engagement = request.args.get('min_engagement', type=float)
        sort_by = request.args.get('sort_by', 'scraped_at')
        sort_order = request.args.get('sort_order', 'desc')
        
        # Build query
        query = db.query(Video)
        
        if creator_id:
            query = query.filter(Video.creator_id == creator_id)
        
        if min_engagement:
            query = query.filter(Video.engagement_rate >= min_engagement)
        
        # Apply sorting
        if sort_by == 'engagement_rate':
            sort_column = Video.engagement_rate
        elif sort_by == 'view_count':
            sort_column = Video.view_count
        elif sort_by == 'like_count':
            sort_column = Video.like_count
        else:
            sort_column = Video.scraped_at
        
        if sort_order == 'asc':
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))
        
        # Apply pagination
        total = query.count()
        videos = query.offset((page - 1) * per_page).limit(per_page).all()
        
        # Convert to JSON-serializable format
        video_data = []
        for video in videos:
            video_data.append({
                'id': video.id,
                'video_id': video.video_id,
                'url': video.url,
                'title': video.title,
                'description': video.description,
                'prompt': video.prompt,
                'creator_handle': video.creator.handle if video.creator else None,
                'creator_id': video.creator_id,
                'view_count': video.view_count,
                'like_count': video.like_count,
                'comment_count': video.comment_count,
                'share_count': video.share_count,
                'engagement_rate': video.engagement_rate,
                'duration_seconds': video.duration_seconds,
                'aspect_ratio': video.aspect_ratio,
                'resolution': video.resolution,
                'thumbnail_url': video.thumbnail_url,
                'upload_timestamp': video.upload_timestamp.isoformat() if video.upload_timestamp else None,
                'scraped_at': video.scraped_at.isoformat() if video.scraped_at else None
            })
        
        return jsonify({
            'videos': video_data,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total,
                'pages': (total + per_page - 1) // per_page
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting videos: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/videos/<int:video_id>', methods=['GET'])
def get_video(video_id):
    """Get single video by ID"""
    try:
        db = get_db()
        video = db.query(Video).filter(Video.id == video_id).first()
        
        if not video:
            return jsonify({'error': 'Video not found'}), 404
        
        return jsonify({
            'id': video.id,
            'video_id': video.video_id,
            'url': video.url,
            'title': video.title,
            'description': video.description,
            'prompt': video.prompt,
            'creator_handle': video.creator.handle if video.creator else None,
            'creator_id': video.creator_id,
            'view_count': video.view_count,
            'like_count': video.like_count,
            'comment_count': video.comment_count,
            'share_count': video.share_count,
            'engagement_rate': video.engagement_rate,
            'duration_seconds': video.duration_seconds,
            'aspect_ratio': video.aspect_ratio,
            'resolution': video.resolution,
            'thumbnail_url': video.thumbnail_url,
            'upload_timestamp': video.upload_timestamp.isoformat() if video.upload_timestamp else None,
            'scraped_at': video.scraped_at.isoformat() if video.scraped_at else None,
            'style_tags': [tag.tag for tag in video.style_tags]
        })
        
    except Exception as e:
        logger.error(f"Error getting video: {e}")
        return jsonify({'error': str(e)}), 500

# Creator endpoints
@app.route('/api/creators', methods=['GET'])
def get_creators():
    """Get creators with pagination and filtering"""
    try:
        db = get_db()
        
        # Get query parameters
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 50))
        contact_status = request.args.get('contact_status')
        min_rank_score = request.args.get('min_rank_score', type=float)
        sort_by = request.args.get('sort_by', 'rank_score')
        sort_order = request.args.get('sort_order', 'desc')
        
        # Build query
        query = db.query(Creator)
        
        if contact_status:
            query = query.filter(Creator.contact_status == contact_status)
        
        if min_rank_score:
            query = query.filter(Creator.rank_score >= min_rank_score)
        
        # Apply sorting
        if sort_by == 'total_videos':
            sort_column = Creator.total_videos
        elif sort_by == 'total_engagement':
            sort_column = Creator.total_engagement
        elif sort_by == 'avg_engagement_rate':
            sort_column = Creator.avg_engagement_rate
        else:
            sort_column = Creator.rank_score
        
        if sort_order == 'asc':
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))
        
        # Apply pagination
        total = query.count()
        creators = query.offset((page - 1) * per_page).limit(per_page).all()
        
        # Convert to JSON-serializable format
        creator_data = []
        for creator in creators:
            creator_data.append({
                'id': creator.id,
                'handle': creator.handle,
                'profile_url': creator.profile_url,
                'total_videos': creator.total_videos,
                'total_views': creator.total_views,
                'total_engagement': creator.total_engagement,
                'avg_engagement_rate': creator.avg_engagement_rate,
                'rank_score': creator.rank_score,
                'contact_status': creator.contact_status,
                'email': creator.email,
                'notes': creator.notes,
                'created_at': creator.created_at.isoformat() if creator.created_at else None,
                'updated_at': creator.updated_at.isoformat() if creator.updated_at else None
            })
        
        return jsonify({
            'creators': creator_data,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total,
                'pages': (total + per_page - 1) // per_page
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting creators: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/creators/ranked', methods=['GET'])
def get_ranked_creators():
    """Get creators ranked by their score"""
    try:
        db = get_db()
        analyzer = TrendAnalyzer(db)
        
        # Get ranked creators
        ranked_creators = analyzer.rank_creators()
        
        return jsonify({
            'creators': ranked_creators,
            'total': len(ranked_creators)
        })
        
    except Exception as e:
        logger.error(f"Error getting ranked creators: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/creators/<int:creator_id>', methods=['GET'])
def get_creator(creator_id):
    """Get single creator by ID"""
    try:
        db = get_db()
        creator = db.query(Creator).filter(Creator.id == creator_id).first()
        
        if not creator:
            return jsonify({'error': 'Creator not found'}), 404
        
        # Get creator's videos
        videos = db.query(Video).filter(Video.creator_id == creator_id).order_by(desc(Video.engagement_rate)).limit(10).all()
        
        video_data = []
        for video in videos:
            video_data.append({
                'id': video.id,
                'title': video.title,
                'url': video.url,
                'engagement_rate': video.engagement_rate,
                'view_count': video.view_count,
                'like_count': video.like_count,
                'scraped_at': video.scraped_at.isoformat() if video.scraped_at else None
            })
        
        return jsonify({
            'id': creator.id,
            'handle': creator.handle,
            'profile_url': creator.profile_url,
            'total_videos': creator.total_videos,
            'total_views': creator.total_views,
            'total_engagement': creator.total_engagement,
            'avg_engagement_rate': creator.avg_engagement_rate,
            'rank_score': creator.rank_score,
            'contact_status': creator.contact_status,
            'email': creator.email,
            'notes': creator.notes,
            'created_at': creator.created_at.isoformat() if creator.created_at else None,
            'updated_at': creator.updated_at.isoformat() if creator.updated_at else None,
            'top_videos': video_data
        })
        
    except Exception as e:
        logger.error(f"Error getting creator: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/creators/<int:creator_id>', methods=['PUT'])
def update_creator(creator_id):
    """Update creator information"""
    try:
        db = get_db()
        creator = db.query(Creator).filter(Creator.id == creator_id).first()
        
        if not creator:
            return jsonify({'error': 'Creator not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'email' in data:
            creator.email = data['email']
        if 'notes' in data:
            creator.notes = data['notes']
        if 'contact_status' in data:
            creator.contact_status = data['contact_status']
        
        creator.updated_at = datetime.now()
        
        db.commit()
        
        return jsonify({
            'id': creator.id,
            'handle': creator.handle,
            'contact_status': creator.contact_status,
            'email': creator.email,
            'notes': creator.notes,
            'updated_at': creator.updated_at.isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error updating creator: {e}")
        db.rollback()
        return jsonify({'error': str(e)}), 500

# Analytics endpoints
@app.route('/api/analytics/summary', methods=['GET'])
def get_analytics_summary():
    """Get analytics summary"""
    try:
        db = get_db()
        analyzer = TrendAnalyzer(db)
        
        # Get engagement metrics
        metrics = analyzer.calculate_engagement_metrics()
        
        # Get trending themes
        trending_themes = analyzer.extract_trending_themes(limit=10)
        
        # Get aspect ratio trends
        aspect_ratios = analyzer.detect_aspect_ratio_trends()
        
        return jsonify({
            'metrics': metrics,
            'trending_themes': [
                {
                    'theme': theme.value,
                    'occurrences': theme.occurrences,
                    'total_engagement': theme.total_engagement,
                    'avg_engagement_rate': theme.avg_engagement_rate
                }
                for theme in trending_themes
            ],
            'aspect_ratio_trends': aspect_ratios
        })
        
    except Exception as e:
        logger.error(f"Error getting analytics summary: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/analytics/viral', methods=['GET'])
def get_viral_content():
    """Get viral content analysis"""
    try:
        db = get_db()
        analyzer = TrendAnalyzer(db)
        
        threshold = request.args.get('threshold', 90, type=int)
        viral_videos = analyzer.identify_viral_content(threshold_percentile=threshold)
        
        return jsonify({
            'viral_videos': viral_videos,
            'threshold_percentile': threshold,
            'total_viral': len(viral_videos)
        })
        
    except Exception as e:
        logger.error(f"Error getting viral content: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/analytics/trends', methods=['GET'])
def get_trends():
    """Get trend analysis"""
    try:
        db = get_db()
        analyzer = TrendAnalyzer(db)
        
        # Get prompt analysis
        prompt_analysis = analyzer.analyze_prompt_patterns()
        
        return jsonify({
            'prompt_analysis': prompt_analysis
        })
        
    except Exception as e:
        logger.error(f"Error getting trends: {e}")
        return jsonify({'error': str(e)}), 500

# Outreach endpoints
@app.route('/api/outreach/recommendations', methods=['GET'])
def get_outreach_recommendations():
    """Get outreach recommendations"""
    try:
        db = get_db()
        manager = CollaborationManager(db)
        
        limit = request.args.get('limit', 20, type=int)
        recommendations = manager.generate_outreach_recommendations(limit=limit)
        
        return jsonify({
            'recommendations': recommendations,
            'total': len(recommendations)
        })
        
    except Exception as e:
        logger.error(f"Error getting outreach recommendations: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/outreach/send', methods=['POST'])
def send_outreach():
    """Send outreach message to a creator"""
    try:
        db = get_db()
        manager = CollaborationManager(db)
        
        data = request.get_json()
        creator_id = data.get('creator_id')
        template_type = data.get('template_type', 'mid_tier')
        sender_name = data.get('sender_name', 'Harp')
        
        if not creator_id:
            return jsonify({'error': 'Creator ID is required'}), 400
        
        # Get creator
        creator = db.query(Creator).filter(Creator.id == creator_id).first()
        if not creator:
            return jsonify({'error': 'Creator not found'}), 404
        
        # Generate and send message
        message = manager.generate_outreach_message(
            creator, 
            template_type=template_type, 
            sender_name=sender_name
        )
        
        success = manager.send_outreach(creator, message)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Outreach sent successfully',
                'creator_id': creator_id,
                'template_used': message.template_used
            })
        else:
            return jsonify({'error': 'Failed to send outreach'}), 500
            
    except Exception as e:
        logger.error(f"Error sending outreach: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/outreach/batch', methods=['POST'])
def send_batch_outreach():
    """Send batch outreach to multiple creators"""
    try:
        db = get_db()
        manager = CollaborationManager(db)
        
        data = request.get_json()
        creator_ids = data.get('creator_ids', [])
        template_type = data.get('template_type', 'mid_tier')
        sender_name = data.get('sender_name', 'Harp')
        
        if not creator_ids:
            return jsonify({'error': 'Creator IDs are required'}), 400
        
        # Get creators
        creators = db.query(Creator).filter(Creator.id.in_(creator_ids)).all()
        
        # Send batch outreach
        results = manager.batch_outreach(
            creators,
            template_type=template_type,
            sender_name=sender_name,
            limit=len(creators)
        )
        
        return jsonify(results)
        
    except Exception as e:
        logger.error(f"Error sending batch outreach: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/outreach/effectiveness', methods=['GET'])
def get_outreach_effectiveness():
    """Get outreach effectiveness analysis"""
    try:
        db = get_db()
        manager = CollaborationManager(db)
        
        analysis = manager.analyze_outreach_effectiveness()
        
        return jsonify(analysis)
        
    except Exception as e:
        logger.error(f"Error getting outreach effectiveness: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/outreach/track-response', methods=['POST'])
def track_response():
    """Track a response from a creator"""
    try:
        db = get_db()
        manager = CollaborationManager(db)
        
        data = request.get_json()
        creator_id = data.get('creator_id')
        response_text = data.get('response_text', '')
        status = data.get('status', 'accepted')
        
        if not creator_id:
            return jsonify({'error': 'Creator ID is required'}), 400
        
        success = manager.track_response(creator_id, response_text, status)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Response tracked successfully'
            })
        else:
            return jsonify({'error': 'Failed to track response'}), 500
            
    except Exception as e:
        logger.error(f"Error tracking response: {e}")
        return jsonify({'error': str(e)}), 500

# Download and Curation endpoints
@app.route('/api/ok-override/<video_id>', methods=['POST'])
def ok_override_download(video_id):
    """OK Override - Download video with explicit reasoning"""
    try:
        data = request.get_json()
        reason = data.get('reason', 'Pre-curation for quality check')
        
        # Import here to avoid circular imports
        from downloader.video_downloader import CurationManager
        
        curation_manager = CurationManager()
        success = curation_manager.ok_override_download(video_id, reason)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'OK Override granted for video {video_id}',
                'video_id': video_id,
                'reason': reason,
                'status': 'downloaded_pending_review',
                'audit_trail': 'logged'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'OK Override failed - video not found or download error'
            }), 500
            
    except Exception as e:
        logger.error(f"Error in OK override for {video_id}: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/curation/status', methods=['GET'])
def get_curation_status():
    """Get curation status with OK override tracking"""
    try:
        from downloader.video_downloader import VideoDownloader
        
        downloader = VideoDownloader()
        summary = downloader.get_curation_summary()
        
        return jsonify({
            'success': True,
            'curation_summary': summary,
            'ok_override_summary': {
                'total_override_downloads': summary.get('total_downloaded', 0),
                'pending_review': summary.get('pending', 0),
                'curated': summary.get('curated', 0),
                'removed_due_to_objections': summary.get('removed', 0),
                'flagged_for_review': summary.get('flagged', 0),
                'total_storage_gb': round(summary.get('total_size_gb', 0), 2)
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting curation status: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/curation/curate/<video_id>', methods=['POST'])
def curate_video(video_id):
    """Curate a video (move from pending to curated)"""
    try:
        data = request.get_json()
        notes = data.get('notes', '')
        
        from downloader.video_downloader import VideoDownloader
        downloader = VideoDownloader()
        success = downloader.curate_video(video_id, notes)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Video {video_id} curated successfully',
                'status': 'curated',
                'notes': notes
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Video not found or curation failed'
            }), 404
            
    except Exception as e:
        logger.error(f"Error curating video {video_id}: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/curation/remove/<video_id>', methods=['POST'])
def remove_video_curation(video_id):
    """Remove a video (due to creator objection or other issues)"""
    try:
        data = request.get_json()
        reason = data.get('reason', 'Creator request')
        
        from downloader.video_downloader import VideoDownloader
        downloader = VideoDownloader()
        success = downloader.remove_video(video_id, reason)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Video {video_id} removed',
                'action': 'moved_to_removed_folder',
                'reason': reason
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Video not found or removal failed'
            }), 404
            
    except Exception as e:
        logger.error(f"Error removing video {video_id}: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/curation/flag/<video_id>', methods=['POST'])
def flag_video_curation(video_id):
    """Flag a video for review"""
    try:
        data = request.get_json()
        reason = data.get('reason', 'Needs review')
        severity = data.get('severity', 'low')
        
        from downloader.video_downloader import VideoDownloader
        downloader = VideoDownloader()
        success = downloader.flag_video(video_id, reason, severity)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Video {video_id} flagged for review',
                'severity': severity,
                'reason': reason,
                'status': 'under_review'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Video not found or flagging failed'
            }), 404
            
    except Exception as e:
        logger.error(f"Error flagging video {video_id}: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/curation/request-permission/<video_id>', methods=['POST'])
def request_creator_permission(video_id):
    """Request permission from creator to use their video"""
    try:
        from downloader.video_downloader import CurationManager
        
        curation_manager = CurationManager()
        
        # Get video and creator info
        db = create_session()
        video = db.query(Video).filter(Video.video_id == video_id).first()
        
        if not video or not video.creator:
            return jsonify({
                'success': False,
                'message': 'Video or creator not found'
            }), 404
        
        success = curation_manager.request_creator_permission(
            video_id, 
            video.creator.handle
        )
        
        db.close()
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Permission request sent to @{video.creator.handle}',
                'creator_handle': video.creator.handle,
                'video_id': video_id
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to send permission request'
            }), 500
            
    except Exception as e:
        logger.error(f"Error requesting permission: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/curation/handle-objection/<video_id>', methods=['POST'])
def handle_creator_objection(video_id):
    """Handle creator objection and remove video"""
    try:
        data = request.get_json()
        creator_handle = data.get('creator_handle')
        objection_reason = data.get('objection_reason', 'No reason provided')
        
        from downloader.video_downloader import CurationManager
        curation_manager = CurationManager()
        success = curation_manager.handle_creator_objection(
            video_id, 
            creator_handle, 
            objection_reason
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Creator objection handled for {video_id}',
                'action': 'video_removed',
                'reason': objection_reason,
                'creator_relationship': 'updated_to_declined'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to handle creator objection'
            }), 500
            
    except Exception as e:
        logger.error(f"Error handling objection: {e}")
        return jsonify({'error': str(e)}), 500

# Dashboard endpoints
@app.route('/api/dashboard/summary', methods=['GET'])
def get_dashboard_summary():
    """Get dashboard summary data"""
    try:
        db = get_db()
        analyzer = TrendAnalyzer(db)
        
        # Get basic stats
        total_videos = db.query(Video).count()
        total_creators = db.query(Creator).count()
        total_outreach = db.query(OutreachLog).count()
        
        # Get recent activity (last 7 days)
        seven_days_ago = datetime.now() - timedelta(days=7)
        recent_videos = db.query(Video).filter(Video.scraped_at >= seven_days_ago).count()
        recent_outreach = db.query(OutreachLog).filter(OutreachLog.sent_at >= seven_days_ago).count()
        
        # Get trending themes
        trending_themes = analyzer.extract_trending_themes(limit=10)
        
        # Get top creators
        top_creators = db.query(Creator).order_by(desc(Creator.rank_score)).limit(10).all()
        
        creator_data = []
        for creator in top_creators:
            creator_data.append({
                'handle': creator.handle,
                'rank_score': creator.rank_score,
                'total_videos': creator.total_videos,
                'contact_status': creator.contact_status
            })
        
        return jsonify({
            'stats': {
                'total_videos': total_videos,
                'total_creators': total_creators,
                'total_outreach': total_outreach,
                'recent_videos': recent_videos,
                'recent_outreach': recent_outreach
            },
            'trending_themes': [
                {
                    'theme': theme.value,
                    'occurrences': theme.occurrences
                }
                for theme in trending_themes[:5]
            ],
            'top_creators': creator_data
        })
        
    except Exception as e:
        logger.error(f"Error getting dashboard summary: {e}")
        return jsonify({'error': str(e)}), 500

# Register blueprints
app.register_blueprint(download_bp, url_prefix='/api/download')
app.register_blueprint(curation_bp, url_prefix='/api/curation')

# Initialize database on startup
def initialize_database():
    """Initialize database on startup"""
    try:
        init_database()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing database: {e}")

# Run initialization
with app.app_context():
    initialize_database()

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad request'}), 400

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Get configuration from environment
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Run the app
    app.run(host=host, port=port, debug=debug)