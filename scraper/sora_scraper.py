import time
import random
import logging
from datetime import datetime
from typing import List, Dict, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SoraScraper:
    def __init__(self, headless=True, timeout=10):
        self.headless = headless
        self.timeout = timeout
        self.driver = None
        self.wait = None
        
    def setup_driver(self):
        """Initialize Selenium WebDriver with proper configuration"""
        import os
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless')
            
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument(f'--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        selenium_url = os.getenv('SELENIUM_URL')
        
        try:
            if selenium_url:
                logger.info(f"Connecting to remote Selenium at {selenium_url}")
                self.driver = webdriver.Remote(
                    command_executor=selenium_url,
                    options=chrome_options
                )
            else:
                logger.info("Initializing local WebDriver")
                self.driver = webdriver.Chrome(options=chrome_options)
                
            self.wait = WebDriverWait(self.driver, self.timeout)
            logger.info("WebDriver initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {e}")
            raise
    
    def close_driver(self):
        """Clean up WebDriver resources"""
        if self.driver:
            self.driver.quit()
            logger.info("WebDriver closed")
    
    def navigate_to_explore(self):
        """Navigate to Sora explore page"""
        try:
            self.driver.get("https://sora.com/explore")
            time.sleep(3)  # Wait for page to load
            logger.info("Navigated to Sora explore page")
        except Exception as e:
            logger.error(f"Failed to navigate to explore page: {e}")
            raise
    
    def scroll_to_load_content(self, scroll_pause_time=2):
        """Scroll down to load more videos"""
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(scroll_pause_time)
    
    def extract_video_metadata(self, video_element) -> Optional[Dict]:
        """Extract metadata from a single video element"""
        try:
            # Get basic video info
            video_data = {}
            
            # Extract video URL and ID
            try:
                link_element = video_element.find_element(By.TAG_NAME, 'a')
                video_data['url'] = link_element.get_attribute('href')
                # Extract video ID from URL
                url_parts = video_data['url'].split('/')
                video_data['video_id'] = url_parts[-1] if url_parts else None
            except NoSuchElementException:
                logger.warning("Could not find video link element")
                return None
            
            # Extract title
            try:
                title_element = video_element.find_element(By.CSS_SELECTOR, '[data-title]')
                video_data['title'] = title_element.text
            except NoSuchElementException:
                video_data['title'] = None
            
            # Extract description/prompt
            try:
                desc_element = video_element.find_element(By.CSS_SELECTOR, '[data-description]')
                video_data['description'] = desc_element.text
                # Try to extract prompt if available
                video_data['prompt'] = self.extract_prompt_from_description(desc_element.text)
            except NoSuchElementException:
                video_data['description'] = None
                video_data['prompt'] = None
            
            # Extract creator info
            try:
                creator_element = video_element.find_element(By.CSS_SELECTOR, '[data-creator]')
                video_data['creator_handle'] = creator_element.text
                creator_link = creator_element.find_element(By.TAG_NAME, 'a')
                video_data['creator_profile_url'] = creator_link.get_attribute('href')
            except NoSuchElementException:
                video_data['creator_handle'] = None
                video_data['creator_profile_url'] = None
            
            # Extract engagement metrics
            try:
                view_element = video_element.find_element(By.CSS_SELECTOR, '[data-views]')
                view_text = view_element.text
                video_data['view_count'] = self.parse_engagement_number(view_text)
            except NoSuchElementException:
                video_data['view_count'] = 0
            
            try:
                like_element = video_element.find_element(By.CSS_SELECTOR, '[data-likes]')
                like_text = like_element.text
                video_data['like_count'] = self.parse_engagement_number(like_text)
            except NoSuchElementException:
                video_data['like_count'] = 0
            
            try:
                comment_element = video_element.find_element(By.CSS_SELECTOR, '[data-comments]')
                comment_text = comment_element.text
                video_data['comment_count'] = self.parse_engagement_number(comment_text)
            except NoSuchElementException:
                video_data['comment_count'] = 0
            
            try:
                share_element = video_element.find_element(By.CSS_SELECTOR, '[data-shares]')
                share_text = share_element.text
                video_data['share_count'] = self.parse_engagement_number(share_text)
            except NoSuchElementException:
                video_data['share_count'] = 0
            
            # Calculate engagement rate
            total_engagement = (video_data.get('like_count', 0) + 
                              video_data.get('comment_count', 0) + 
                              video_data.get('share_count', 0))
            view_count = video_data.get('view_count', 1)
            video_data['engagement_rate'] = total_engagement / max(view_count, 1)
            
            # Extract technical metadata
            try:
                duration_element = video_element.find_element(By.CSS_SELECTOR, '[data-duration]')
                video_data['duration_seconds'] = self.parse_duration(duration_element.text)
            except NoSuchElementException:
                video_data['duration_seconds'] = None
            
            try:
                resolution_element = video_element.find_element(By.CSS_SELECTOR, '[data-resolution]')
                video_data['resolution'] = resolution_element.text
            except NoSuchElementException:
                video_data['resolution'] = None
            
            # Extract thumbnail URL
            try:
                thumbnail_element = video_element.find_element(By.CSS_SELECTOR, 'img')
                video_data['thumbnail_url'] = thumbnail_element.get_attribute('src')
            except NoSuchElementException:
                video_data['thumbnail_url'] = None
            
            # Extract upload timestamp (if available)
            try:
                time_element = video_element.find_element(By.CSS_SELECTOR, '[data-time]')
                video_data['upload_timestamp'] = self.parse_timestamp(time_element.text)
            except NoSuchElementException:
                video_data['upload_timestamp'] = None
            
            # Add scraping timestamp
            video_data['scraped_at'] = datetime.now()
            
            return video_data
            
        except Exception as e:
            logger.error(f"Error extracting video metadata: {e}")
            return None
    
    def parse_engagement_number(self, text: str) -> int:
        """Convert engagement text to number (e.g., '1.2K' -> 1200)"""
        if not text:
            return 0
        
        text = text.strip().upper()
        
        # Remove non-numeric characters except K, M, B
        cleaned = re.sub(r'[^0-9KMB.]', '', text)
        
        if 'K' in cleaned:
            return int(float(cleaned.replace('K', '')) * 1000)
        elif 'M' in cleaned:
            return int(float(cleaned.replace('M', '')) * 1000000)
        elif 'B' in cleaned:
            return int(float(cleaned.replace('B', '')) * 1000000000)
        else:
            try:
                return int(cleaned)
            except ValueError:
                return 0
    
    def parse_duration(self, duration_text: str) -> Optional[float]:
        """Convert duration text to seconds"""
        if not duration_text:
            return None
        
        try:
            # Handle formats like "1:23" or "1m 23s"
            if ':' in duration_text:
                parts = duration_text.split(':')
                if len(parts) == 2:
                    minutes, seconds = parts
                    return float(minutes) * 60 + float(seconds)
                elif len(parts) == 3:
                    hours, minutes, seconds = parts
                    return float(hours) * 3600 + float(minutes) * 60 + float(seconds)
            
            # Handle "Xm Ys" format
            minutes = re.findall(r'(\d+)m', duration_text)
            seconds = re.findall(r'(\d+)s', duration_text)
            
            total_seconds = 0
            if minutes:
                total_seconds += int(minutes[0]) * 60
            if seconds:
                total_seconds += int(seconds[0])
            
            return total_seconds if total_seconds > 0 else None
            
        except Exception:
            return None
    
    def parse_timestamp(self, time_text: str) -> Optional[datetime]:
        """Parse relative time text to datetime"""
        if not time_text:
            return None
        
        try:
            # Handle relative times like "2 hours ago", "1 day ago"
            now = datetime.now()
            
            if 'hour' in time_text.lower():
                hours = int(re.findall(r'\d+', time_text)[0])
                return now - timedelta(hours=hours)
            elif 'day' in time_text.lower():
                days = int(re.findall(r'\d+', time_text)[0])
                return now - timedelta(days=days)
            elif 'week' in time_text.lower():
                weeks = int(re.findall(r'\d+', time_text)[0])
                return now - timedelta(weeks=weeks)
            elif 'month' in time_text.lower():
                months = int(re.findall(r'\d+', time_text)[0])
                return now - timedelta(days=months * 30)
            else:
                return None
                
        except Exception:
            return None
    
    def extract_prompt_from_description(self, description: str) -> Optional[str]:
        """Try to extract the original prompt from description"""
        if not description:
            return None
        
        # Look for common prompt indicators
        prompt_patterns = [
            r'prompt[:\-]\s*(.+?)(?:\n|$)',
            r'"(.+?)"',
            r'«(.+?)»',
            r'generated[:\-]\s*(.+?)(?:\n|$)'
        ]
        
        for pattern in prompt_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        # If no pattern found, return the whole description
        # but limit to first 500 characters
        return description[:500] if len(description) > 500 else description
    
    def scrape_explore_feed(self, max_videos=100, scroll_attempts=50) -> List[Dict]:
        """Main scraping function"""
        videos = []
        attempts = 0
        
        try:
            self.setup_driver()
            self.navigate_to_explore()
            
            while len(videos) < max_videos and attempts < scroll_attempts:
                # Find all video elements on current page
                try:
                    video_elements = self.driver.find_elements(By.CSS_SELECTOR, '[data-video-card]')
                    
                    for element in video_elements:
                        if len(videos) >= max_videos:
                            break
                            
                        video_data = self.extract_video_metadata(element)
                        if video_data and video_data not in videos:
                            videos.append(video_data)
                            logger.info(f"Scraped video {len(videos)}: {video_data.get('title', 'Unknown')[:50]}...")
                
                except Exception as e:
                    logger.error(f"Error finding video elements: {e}")
                
                # Scroll to load more content
                self.scroll_to_load_content()
                attempts += 1
                
                # Add random delay to avoid rate limiting
                time.sleep(random.uniform(1, 3))
            
            logger.info(f"Scraping completed. Total videos collected: {len(videos)}")
            return videos
            
        except Exception as e:
            logger.error(f"Scraping failed: {e}")
            raise
            
        finally:
            self.close_driver()
    
    def scrape_with_retry(self, max_videos=100, max_retries=3) -> List[Dict]:
        """Scrape with retry logic and exponential backoff"""
        for attempt in range(max_retries):
            try:
                logger.info(f"Scraping attempt {attempt + 1}/{max_retries}")
                videos = self.scrape_explore_feed(max_videos=max_videos)
                
                if videos:
                    return videos
                else:
                    logger.warning(f"No videos scraped in attempt {attempt + 1}")
                    
            except Exception as e:
                logger.error(f"Scraping attempt {attempt + 1} failed: {e}")
                
                if attempt < max_retries - 1:
                    # Exponential backoff
                    wait_time = (2 ** attempt) + random.uniform(0, 1)
                    logger.info(f"Waiting {wait_time:.1f} seconds before retry...")
                    time.sleep(wait_time)
        
        logger.error("All scraping attempts failed")
        return []

# Usage example
if __name__ == "__main__":
    scraper = SoraScraper(headless=True)
    videos = scraper.scrape_with_retry(max_videos=50)
    
    print(f"\nScraped {len(videos)} videos:")
    for i, video in enumerate(videos[:5]):  # Show first 5
        print(f"{i+1}. {video.get('title', 'No title')}")
        print(f"   Creator: {video.get('creator_handle', 'Unknown')}")
        print(f"   Views: {video.get('view_count', 0)}")
        print(f"   Engagement Rate: {video.get('engagement_rate', 0):.3f}")
        print()