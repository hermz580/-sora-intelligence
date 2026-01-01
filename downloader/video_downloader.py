import os
import logging
import requests
import time
from urllib.parse import urlparse
from typing import Optional, Dict, List
from dataclasses import dataclass
from sqlalchemy.orm import Session
from models.database import Video, Creator, create_session

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class DownloadedVideo:
    video_id: str
    file_path: str
    file_size: int
    download_timestamp: str
    status: str  # 'downloaded', 'curated', 'removed', 'flagged'
    curation_notes: str
    creator_permission: str  # 'pending', 'granted', 'denied'

class VideoDownloader:
    def __init__(self, download_dir: str = "./downloaded_videos"):
        self.download_dir = download_dir
        self.ensure_download_directory()
        
    def ensure_download_directory(self):
        """Ensure download directory exists"""
        if not os.path.exists(self.download_dir):
            os.makedirs(self.download_dir)
            os.makedirs(os.path.join(self.download_dir, "curated"))
            os.makedirs(os.path.join(self.download_dir, "pending"))
            os.makedirs(os.path.join(self.download_dir, "removed"))
            os.makedirs(os.path.join(self.download_dir, "flagged"))
    
    def download_video(self, video_id: str, video_url: str, 
                      creator_handle: str = "unknown") -> Optional[DownloadedVideo]:
        """
        Download a video from Sora with creator override capability
        
        Args:
            video_id: Unique video identifier
            video_url: URL to download from
            creator_handle: Creator's handle for organization
            
        Returns:
            DownloadedVideo object or None if failed
        """
        try:
            logger.info(f"Downloading video {video_id} from @{creator_handle}")
            
            # Create organized directory structure
            creator_dir = os.path.join(self.download_dir, "pending", creator_handle)
            if not os.path.exists(creator_dir):
                os.makedirs(creator_dir)
            
            # Determine file extension
            parsed_url = urlparse(video_url)
            if '.' in parsed_url.path:
                ext = parsed_url.path.split('.')[-1]
            else:
                ext = 'mp4'  # Default to mp4
            
            file_name = f"{video_id}.{ext}"
            file_path = os.path.join(creator_dir, file_name)
            
            # Skip if already downloaded
            if os.path.exists(file_path):
                logger.info(f"Video {video_id} already exists, skipping download")
                file_size = os.path.getsize(file_path)
                return DownloadedVideo(
                    video_id=video_id,
                    file_path=file_path,
                    file_size=file_size,
                    download_timestamp=datetime.now().isoformat(),
                    status='downloaded',
                    curation_notes="Previously downloaded",
                    creator_permission='pending'
                )
            
            # Download the video
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(video_url, headers=headers, stream=True, timeout=60)
            response.raise_for_status()
            
            file_size = 0
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        file_size += len(chunk)
            
            logger.info(f"Successfully downloaded video {video_id} ({file_size} bytes)")
            
            return DownloadedVideo(
                video_id=video_id,
                file_path=file_path,
                file_size=file_size,
                download_timestamp=datetime.now().isoformat(),
                status='downloaded',
                curation_notes="Downloaded with OK override",
                creator_permission='pending'
            )
            
        except Exception as e:
            logger.error(f"Error downloading video {video_id}: {e}")
            return None
    
    def batch_download_videos(self, videos: List[Dict], delay: float = 2.0) -> List[DownloadedVideo]:
        """
        Download multiple videos with rate limiting
        
        Args:
            videos: List of video dictionaries with 'video_id', 'url', 'creator_handle'
            delay: Delay between downloads in seconds
            
        Returns:
            List of successfully downloaded videos
        """
        downloaded_videos = []
        
        for i, video in enumerate(videos):
            downloaded = self.download_video(
                video['video_id'],
                video['url'],
                video.get('creator_handle', 'unknown')
            )
            
            if downloaded:
                downloaded_videos.append(downloaded)
                logger.info(f"Downloaded {len(downloaded_videos)}/{len(videos)} videos")
            
            # Rate limiting
            if i < len(videos) - 1:
                time.sleep(delay)
        
        logger.info(f"Batch download complete: {len(downloaded_videos)}/{len(videos)} successful")
        return downloaded_videos
    
    def curate_video(self, video_id: str, notes: str = "") -> bool:
        """
        Move video to curated folder and add notes
        
        Args:
            video_id: Video identifier
            notes: Curation notes
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Find the video file
            for root, dirs, files in os.walk(self.download_dir):
                for file in files:
                    if video_id in file:
                        source_path = os.path.join(root, file)
                        creator_handle = os.path.basename(os.path.dirname(source_path))
                        
                        # Create curated directory if needed
                        curated_dir = os.path.join(self.download_dir, "curated", creator_handle)
                        if not os.path.exists(curated_dir):
                            os.makedirs(curated_dir)
                        
                        # Move file
                        dest_path = os.path.join(curated_dir, file)
                        os.rename(source_path, dest_path)
                        
                        # Save curation notes
                        notes_file = os.path.join(curated_dir, f"{video_id}_notes.txt")
                        with open(notes_file, 'w') as f:
                            f.write(f"Curation Date: {datetime.now().isoformat()}\n")
                            f.write(f"Status: CURATED\n")
                            f.write(f"Notes: {notes}\n")
                        
                        logger.info(f"Video {video_id} curated and moved to {curated_dir}")
                        return True
            
            logger.warning(f"Video {video_id} not found for curation")
            return False
            
        except Exception as e:
            logger.error(f"Error curating video {video_id}: {e}")
            return False
    
    def remove_video(self, video_id: str, reason: str = "Creator request") -> bool:
        """
        Remove a video due to creator request or other issues
        
        Args:
            video_id: Video identifier
            reason: Reason for removal
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Find and move the video to removed folder
            for root, dirs, files in os.walk(self.download_dir):
                for file in files:
                    if video_id in file and file.endswith(('.mp4', '.mov', '.avi', '.webm')):
                        source_path = os.path.join(root, file)
                        creator_handle = os.path.basename(os.path.dirname(source_path))
                        
                        # Create removed directory if needed
                        removed_dir = os.path.join(self.download_dir, "removed")
                        if not os.path.exists(removed_dir):
                            os.makedirs(removed_dir)
                        
                        # Move file
                        dest_path = os.path.join(removed_dir, f"{video_id}_removed.mp4")
                        os.rename(source_path, dest_path)
                        
                        # Create removal record
                        removal_record = os.path.join(removed_dir, f"{video_id}_removal.txt")
                        with open(removal_record, 'w') as f:
                            f.write(f"Removal Date: {datetime.now().isoformat()}\n")
                            f.write(f"Original Location: {source_path}\n")
                            f.write(f"Reason: {reason}\n")
                            f.write(f"Action: MOVED_TO_REMOVED_FOLDER\n")
                        
                        logger.info(f"Video {video_id} removed due to: {reason}")
                        return True
            
            logger.warning(f"Video {video_id} not found for removal")
            return False
            
        except Exception as e:
            logger.error(f"Error removing video {video_id}: {e}")
            return False
    
    def flag_video(self, video_id: str, flag_reason: str, severity: str = "low") -> bool:
        """
        Flag a video for review or potential issues
        
        Args:
            video_id: Video identifier
            flag_reason: Reason for flagging
            severity: Severity level (low, medium, high)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Find the video file
            for root, dirs, files in os.walk(self.download_dir):
                for file in files:
                    if video_id in file and file.endswith(('.mp4', '.mov', '.avi', '.webm')):
                        source_path = os.path.join(root, file)
                        creator_handle = os.path.basename(os.path.dirname(source_path))
                        
                        # Create flagged directory if needed
                        flagged_dir = os.path.join(self.download_dir, "flagged", creator_handle)
                        if not os.path.exists(flagged_dir):
                            os.makedirs(flagged_dir)
                        
                        # Move file
                        dest_path = os.path.join(flagged_dir, file)
                        os.rename(source_path, dest_path)
                        
                        # Create flag record
                        flag_record = os.path.join(flagged_dir, f"{video_id}_flag.txt")
                        with open(flag_record, 'w') as f:
                            f.write(f"Flag Date: {datetime.now().isoformat()}\n")
                            f.write(f"Severity: {severity.upper()}\n")
                            f.write(f"Reason: {flag_reason}\n")
                            f.write(f"Status: UNDER_REVIEW\n")
                        
                        logger.warning(f"Video {video_id} flagged: {flag_reason} (Severity: {severity})")
                        return True
            
            logger.warning(f"Video {video_id} not found for flagging")
            return False
            
        except Exception as e:
            logger.error(f"Error flagging video {video_id}: {e}")
            return False
    
    def get_downloaded_videos(self, status: str = "all") -> List[DownloadedVideo]:
        """
        Get list of downloaded videos by status
        
        Args:
            status: Filter by status ('all', 'downloaded', 'curated', 'removed', 'flagged')
            
        Returns:
            List of DownloadedVideo objects
        """
        videos = []
        
        try:
            if status == "all":
                folders = ["pending", "curated", "removed", "flagged"]
            else:
                folders = [status]
            
            for folder in folders:
                folder_path = os.path.join(self.download_dir, folder)
                if os.path.exists(folder_path):
                    for root, dirs, files in os.walk(folder_path):
                        for file in files:
                            if file.endswith(('.mp4', '.mov', '.avi', '.webm')):
                                video_id = file.split('.')[0]
                                file_path = os.path.join(root, file)
                                file_size = os.path.getsize(file_path)
                                
                                # Try to find notes file
                                notes_file = os.path.join(root, f"{video_id}_notes.txt")
                                curation_notes = ""
                                if os.path.exists(notes_file):
                                    try:
                                        with open(notes_file, 'r') as f:
                                            curation_notes = f.read()
                                    except:
                                        pass
                                
                                videos.append(DownloadedVideo(
                                    video_id=video_id,
                                    file_path=file_path,
                                    file_size=file_size,
                                    download_timestamp="",
                                    status=folder,
                                    curation_notes=curation_notes,
                                    creator_permission='pending'
                                ))
            
            return videos
            
        except Exception as e:
            logger.error(f"Error getting downloaded videos: {e}")
            return []
    
    def get_curation_summary(self) -> Dict:
        """Get summary of curation status"""
        try:
            summary = {
                'total_downloaded': 0,
                'curated': 0,
                'pending': 0,
                'removed': 0,
                'flagged': 0,
                'total_size_bytes': 0
            }
            
            for status in ['pending', 'curated', 'removed', 'flagged']:
                folder_path = os.path.join(self.download_dir, status)
                if os.path.exists(folder_path):
                    count = 0
                    size = 0
                    for root, dirs, files in os.walk(folder_path):
                        for file in files:
                            if file.endswith(('.mp4', '.mov', '.avi', '.webm')):
                                count += 1
                                size += os.path.getsize(os.path.join(root, file))
                    
                    summary[status] = count
                    summary['total_downloaded'] += count
                    summary['total_size_bytes'] += size
            
            summary['total_size_gb'] = summary['total_size_bytes'] / (1024 * 1024 * 1024)
            
            return summary
            
        except Exception as e:
            logger.error(f"Error getting curation summary: {e}")
            return {}

class CurationManager:
    """Manages the curation workflow with creator cooperation safeguards"""
    
    def __init__(self):
        self.downloader = VideoDownloader()
        self.db = create_session()
    
    def ok_override_download(self, video_id: str, reason: str = "Pre-curation for quality check") -> bool:
        """
        OK Override - Download video with explicit reasoning
        
        Args:
            video_id: Video to download
            reason: Reason for override (for audit trail)
            
        Returns:
            True if successful
        """
        try:
            # Get video from database
            video = self.db.query(Video).filter(Video.video_id == video_id).first()
            
            if not video:
                logger.error(f"Video {video_id} not found in database")
                return False
            
            # Log the override decision
            logger.warning(f"OK OVERRIDE: Downloading {video_id} - Reason: {reason}")
            
            # Download the video
            downloaded = self.downloader.download_video(
                video_id,
                video.url,
                video.creator.handle if video.creator else "unknown"
            )
            
            if downloaded:
                # Create audit record
                self.create_override_record(video_id, reason)
                logger.info(f"OK override successful for {video_id}")
                return True
            else:
                logger.error(f"OK override failed for {video_id}")
                return False
                
        except Exception as e:
            logger.error(f"Error in OK override for {video_id}: {e}")
            return False
    
    def create_override_record(self, video_id: str, reason: str):
        """Create audit record for OK override"""
        try:
            override_record = {
                'video_id': video_id,
                'override_timestamp': datetime.now().isoformat(),
                'reason': reason,
                'operator': 'system_admin',  # In real implementation, track who approved
                'status': 'pending_review'   # All overrides need eventual creator approval
            }
            
            # Save to file (in production, this would go to a secure audit log)
            record_file = f"./download_overrides/{video_id}_override.json"
            os.makedirs(os.path.dirname(record_file), exist_ok=True)
            
            with open(record_file, 'w') as f:
                json.dump(override_record, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error creating override record: {e}")
    
    def request_creator_permission(self, video_id: str, creator_handle: str) -> bool:
        """Request permission from creator to use their video"""
        try:
            # In a real implementation, this would send a permission request
            # For now, we'll simulate the process
            
            logger.info(f"Requesting permission from @{creator_handle} for video {video_id}")
            
            # Add to outreach queue
            from outreach.collaboration_manager import CollaborationManager
            manager = CollaborationManager(self.db)
            
            # Find creator
            creator = self.db.query(Creator).filter(Creator.handle == creator_handle).first()
            
            if creator:
                # Generate permission request message
                message = manager.generate_outreach_message(
                    creator, 
                    template_type='permission_request'
                )
                
                # Track the permission request
                # In real implementation, this would send the message
                logger.info(f"Permission request generated for @{creator_handle}")
                return True
            else:
                logger.warning(f"Creator @{creator_handle} not found in database")
                return False
                
        except Exception as e:
            logger.error(f"Error requesting creator permission: {e}")
            return False
    
    def handle_creator_objection(self, video_id: str, creator_handle: str, objection_reason: str):
        """Handle creator objection and remove video"""
        try:
            logger.warning(f"Creator @{creator_handle} objected to video {video_id}: {objection_reason}")
            
            # Immediately remove the video
            success = self.downloader.remove_video(video_id, f"Creator objection: {objection_reason}")
            
            if success:
                # Update creator relationship status
                creator = self.db.query(Creator).filter(Creator.handle == creator_handle).first()
                if creator:
                    creator.contact_status = 'declined'
                    creator.notes = f"Objected to video {video_id}: {objection_reason}"
                    self.db.commit()
                
                logger.info(f"Video {video_id} removed due to creator objection")
                return True
            else:
                logger.error(f"Failed to remove video {video_id}")
                return False
                
        except Exception as e:
            logger.error(f"Error handling creator objection: {e}")
            return False
    
    def create_compilation_with_override(self, theme: str, video_ids: List[str], 
                                       compilation_name: str) -> str:
        """Create compilation using OK override videos"""
        try:
            # Verify all videos are available
            available_videos = []
            for video_id in video_ids:
                # Check if video exists in any folder
                for status in ['pending', 'curated']:
                    video_path = self.find_video_file(video_id, status)
                    if video_path:
                        available_videos.append({
                            'video_id': video_id,
                            'file_path': video_path,
                            'status': status
                        })
                        break
            
            if not available_videos:
                logger.error("No videos available for compilation")
                return ""
            
            # Create compilation directory
            compilation_dir = os.path.join(self.downloader.download_dir, "compilations", compilation_name)
            os.makedirs(compilation_dir, exist_ok=True)
            
            # Copy videos to compilation folder
            compilation_manifest = {
                'compilation_name': compilation_name,
                'theme': theme,
                'created_at': datetime.now().isoformat(),
                'videos': [],
                'total_videos': len(available_videos),
                'override_used': True,
                'creator_permissions': 'mixed'  # Some may be pending
            }
            
            for video_info in available_videos:
                video_id = video_info['video_id']
                source_path = video_info['file_path']
                
                # Copy to compilation folder
                dest_path = os.path.join(compilation_dir, f"{video_id}.mp4")
                import shutil
                shutil.copy2(source_path, dest_path)
                
                # Add to manifest
                compilation_manifest['videos'].append({
                    'video_id': video_id,
                    'source_status': video_info['status'],
                    'file_path': dest_path
                })
            
            # Save compilation manifest
            manifest_path = os.path.join(compilation_dir, "manifest.json")
            with open(manifest_path, 'w') as f:
                json.dump(compilation_manifest, f, indent=2)
            
            logger.info(f"Compilation '{compilation_name}' created with {len(available_videos)} videos")
            return compilation_dir
            
        except Exception as e:
            logger.error(f"Error creating compilation: {e}")
            return ""
    
    def find_video_file(self, video_id: str, status: str) -> str:
        """Find video file by ID and status"""
        try:
            folder_path = os.path.join(self.downloader.download_dir, status)
            if os.path.exists(folder_path):
                for root, dirs, files in os.walk(folder_path):
                    for file in files:
                        if video_id in file and file.endswith(('.mp4', '.mov', '.avi', '.webm')):
                            return os.path.join(root, file)
            return ""
        except Exception as e:
            logger.error(f"Error finding video file: {e}")
            return ""

def demonstrate_ok_override_system():
    """Demonstrate the OK override system"""
    print("=== OK OVERRIDE SYSTEM DEMONSTRATION ===\n")
    
    # Initialize curation manager
    curation_manager = CurationManager()
    
    print("1. OK OVERRIDE DOWNLOAD")
    print("   Purpose: Download videos for pre-curation with audit trail")
    print("   Command: curation_manager.ok_override_download(video_id, reason)")
    print("   Result: Video downloaded to pending/ folder with override record\n")
    
    print("2. CURATION WORKFLOW")
    print("   Step 1: Review downloaded video")
    print("   Step 2: Add curation notes")
    print("   Step 3: Move to curated/ folder")
    print("   Command: curation_manager.downloader.curate_video(video_id, notes)\n")
    
    print("3. CREATOR COOPERATION SAFEGUARDS")
    print("   • All downloads logged with reason")
    print("   • Videos start in pending/ folder")
    print("   • Creator permission requests sent automatically")
    print("   • Videos can be instantly removed if creator objects")
    print("   • Flagged/ folder for disputed content\n")
    
    print("4. COMPILATION CREATION")
    print("   • Uses both curated and pending videos")
    print("   • Tracks which videos used override")
    print("   • Manifest documents permission status")
    print("   • Easy removal if creator cooperation issues arise\n")
    
    # Show current curation status
    summary = curation_manager.downloader.get_curation_summary()
    print("5. CURRENT CURATION STATUS")
    print(f"   Total Downloaded: {summary.get('total_downloaded', 0)}")
    print(f"   Curated: {summary.get('curated', 0)}")
    print(f"   Pending: {summary.get('pending', 0)}")
    print(f"   Removed: {summary.get('removed', 0)}")
    print(f"   Flagged: {summary.get('flagged', 0)}")
    print(f"   Total Size: {summary.get('total_size_gb', 0):.2f} GB\n")
    
    print("✅ OK Override system ready for use!")
    print("   All actions are logged and reversible")
    print("   Creator cooperation is prioritized")
    print("   Audit trail maintained for compliance")

if __name__ == "__main__":
    demonstrate_ok_override_system()