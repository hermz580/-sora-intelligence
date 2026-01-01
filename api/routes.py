from flask import Blueprint, request, jsonify
from downloader.video_downloader import VideoDownloader, CurationManager
from models.database import create_session
import logging

logger = logging.getLogger(__name__)

# Create Blueprint for download routes
download_bp = Blueprint('download', __name__)
curation_bp = Blueprint('curation', __name__)

@download_bp.route('/download/<video_id>', methods=['POST'])
def download_video(video_id):
    """Download a video with OK override"""
    try:
        data = request.get_json()
        reason = data.get('reason', 'Pre-curation for quality check')
        
        # Initialize curation manager
        curation_manager = CurationManager()
        
        # Use OK override to download
        success = curation_manager.ok_override_download(video_id, reason)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Video {video_id} downloaded with OK override',
                'reason': reason,
                'status': 'pending_review'
            })
        else:
            return jsonify({
                'success': False,
                'message': f'Failed to download video {video_id}'
            }), 500
            
    except Exception as e:
        logger.error(f"Error downloading video {video_id}: {e}")
        return jsonify({'error': str(e)}), 500

@download_bp.route('/download/batch', methods=['POST'])
def batch_download():
    """Batch download multiple videos"""
    try:
        data = request.get_json()
        video_ids = data.get('video_ids', [])
        reason = data.get('reason', 'Batch pre-curation')
        
        if not video_ids:
            return jsonify({'error': 'No video IDs provided'}), 400
        
        curation_manager = CurationManager()
        downloader = VideoDownloader()
        
        # Get video URLs from database
        db = create_session()
        videos_to_download = []
        
        for video_id in video_ids:
            video = db.query(Video).filter(Video.video_id == video_id).first()
            if video:
                videos_to_download.append({
                    'video_id': video_id,
                    'url': video.url,
                    'creator_handle': video.creator.handle if video.creator else 'unknown'
                })
        
        db.close()
        
        # Download videos with override
        downloaded = []
        for video_info in videos_to_download:
            success = curation_manager.ok_override_download(
                video_info['video_id'], 
                reason
            )
            if success:
                downloaded.append(video_info['video_id'])
        
        return jsonify({
            'success': True,
            'downloaded': downloaded,
            'total_requested': len(video_ids),
            'total_downloaded': len(downloaded)
        })
        
    except Exception as e:
        logger.error(f"Error in batch download: {e}")
        return jsonify({'error': str(e)}), 500

@curation_bp.route('/curate/<video_id>', methods=['POST'])
def curate_video(video_id):
    """Curate a downloaded video"""
    try:
        data = request.get_json()
        notes = data.get('notes', '')
        
        curation_manager = CurationManager()
        downloader = VideoDownloader()
        
        success = downloader.curate_video(video_id, notes)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Video {video_id} curated successfully',
                'notes': notes
            })
        else:
            return jsonify({
                'success': False,
                'message': f'Failed to curate video {video_id}'
            }), 500
            
    except Exception as e:
        logger.error(f"Error curating video {video_id}: {e}")
        return jsonify({'error': str(e)}), 500

@curation_bp.route('/remove/<video_id>', methods=['POST'])
def remove_video(video_id):
    """Remove a video due to creator objection or other issues"""
    try:
        data = request.get_json()
        reason = data.get('reason', 'Creator request')
        
        downloader = VideoDownloader()
        success = downloader.remove_video(video_id, reason)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Video {video_id} removed: {reason}',
                'action': 'moved_to_removed_folder'
            })
        else:
            return jsonify({
                'success': False,
                'message': f'Failed to remove video {video_id}'
            }), 500
            
    except Exception as e:
        logger.error(f"Error removing video {video_id}: {e}")
        return jsonify({'error': str(e)}), 500

@curation_bp.route('/flag/<video_id>', methods=['POST'])
def flag_video(video_id):
    """Flag a video for review"""
    try:
        data = request.get_json()
        reason = data.get('reason', 'Needs review')
        severity = data.get('severity', 'low')
        
        downloader = VideoDownloader()
        success = downloader.flag_video(video_id, reason, severity)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Video {video_id} flagged for review',
                'reason': reason,
                'severity': severity,
                'status': 'under_review'
            })
        else:
            return jsonify({
                'success': False,
                'message': f'Failed to flag video {video_id}'
            }), 500
            
    except Exception as e:
        logger.error(f"Error flagging video {video_id}: {e}")
        return jsonify({'error': str(e)}), 500

@curation_bp.route('/status', methods=['GET'])
def get_curation_status():
    """Get curation status summary"""
    try:
        downloader = VideoDownloader()
        summary = downloader.get_curation_summary()
        
        return jsonify({
            'success': True,
            'summary': summary,
            'breakdown': {
                'pending': summary.get('pending', 0),
                'curated': summary.get('curated', 0),
                'removed': summary.get('removed', 0),
                'flagged': summary.get('flagged', 0),
                'total_size_gb': round(summary.get('total_size_gb', 0), 2)
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting curation status: {e}")
        return jsonify({'error': str(e)}), 500

@curation_bp.route('/videos', methods=['GET'])
def get_downloaded_videos():
    """Get list of downloaded videos"""
    try:
        status = request.args.get('status', 'all')
        downloader = VideoDownloader()
        videos = downloader.get_downloaded_videos(status)
        
        video_list = []
        for video in videos:
            video_list.append({
                'video_id': video.video_id,
                'file_path': video.file_path,
                'file_size': video.file_size,
                'status': video.status,
                'curation_notes': video.curation_notes,
                'creator_permission': video.creator_permission
            })
        
        return jsonify({
            'success': True,
            'videos': video_list,
            'total': len(video_list)
        })
        
    except Exception as e:
        logger.error(f"Error getting downloaded videos: {e}")
        return jsonify({'error': str(e)}), 500

@curation_bp.route('/request-permission/<video_id>', methods=['POST'])
def request_permission(video_id):
    """Request permission from creator to use their video"""
    try:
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
                'creator_handle': video.creator.handle
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to send permission request'
            }), 500
            
    except Exception as e:
        logger.error(f"Error requesting permission: {e}")
        return jsonify({'error': str(e)}), 500

@curation_bp.route('/handle-objection/<video_id>', methods=['POST'])
def handle_objection(video_id):
    """Handle creator objection to video usage"""
    try:
        data = request.get_json()
        creator_handle = data.get('creator_handle')
        objection_reason = data.get('objection_reason', 'No reason provided')
        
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
                'reason': objection_reason
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to handle creator objection'
            }), 500
            
    except Exception as e:
        logger.error(f"Error handling objection: {e}")
        return jsonify({'error': str(e)}), 500

@curation_bp.route('/create-compilation', methods=['POST'])
def create_compilation():
    """Create compilation with downloaded videos"""
    try:
        data = request.get_json()
        theme = data.get('theme')
        video_ids = data.get('video_ids', [])
        compilation_name = data.get('compilation_name')
        
        if not all([theme, video_ids, compilation_name]):
            return jsonify({
                'success': False,
                'message': 'Missing required parameters'
            }), 400
        
        curation_manager = CurationManager()
        compilation_path = curation_manager.create_compilation_with_override(
            theme, video_ids, compilation_name
        )
        
        if compilation_path:
            return jsonify({
                'success': True,
                'message': f'Compilation "{compilation_name}" created',
                'path': compilation_path,
                'video_count': len(video_ids),
                'override_used': True
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to create compilation'
            }), 500
            
    except Exception as e:
        logger.error(f"Error creating compilation: {e}")
        return jsonify({'error': str(e)}), 500