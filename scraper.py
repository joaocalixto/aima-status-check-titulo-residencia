#!/usr/bin/env python3
"""
AIMA Portal Status Checker
Automated scraper to check renewal request status and send Discord notifications
"""

import os
import sys
import logging
from datetime import datetime
from pathlib import Path
import requests
from dotenv import load_dotenv
from seleniumbase import SB

# Load environment variables
load_dotenv()

# Setup logging
log_file = Path(__file__).parent / "scraper.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def send_discord_notification(status, success=True):
    """
    Send notification to Discord webhook
    
    Args:
        status: The status text from the portal
        success: Whether the scraping was successful
    """
    webhook_url = os.getenv('DISCORD_WEBHOOK_URL')
    
    if not webhook_url:
        logger.error("Discord webhook URL not found in environment variables")
        return False
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Create embedded message
    if success:
        embed_color = 0x00ff00  # Green
        title = "✅ AIMA Portal Status Update"
        description = f"**Status:** {status}\n**Date:** {timestamp}"
    else:
        embed_color = 0xff0000  # Red
        title = "❌ AIMA Portal Check Failed"
        description = f"**Error:** {status}\n**Date:** {timestamp}"
    
    payload = {
        "embeds": [{
            "title": title,
            "description": description,
            "color": embed_color,
            "footer": {
                "text": "AIMA Portal Monitor"
            },
            "timestamp": datetime.utcnow().isoformat()
        }]
    }
    
    try:
        response = requests.post(webhook_url, json=payload, timeout=10)
        response.raise_for_status()
        logger.info("Discord notification sent successfully: %s", status)
        return True
    except requests.exceptions.RequestException as e:
        logger.error("Failed to send Discord notification: %s", e)
        return False


def check_aima_status():
    """
    Main function to check AIMA portal status
    """
    # Get credentials from environment
    email = os.getenv('AIMA_EMAIL')
    titulo = os.getenv('AIMA_TITULO')
    password = os.getenv('AIMA_PASSWORD')
    portal_url = os.getenv('PORTAL_URL')
    
    # Validate environment variables
    if not all([email, titulo, password, portal_url]):
        error_msg = "Missing required environment variables. Please check .env file."
        logger.error(error_msg)
        send_discord_notification(error_msg, success=False)
        return False
    
    logger.info("Starting AIMA portal status check...")
    
    try:
        # Initialize SeleniumBase with visible browser (headless=False)
        with SB(uc=True, headless=False) as sb:
            logger.info("Navigating to portal: %s", portal_url)
            sb.open(portal_url)
            
            # Wait for page to load
            sb.sleep(2)
            
            # Click "Entrar" button to access login page
            logger.info("Clicking 'Entrar' button to access login page...")
            try:
                sb.wait_for_element("#B20713197835102452", timeout=10)
                sb.click("#B20713197835102452")
                logger.info("Clicked 'Entrar' button successfully")
                sb.sleep(3)  # Wait for login page to load
            except Exception as e:
                logger.warning("Could not find or click 'Entrar' button: %s", e)
                # Continue anyway in case we're already on the login page
            
            # Fill in login form
            logger.info("Filling login form...")
            
            # Email field
            sb.wait_for_element("#P9999_USERNAME", timeout=10)
            sb.type("#P9999_USERNAME", email)
            logger.info("Entered email")
            
            # Título de residência field
            sb.wait_for_element("#P9999_TITULO_RESIDENCIA", timeout=10)
            sb.type("#P9999_TITULO_RESIDENCIA", titulo)
            logger.info("Entered título de residência")
            
            # Password field
            sb.wait_for_element("#P9999_PASSWORD", timeout=10)
            sb.type("#P9999_PASSWORD", password)
            logger.info("Entered password")
            
            # Submit the form - look for submit button
            # Common patterns: button with type="submit" or specific ID
            sb.sleep(1)
            
            # Try to find and click the login button
            try:
                # Try common submit button selectors
                if sb.is_element_visible("button[type='submit']"):
                    sb.click("button[type='submit']")
                elif sb.is_element_visible("input[type='submit']"):
                    sb.click("input[type='submit']")
                elif sb.is_element_visible("#B12345"):  # Common Oracle APEX button ID pattern
                    sb.click("#B12345")
                else:
                    # If no button found, try Enter key on password field
                    sb.send_keys("#P9999_PASSWORD", "\n")
                
                logger.info("Submitted login form")
            except Exception as e:
                logger.warning("Could not find standard submit button, trying Enter key: %s", e)
                sb.send_keys("#P9999_PASSWORD", "\n")
            
            # Wait for page to load after login
            sb.sleep(5)
            
            # Verify successful login by checking for P3_NOME_DISPLAY element
            logger.info("Verifying successful login...")
            try:
                sb.wait_for_element("#P3_NOME_DISPLAY", timeout=10)
                logger.info("Login successful - P3_NOME_DISPLAY element found")
            except Exception as e:
                error_msg = "Login failed - could not find P3_NOME_DISPLAY element. Invalid credentials or page structure changed."
                logger.error("%s Error: %s", error_msg, e)
                screenshot_path = Path(__file__).parent / f"login_failed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                sb.save_screenshot(str(screenshot_path))
                logger.info("Screenshot saved: %s", screenshot_path)
                send_discord_notification(error_msg, success=False)
                return False
            
            # Look for the status element with classes "pedido-step active"
            logger.info("Looking for status element...")
            
            # Try to find element with both classes
            status_selectors = [
                ".pedido-step.active",
                "[class*='pedido-step'][class*='active']",
                ".pedido-step.active .step-title",
                ".pedido-step.active span"
            ]
            
            status_text = None
            for selector in status_selectors:
                try:
                    sb.wait_for_element_visible(selector, timeout=5)
                    status_text = sb.get_text(selector)
                    if status_text and status_text.strip():
                        logger.info("Found status with selector '%s': %s", selector, status_text)
                        break
                except Exception as e:
                    logger.debug("Selector '%s' not found: %s", selector, e)
                    continue
            
            if not status_text or not status_text.strip():
                error_msg = "Could not find status element on page"
                logger.error(error_msg)
                screenshot_path = Path(__file__).parent / f"no_status_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                sb.save_screenshot(str(screenshot_path))
                logger.info("Screenshot saved: %s", screenshot_path)
                send_discord_notification(error_msg, success=False)
                return False
            
            status_text = status_text.strip()
            logger.info("Successfully retrieved status: %s", status_text)
            
            # Take success screenshot
            screenshot_path = Path(__file__).parent / f"success_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            sb.save_screenshot(str(screenshot_path))
            logger.info("Screenshot saved: %s", screenshot_path)
            
            # Send Discord notification with status
            send_discord_notification(status_text, success=True)
            
            return True
            
    except Exception as e:
        error_msg = f"Error during scraping: {str(e)}"
        logger.error(error_msg, exc_info=True)
        send_discord_notification(error_msg, success=False)
        return False


def main():
    """Entry point for the scraper"""
    logger.info("=" * 60)
    logger.info("AIMA Portal Status Checker - Starting")
    logger.info("=" * 60)
    
    success = check_aima_status()
    
    if success:
        logger.info("Status check completed successfully")
        sys.exit(0)
    else:
        logger.error("Status check failed")
        sys.exit(1)


if __name__ == "__main__":
    main()

