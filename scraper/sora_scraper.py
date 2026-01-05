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
from selenium.webdriver.common.keys import Keys
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SoraScraper:
    def __init__(self, headless=True, timeout=10, browser='chrome'):
        self.headless = headless
        self.timeout = timeout
        self.browser = browser.lower()
        self.email = None
        self.password = None
        self.driver = None
        self.wait = None
        
    def set_credentials(self, email, password):
        """Set credentials for auto-login"""
        self.email = email
        self.password = password
        
    def setup_driver(self):
        """Initialize Selenium WebDriver with proper configuration"""
        import os
        
        selenium_url = os.getenv('SELENIUM_URL')
        
        try:
            if selenium_url:
                logger.info(f"Connecting to remote Selenium at {selenium_url}")
                # Remote driver setup (simplified for brevity, usually assumes Chrome)
                chrome_options = Options()
                if self.headless:
                    chrome_options.add_argument('--headless')
                self.driver = webdriver.Remote(
                    command_executor=selenium_url,
                    options=chrome_options
                )
            elif self.browser == 'edge':
                logger.info("Initializing local Edge WebDriver")
                from selenium.webdriver.edge.options import Options as EdgeOptions
                edge_options = EdgeOptions()
                edge_options.use_chromium = True
                if self.headless:
                    edge_options.add_argument('--headless')
                edge_options.add_argument('--no-sandbox')
                edge_options.add_argument('--disable-dev-shm-usage')
                
                # Exclude switches to minimize detection
                edge_options.add_experimental_option("excludeSwitches", ["enable-automation"])
                edge_options.add_experimental_option('useAutomationExtension', False)
                
                self.driver = webdriver.Edge(options=edge_options)
                self.wait = WebDriverWait(self.driver, self.timeout)
                logger.info(f"WebDriver (edge) initialized successfully")
            else:
                # Default to Chrome with undetected-chromedriver
                import undetected_chromedriver as uc
                max_attempts = 3
                for i in range(max_attempts):
                    try:
                        logger.info("Initializing local Chrome WebDriver with undetected-chromedriver and persistent profile...")
                        
                        options = uc.ChromeOptions()
                        if self.headless:
                            options.add_argument('--headless=new') # Use new headless mode
                        options.add_argument('--no-sandbox')
                        options.add_argument('--disable-dev-shm-usage')
                        options.add_argument('--start-maximized')
                        
                        # Check environment variable or use default profile path
                        profile_path = os.environ.get("SORA_CHROME_PROFILE", os.path.join(os.getcwd(), "chrome_profile"))
                        if not os.path.exists(profile_path):
                            os.makedirs(profile_path, exist_ok=True)
                        
                        logger.info(f"Using Chrome profile at: {profile_path}")
                        options.add_argument(f"--user-data-dir={profile_path}")
                        
                        # Initializing the driver with the options
                        self.driver = uc.Chrome(options=options) # removing version_main to let it auto-detect, assuming installed chrome matches.
                                        
                        self.wait = WebDriverWait(self.driver, 20)
                        logger.info("WebDriver (chrome) initialized successfully")
                        return # Exit method on successful initialization
                    except Exception as e:
                        logger.error(f"Failed to initialize WebDriver (attempt {i+1}/{max_attempts}): {e}")
                        if self.driver:
                            try:
                                self.driver.quit()
                            except:
                                pass
                        if i == max_attempts - 1:
                            raise # Re-raise if all attempts fail
                        time.sleep(5) # Wait before retrying
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {e}")
            raise
    
    def close_driver(self):
        """Clean up WebDriver resources"""
        if self.driver:
            self.driver.quit()
            logger.info("WebDriver closed")
    
    def navigate_to_explore(self):
        """Navigate to Sora explore page and handle login/drafts redirect"""
        try:
            # We start with the official exploration URL
            target_url = "https://sora.com/explore" 
            self.driver.get(target_url)
            time.sleep(3)  # Initial wait
            
            # Check current URL and Page Content to see where we landed
            current_url = self.driver.current_url
            page_text = self.driver.find_element(By.TAG_NAME, "body").text.lower()
            
            # indicators that we are NOT logged in
            login_indicators = [
                "login" in current_url,
                "sign-in" in current_url,
                "auth" in current_url,
                "log in to create" in page_text,
                len(self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Log in')]")) > 0
            ]
            
            # 1. Handle Login / Splash Page
            if any(login_indicators):
                logger.warning("Login/Splash page detected!")
                
                # Check for "Go home" first
                try:
                    home_btns = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Go home')]")
                    if home_btns:
                        logger.info("Found 'Go home' button. Clicking it...")
                        home_btns[0].click()
                        time.sleep(2)
                except Exception:
                    pass
                
                # Re-evaluate login status after potential "Go home" click
                # If we still see "Log in" buttons, we MUST log in
                login_btns_visible = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Log in')]")
                
                if login_btns_visible:
                    if self.email and self.password:
                        logger.info("Login required and credentials provided. Attempting auto-login...")
                        if self.perform_login():
                            logger.info("Auto-login successful!")
                            return
                        else:
                            logger.error("Auto-login failed.")
                else:
                    # If no login buttons, maybe we are in?
                     page_text = self.driver.find_element(By.TAG_NAME, "body").text.lower()
                     if "log in to create" not in page_text:
                         logger.info("No login buttons found and 'log in to create' text absent. Assuming access granted.")
                         return

                print("\n" + "="*50)
                print("ACTION REQUIRED: Please log in to Sora in the browser window.")
                print("The script will resume automatically once you are logged in.")
                print("="*50 + "\n")
                
                # Wait up to 5 minutes for login
                max_wait = 300
                start_time = time.time()
                
                while time.time() - start_time < max_wait:
                    current_url = self.driver.current_url
                    
                    # Check if we are in a valid logged-in state
                    # Indicators: URL has /explore, or we see an Avatar
                    if "explore" in current_url or "drafts" in current_url or "recents" in current_url:
                        logger.info("Login detected (URL check)! Proceeding...")
                        time.sleep(2)
                        break
                        
                    # Also check for common dashboard elements
                    try:
                        if self.driver.find_elements(By.CSS_SELECTOR, 'img[alt*="avatar"]'):
                            logger.info("Avatar detected! Proceeding...")
                            break
                        # Check if "Log in" button is GONE
                        login_btns = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Log in')]")
                        if not login_btns and "sora.com" in current_url:
                            # If we are on sora.com and NO login button, we might be in
                            logger.info("No login button found. Assuming logged in...")
                            break
                    except:
                        pass
                        
                    time.sleep(1)
            
            # 2. Handle "Drafts" or "Recents" 
            # If we are effectively logged in but not on explore, we need to navigate there.
            current_url = self.driver.current_url
            if "explore" not in current_url:
                logger.info(f"Landed on {current_url}. Attempting to navigate to Explore/Home...")
                
                try:
                    # Look for links containing "Explore"
                    explore_links = self.driver.find_elements(By.XPATH, "//a[contains(@href, '/explore')]")
                    if explore_links:
                        logger.info("Found Explore link. Clicking...")
                        explore_links[0].click()
                        time.sleep(3)
                    else:
                        # Force navigation
                        logger.info("Explore link not found. Forcing navigation to URL...")
                        self.driver.get("https://sora.com/explore")
                        time.sleep(3)
                except Exception as click_error:
                    logger.warning(f"Failed to click Explore: {click_error}. trying direct navigation.")
                    self.driver.get("https://sora.com/explore")
                    time.sleep(3)

            logger.info("Successfully navigated to Sora explore page")
            
        except Exception as e:
            logger.error(f"Failed to navigate to explore page: {e}")
            raise
    
    def perform_login(self):
        """Perform automated login"""
        try:
            logger.info("Attempting to identify Log in button...")
            
            # Check for ChatGPT specific login button first
            login_btns = self.driver.find_elements(By.CSS_SELECTOR, "button[data-testid='login-button']")
            if not login_btns:
                # Fallback to text
                login_btns = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Log in')]")
            
            if login_btns:
                logger.info(f"Found {len(login_btns)} 'Log in' buttons. Clicking...")
                btn = login_btns[0]
                try:
                    btn.click()
                except Exception as e:
                    logger.warning(f"Standard click failed: {e}. Trying JS click...")
                    self.driver.execute_script("arguments[0].click();", btn)
                
                time.sleep(5) # Wait for navigation
            else:
                logger.warning("No 'Log in' button found to click, hoping input is already visible...")
            
            # Step 1: Email
            logger.info("Looking for email input...")
            try:
                # Wait longer for email input (15s)
                email_wait = WebDriverWait(self.driver, 15)
                email_input = email_wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='email'], input[name='email'], input[name='identifier'], input#email-input")))
                logger.info("Email input found.")
                email_input.clear()
                email_input.send_keys(self.email)
                logger.info("Email entered.")
                time.sleep(1)
                email_input.send_keys(Keys.RETURN)
                logger.info("Sent RETURN key to email input.")
                time.sleep(5)
            except Exception as e:
                logger.error(f"Failed at email step: {e}")
                raise

            # Step 2: Password
            logger.info("Looking for password input...")
            try:
                password_wait = WebDriverWait(self.driver, 15)
                password_input = password_wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='password'], input[name='password']")))
                logger.info("Password input found.")
                password_input.clear()
                password_input.send_keys(self.password)
                logger.info("Password entered.")
                time.sleep(1)
                password_input.send_keys(Keys.RETURN)
                logger.info("Sent RETURN key to password input.")
                time.sleep(10) # Wait longer for login to complete
            except TimeoutException:
                 logger.warning("Password field not found, maybe SSO or just email flow? Checking if logged in...")
            except Exception as e:
                logger.error(f"Failed at password step: {e}")
                raise
            
            # Wait for redirect - Try to go back to explore if we are on ChatGPT
            logger.info("Checking login status...")
            time.sleep(3)
            current_url = self.driver.current_url
            if "explore" in current_url:
                 logger.info("Already on explore page!")
                 return True
            
            # If we were redirected to ChatGPT main page, navigate back to Sora
            logger.info("Navigating back to Sora Explore...")
            self.driver.get("https://sora.com/explore")
            self.wait.until(EC.url_contains("explore"))
            logger.info("Login flow completed and returned to explore.")
            return True
            
        except Exception as e:
            logger.error(f"Login failed: {e}")
            try:
                with open("login_fail_debug.html", "w", encoding="utf-8") as f:
                    f.write(self.driver.page_source)
                logger.info("Saved login failure HTML to login_fail_debug.html")
                self.driver.save_screenshot("login_fail.png")
            except:
                pass
            return False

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
        """Main scraping function with fallback selectors"""
        videos = []
        attempts = 0
        
        try:
            self.setup_driver()
            self.navigate_to_explore()
            
            # Allow initial content to load
            time.sleep(5)
            
            while len(videos) < max_videos and attempts < scroll_attempts:
                current_count = len(videos)
                
                # Strategy 1: Specific Data Attribute
                elements = self.driver.find_elements(By.CSS_SELECTOR, '[data-video-card]')
                
                # Strategy 2: Video Links (if Strategy 1 fails or we want more)
                if not elements:
                    # Look for links that look like video links (usually /v/ID or /video/ID)
                    # We look for the container <div> usually ensuring it has an image
                    elements = [
                        el.find_element(By.XPATH, "./ancestor::div[contains(@class, 'relative')]") 
                        for el in self.driver.find_elements(By.CSS_SELECTOR, 'a[href^="/v/"]')
                        if el.find_element(By.XPATH, "./ancestor::div[contains(@class, 'relative')]")
                    ]
                    # Filter duplicates based on web element ID
                    elements = list(dict.fromkeys(elements))

                for element in elements:
                    if len(videos) >= max_videos:
                        break
                        
                    try:
                        video_data = self.extract_video_metadata(element)
                        if video_data:
                            # Check for duplicates based on video_id
                            if not any(v['video_id'] == video_data['video_id'] for v in videos):
                                videos.append(video_data)
                                logger.info(f"Scraped video {len(videos)}: {video_data.get('title', 'Unknown')[:30]}...")
                    except Exception as e:
                        # process next element if one fails
                        continue
                
                # If we are stuck (no new videos found multiple times), try to debug
                if len(videos) == current_count and attempts > 5:
                    logger.warning("Struggling to find new videos. Dumping debug HTML...")
                    try:
                        with open("debug_sora.html", "w", encoding="utf-8") as f:
                            f.write(self.driver.page_source)
                        logger.info("Saved page source to debug_sora.html")
                    except Exception as e:
                        logger.error(f"Failed to save debug HTML: {e}")
                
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