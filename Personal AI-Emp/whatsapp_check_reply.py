#!/usr/bin/env python3
"""
WhatsApp Message Checker & Auto-Reply
Checks WhatsApp messages for keywords and offers to reply.

Keywords: urgent, invoice, payments, sales, client, project, budget
"""

import time
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

# Configuration
SESSION_PATH = Path(__file__).parent / 'sessions' / 'wtsapp'
KEYWORDS = ['urgent', 'invoice', 'payments', 'sales', 'client', 'project', 'budget']
PRIORITY_KEYWORDS = {
    'urgent': 'CRITICAL',
    'invoice': 'HIGH',
    'payments': 'HIGH',
    'sales': 'MEDIUM',
    'client': 'MEDIUM',
    'project': 'MEDIUM',
    'budget': 'HIGH'
}

def check_and_reply():
    """Check WhatsApp messages and reply if keywords match."""
    print("=" * 60)
    print("WhatsApp Message Checker & Auto-Reply")
    print("=" * 60)
    print(f"Keywords: {', '.join(KEYWORDS)}")
    print("=" * 60)
    
    with sync_playwright() as p:
        # Launch browser with saved session
        print("\nLaunching WhatsApp Web with saved session...")
        try:
            context = p.chromium.launch_persistent_context(
                user_data_dir=str(SESSION_PATH),
                headless=False,
                viewport={'width': 1280, 'height': 720}
            )
        except Exception as e:
            print(f"Error launching browser: {e}")
            print("\nQR code scan required!")
            print("Please scan QR code with WhatsApp mobile app")
            context = p.chromium.launch_persistent_context(
                user_data_dir=str(SESSION_PATH),
                headless=False,
                viewport={'width': 1280, 'height': 720}
            )
        
        page = context.pages[0] if context.pages else context.new_page()
        
        # Navigate to WhatsApp Web
        print("Navigating to WhatsApp Web...")
        page.goto('https://web.whatsapp.com')
        time.sleep(5)
        
        # Check if logged in
        try:
            page.wait_for_selector('div[role="row"]', timeout=10000)
            print("✓ Logged in!")
        except:
            print("\n" + "=" * 60)
            print("QR CODE SCAN REQUIRED")
            print("=" * 60)
            print("1. Open WhatsApp on phone")
            print("2. Settings → Linked Devices")
            print("3. Link a Device")
            print("4. Scan QR code")
            print("=" * 60)
            print("\nWaiting for login (up to 2 minutes)...")
            
            try:
                page.wait_for_selector('div[role="row"]', timeout=120000)
                print("\n✓ Login successful!")
            except:
                print("✗ Login timeout")
                return
        
        time.sleep(3)
        
        print("\n" + "=" * 60)
        print("MANUAL MESSAGE CHECK")
        print("=" * 60)
        print("\nPlease check the browser window for new messages.")
        print("Look for messages containing these keywords:")
        print(f"  {', '.join(KEYWORDS)}")
        print("\nIf you find a message with keywords:")
        print("  1. Note the contact name")
        print("  2. Note the message content")
        print("  3. I'll help you reply")
        print("\nWaiting 60 seconds for you to check...")
        time.sleep(60)
        
        print("\n" + "=" * 60)
        print("REPLY ASSISTANT")
        print("=" * 60)
        
        # Get user input
        contact = input("\nEnter contact name (or press Enter to skip): ").strip()
        if not contact:
            print("No contact entered. Skipping reply.")
            return
        
        message_text = input("Enter the message you received: ").strip()
        
        # Check for keywords
        message_lower = message_text.lower()
        matches = [kw for kw in KEYWORDS if kw in message_lower]
        
        if matches:
            print(f"\n✓ Keywords found: {', '.join(matches)}")
            
            # Determine priority
            priority = 'LOW'
            for kw, prio in PRIORITY_KEYWORDS.items():
                if kw in message_lower and prio in ['CRITICAL', 'HIGH']:
                    priority = prio
                    break
            
            print(f"Priority: {priority}")
            
            # Suggest reply
            print("\n" + "=" * 60)
            print("SUGGESTED REPLIES")
            print("=" * 60)
            
            if 'urgent' in message_lower:
                print("\n[URGENT] Reply:")
                print("  'I understand this is urgent. Let me prioritize this and get back to you within the hour.'")
            
            if 'sales' in message_lower or 'project' in message_lower:
                print("\n[SALES/PROJECT] Reply:")
                print("  'Thank you for your interest! We'd love to discuss your project. When would be a good time for a call?'")
            
            if 'budget' in message_lower:
                print("\n[BUDGET] Reply:")
                print("  'Thanks for sharing the budget details. We can work within that range. Let's schedule a call to discuss specifics.'")
            
            if 'invoice' in message_lower or 'payments' in message_lower:
                print("\n[INVOICE/PAYMENT] Reply:")
                print("  'I'll forward this to our accounts team. They'll get back to you shortly.'")
            
            # Custom reply
            print("\n" + "=" * 60)
            custom = input("\nEnter your custom reply (or press Enter for suggested): ").strip()
            
            if not custom:
                # Use suggested reply based on keywords
                if 'urgent' in message_lower:
                    custom = "I understand this is urgent. Let me prioritize this and get back to you within the hour."
                elif 'sales' in message_lower or 'project' in message_lower:
                    custom = "Thank you for your interest! We'd love to discuss your project. When would be a good time for a call?"
                else:
                    custom = "Thank you for your message. We'll get back to you soon."
            
            print(f"\nSending to: {contact}")
            print(f"Message: {custom}")
            
            # Send via reply tool
            print("\nOpening WhatsApp reply tool...")
            
            # Search for contact
            try:
                search_box = page.locator('div[contenteditable="true"][data-tab="3"]').first
                search_box.click()
                time.sleep(1)
                search_box.fill(contact)
                time.sleep(2)
                
                # Click on first contact
                contact_elem = page.locator('span[title]').first
                if contact_elem.is_visible():
                    contact_elem.click()
                    time.sleep(2)
                    print(f"✓ Chat opened with {contact}")
            except Exception as e:
                print(f"Could not find contact automatically: {e}")
                print("Please select the contact manually in the browser")
            
            # Type and send message
            try:
                message_box = page.locator('div[contenteditable="true"][data-tab="10"]').first
                message_box.click()
                time.sleep(1)
                message_box.fill(custom)
                time.sleep(1)
                page.keyboard.press('Enter')
                time.sleep(2)
                print("✓ Message sent!")
            except Exception as e:
                print(f"Could not send automatically: {e}")
                print("Please send the message manually in the browser")
                print(f"Copy this text: {custom}")
                time.sleep(30)
            
            print("\n✓ Reply complete!")
        else:
            print(f"\nNo keywords found in message. No action needed.")
        
        print("\n" + "=" * 60)
        print("Done!")
        print("=" * 60)
        time.sleep(5)

if __name__ == '__main__':
    check_and_reply()
