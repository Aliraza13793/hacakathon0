#!/usr/bin/env python3
"""
WhatsApp Reply Tool - Silver Tier
Send WhatsApp messages to contacts on requirement basis.

Usage:
    py whatsapp_reply.py --to "Contact Name" --message "Your message"
    py whatsapp_reply.py --phone "+1234567890" --message "Your message"

Interactive Mode:
    py whatsapp_reply.py
"""

import sys
import time
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

# Configuration
SESSION_PATH = Path(__file__).parent / 'sessions' / 'wtsapp'
WHATSAPP_URL = 'https://web.whatsapp.com'


def send_message(to, message, use_phone=False):
    """Send WhatsApp message to contact or phone number."""
    print("=" * 60)
    print("WhatsApp Reply Tool")
    print("=" * 60)
    print(f"To: {to}")
    print(f"Message: {message}")
    print("=" * 60)
    
    with sync_playwright() as p:
        # Launch browser with saved session
        print("\nLaunching browser with saved WhatsApp session...")
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(SESSION_PATH),
            headless=False,
            viewport={'width': 1280, 'height': 720}
        )
        
        page = context.pages[0] if context.pages else context.new_page()
        
        # Navigate to WhatsApp Web
        print("Navigating to WhatsApp Web...")
        page.goto(WHATSAPP_URL)
        time.sleep(5)
        
        # Check if logged in
        try:
            page.wait_for_selector('div[data-testid="default-user"]', timeout=10000)
            print("✓ Logged in!")
        except:
            print("\n" + "=" * 60)
            print("QR CODE SCAN REQUIRED")
            print("=" * 60)
            print("Please scan QR code with WhatsApp mobile app:")
            print("1. Open WhatsApp on phone")
            print("2. Settings → Linked Devices")
            print("3. Link a Device")
            print("4. Scan QR code")
            print("=" * 60)
            print("\nWaiting for login (up to 2 minutes)...")
            
            try:
                page.wait_for_selector('div[data-testid="default-user"]', timeout=120000)
                print("\n✓ Login successful!")
            except:
                print("✗ Login timeout")
                return False
        
        time.sleep(3)
        
        if use_phone:
            # Send via wa.me link for phone numbers
            print(f"Opening chat for phone: {to}")
            page.goto(f'https://web.whatsapp.com/send?phone={to}')
            time.sleep(5)
        else:
            # Search for contact
            print(f"Searching for contact: {to}")
            
            # Click on search box
            try:
                search_box = page.locator('div[contenteditable="true"][data-tab="3"]').first
                search_box.click()
                time.sleep(1)
                
                # Type contact name
                search_box.fill(to)
                time.sleep(2)
                
                # Click on first contact result
                contact = page.locator('span[title]').first
                if contact.is_visible():
                    contact.click()
                    time.sleep(2)
                    print("✓ Contact found and chat opened")
            except Exception as e:
                print(f"Note: {e}")
                print("Please select contact manually in the browser")
        
        # Type and send message
        print("Sending message...")
        
        try:
            # Find message input box
            message_box = page.locator('div[contenteditable="true"][data-tab="10"]').first
            message_box.click()
            time.sleep(1)
            
            # Type message
            message_box.fill(message)
            time.sleep(1)
            
            # Press Enter to send
            page.keyboard.press('Enter')
            time.sleep(2)
            
            print("✓ Message sent!")
            
        except Exception as e:
            print(f"\n" + "=" * 60)
            print("MANUAL SEND REQUIRED")
            print("=" * 60)
            print(f"Please copy and send this message manually:")
            print("-" * 60)
            print(message)
            print("-" * 60)
            print("Waiting 30 seconds...")
            time.sleep(30)
        
        print("\n" + "=" * 60)
        print("Done!")
        print("=" * 60)
        return True


def interactive_mode():
    """Run in interactive mode with prompts."""
    print("=" * 60)
    print("WhatsApp Reply Tool - Interactive Mode")
    print("=" * 60)
    print("\nLeave a field empty to cancel.\n")
    
    # Get recipient
    to = input("Enter contact name or phone number: ").strip()
    if not to:
        print("Cancelled.")
        return
    
    # Get message
    message = input("Enter your message: ").strip()
    if not message:
        print("Cancelled.")
        return
    
    # Check if phone number
    use_phone = to.startswith('+') or to.isdigit()
    
    # Send message
    send_message(to, message, use_phone)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='WhatsApp Reply Tool')
    parser.add_argument('--to', '-t', help='Contact name or phone number')
    parser.add_argument('--message', '-m', help='Message to send')
    parser.add_argument('--phone', '-p', help='Phone number (with country code)')
    
    args = parser.parse_args()
    
    # Interactive mode if no args
    if not args.to and not args.phone:
        interactive_mode()
    else:
        to = args.phone if args.phone else args.to
        message = args.message
        use_phone = bool(args.phone)
        
        if not message:
            print("Error: --message is required")
            sys.exit(1)
        
        send_message(to, message, use_phone)
