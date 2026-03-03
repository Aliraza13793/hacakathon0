#!/usr/bin/env python3
"""
Simple LinkedIn Browser Test
Opens LinkedIn in a visible browser for authentication.
"""

from playwright.sync_api import sync_playwright
from pathlib import Path
import time

SESSION_PATH = Path(__file__).parent / 'sessions' / 'linkedin'
SESSION_PATH.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("LinkedIn Browser Test")
print("=" * 60)
print(f"Session path: {SESSION_PATH}")
print("=" * 60)

with sync_playwright() as p:
    print("\nLaunching browser (visible window)...")
    
    browser = p.chromium.launch(
        headless=False,  # Visible browser
        args=['--no-sandbox', '--disable-dev-shm-usage']
    )
    
    context = browser.new_context(
        user_data_dir=str(SESSION_PATH),
        viewport={'width': 1280, 'height': 720}
    )
    
    page = context.new_page()
    
    print("Navigating to LinkedIn...")
    print("\n>>> PLEASE LOGIN TO LINKEDIN IN THE BROWSER WINDOW <<<")
    print(">>> Wait for 'Session saved' message before closing <<<")
    print("\nBrowser window should be visible now...")
    
    page.goto('https://www.linkedin.com')
    
    # Wait for user to login (up to 5 minutes)
    print("\nWaiting for login (max 5 minutes)...")
    try:
        page.wait_for_selector('.nav-button__icon', timeout=300000)
        print("\n✓ Login detected!")
        time.sleep(5)
        
        # Save session confirmation
        page.screenshot(path=str(SESSION_PATH / 'login_success.png'))
        print(f"✓ Session saved to: {SESSION_PATH}")
        print("\nYou can now close this window or the browser.")
        
    except Exception as e:
        print(f"\nTimeout or error: {e}")
    
    print("\nKeeping browser open for 30 more seconds...")
    time.sleep(30)
    
    browser.close()
    print("\nDone!")
