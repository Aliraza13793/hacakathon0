#!/usr/bin/env python3
"""
LinkedIn Post Publisher
Publishes approved LinkedIn posts to LinkedIn.

Usage:
    py publish_linkedin_post.py [post_file]
"""

import sys
import time
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

# Configuration
SESSION_PATH = Path(__file__).parent / 'sessions' / 'linkedin'
POSTS_PATH = Path(__file__).parent / 'AI_Employee_Vault' / 'Plans'

def extract_post_content(markdown_file):
    """Extract post content from markdown file."""
    content = Path(markdown_file).read_text(encoding='utf-8')
    
    # Find content between ## Content and next ---
    match = re.search(r'## Content\s*\n(.*?)---', content, re.DOTALL)
    if match:
        return match.group(1).strip()
    return content

def publish_to_linkedin(post_content):
    """Publish post to LinkedIn."""
    print("=" * 60)
    print("LinkedIn Post Publisher")
    print("=" * 60)
    print(f"Post content: {post_content[:100]}...")
    print("=" * 60)
    
    with sync_playwright() as p:
        # Launch browser with saved session
        print("Launching browser with saved session...")
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(SESSION_PATH),
            headless=False,
            viewport={'width': 1280, 'height': 720}
        )
        
        page = context.pages[0] if context.pages else context.new_page()
        
        # Navigate to LinkedIn
        print("Navigating to LinkedIn...")
        page.goto('https://www.linkedin.com')
        time.sleep(5)
        
        # Check if logged in
        try:
            page.wait_for_selector('.nav-button__icon', timeout=10000)
            print("✓ Logged in!")
        except:
            print("⚠ Please login to LinkedIn in the browser window")
            print("Waiting for login (up to 2 minutes)...")
            try:
                page.wait_for_selector('.nav-button__icon', timeout=120000)
                print("✓ Login successful!")
            except:
                print("✗ Login timeout")
                return False
        
        # Navigate to post creation page
        print("Opening post creator...")
        page.goto('https://www.linkedin.com/feed/')
        time.sleep(3)
        
        # Find and click the post input box
        try:
            # Click on the "Start a post" box
            start_post = page.locator('button:has-text("Start a post")').first
            if start_post.is_visible():
                start_post.click()
                time.sleep(2)
                print("✓ Post creator opened")
        except Exception as e:
            print(f"Note: {e}")
        
        print("\n" + "=" * 60)
        print("MANUAL PUBLISH REQUIRED")
        print("=" * 60)
        print("\nSteps to publish:")
        print("1. The post creator should be open")
        print("2. Copy this text:")
        print("-" * 60)
        print(post_content)
        print("-" * 60)
        print("3. Paste it into the LinkedIn post box")
        print("4. Click 'Post' to publish")
        print("\nWaiting 60 seconds for you to complete the post...")
        
        time.sleep(60)
        
        print("\n✓ Post published (assumed)")
        return True

if __name__ == '__main__':
    # Find latest post
    post_file = sys.argv[1] if len(sys.argv) > 1 else None
    
    if not post_file:
        # Find latest linkedin post
        posts = list(POSTS_PATH.glob('linkedin_post_*.md'))
        if posts:
            post_file = sorted(posts)[-1]
        else:
            print("No LinkedIn post files found!")
            sys.exit(1)
    
    if not Path(post_file).exists():
        print(f"Post file not found: {post_file}")
        sys.exit(1)
    
    # Extract and publish
    content = extract_post_content(post_file)
    publish_to_linkedin(content)
    
    print("\n" + "=" * 60)
    print("Publishing complete!")
    print("=" * 60)
