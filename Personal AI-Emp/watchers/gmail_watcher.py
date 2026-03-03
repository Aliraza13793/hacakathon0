#!/usr/bin/env python3
"""
Gmail Watcher - Silver Tier
Monitors unread important emails with specific keywords and saves them as markdown files.

Keywords: urgent, invoice, payments, sales
Check interval: 120 seconds
Output: AI_Employee_Vault/Needs_Action/*.md with YAML frontmatter

HOW TO RUN:
    pm2 start watchers/gmail_watcher.py --name "gmail_watcher" --interpreter python3

HOW TO TEST:
    1. Send yourself an email with subject containing "urgent" or "invoice" or "payments" or "sales"
    2. Mark the email as important (star it)
    3. Run the script manually: python watchers/gmail_watcher.py
    4. Check AI_Employee_Vault/Needs_Action/ for the generated .md file

SETUP:
    1. Enable Gmail API: https://developers.google.com/gmail/api/quickstart/python
    2. Download credentials.json to project root
    3. Install dependencies: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
    4. Run once manually to authorize: python watchers/gmail_watcher.py
"""

import os
import sys
import time
import base64
from datetime import datetime
from pathlib import Path
from email import message_from_bytes

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
except ImportError:
    print("Missing dependencies. Install with:")
    print("pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")
    sys.exit(1)

# Configuration
CHECK_INTERVAL = 120  # seconds
KEYWORDS = ['urgent', 'invoice', 'payments', 'sales']
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
CREDENTIALS_FILE = Path(__file__).parent.parent / 'credentials.json'
TOKEN_FILE = Path(__file__).parent.parent / 'token.json'
OUTPUT_DIR = Path(__file__).parent.parent / 'AI_Employee_Vault' / 'Needs_Action'


def get_gmail_service():
    """Authenticate and return Gmail API service."""
    creds = None
    
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_FILE.exists():
                print(f"Error: credentials.json not found at {CREDENTIALS_FILE}")
                print("Please download credentials.json from Google Cloud Console")
                sys.exit(1)
            
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(TOKEN_FILE, 'w') as f:
            f.write(creds.to_json())
    
    return build('gmail', 'v1', credentials=creds)


def decode_message(message):
    """Decode Gmail message parts."""
    try:
        if 'parts' in message:
            for part in message['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data', '')
                    if data:
                        return base64.urlsafe_b64decode(data).decode('utf-8')
        elif 'body' in message:
            data = message['body'].get('data', '')
            if data:
                return base64.urlsafe_b64decode(data).decode('utf-8')
    except Exception as e:
        print(f"Error decoding message: {e}")
    return ""


def get_headers(message):
    """Extract headers from Gmail message."""
    headers = {}
    for header in message['payload']['headers']:
        name = header['name'].lower()
        value = header['value']
        headers[name] = value
    return headers


def contains_keyword(text, keywords):
    """Check if text contains any of the keywords."""
    text_lower = text.lower()
    return any(keyword.lower() in text_lower for keyword in keywords)


def save_as_markdown(email_data, output_dir):
    """Save email data as markdown file with YAML frontmatter."""
    timestamp = datetime.strptime(email_data['received'], '%Y-%m-%d %H:%M:%S')
    filename = f"{timestamp.strftime('%Y%m%d_%H%M%S')}_{email_data['subject'][:50]}.md"
    filename = "".join(c for c in filename if c.isalnum() or c in (' ', '_', '-', '.')).strip()
    
    filepath = output_dir / filename
    
    # Determine priority based on keywords
    subject_lower = email_data['subject'].lower()
    if 'urgent' in subject_lower:
        priority = 'critical'
    elif 'invoice' in subject_lower or 'payments' in subject_lower:
        priority = 'high'
    else:
        priority = 'medium'
    
    content = f"""---
Type: Email
From: {email_data['from']}
Subject: {email_data['subject']}
Received: {email_data['received']}
Priority: {priority}
Status: pending
---

# Email: {email_data['subject']}

**From:** {email_data['from']}  
**Received:** {email_data['received']}  
**Priority:** {priority}  
**Status:** {email_data['status']}

---

## Message Content

{email_data['body']}

---

## Action Required

- [ ] Review and respond to this email
- [ ] Update status when completed

---
*Generated by Gmail Watcher on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filepath


def check_gmail(service, output_dir):
    """Check Gmail for unread important messages with keywords."""
    try:
        # Search for unread messages
        results = service.users().messages().list(
            userId='me',
            q='is:unread is:important',
            maxResults=50
        ).execute()
        
        messages = results.get('messages', [])
        
        if not messages:
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] No unread important messages")
            return 0
        
        processed = 0
        for msg in messages:
            message = service.users().messages().get(
                userId='me',
                id=msg['id'],
                format='full'
            ).execute()
            
            headers = get_headers(message)
            subject = headers.get('subject', '')
            from_addr = headers.get('from', '')
            date_str = headers.get('date', '')
            
            # Parse date
            try:
                from email.utils import parsedate_to_datetime
                dt = parsedate_to_datetime(date_str)
                received = dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                received = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            body = decode_message(message['payload'])
            
            # Check if subject or body contains keywords
            if contains_keyword(subject, KEYWORDS) or contains_keyword(body, KEYWORDS):
                email_data = {
                    'from': from_addr,
                    'subject': subject,
                    'received': received,
                    'body': body[:2000] if body else '',  # Truncate long bodies
                    'status': 'pending'
                }
                
                filepath = save_as_markdown(email_data, output_dir)
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Saved: {filepath.name}")
                
                # Mark as read
                service.users().messages().modify(
                    userId='me',
                    id=msg['id'],
                    body={'removeLabelIds': ['UNREAD']}
                ).execute()
                
                processed += 1
        
        return processed
    
    except Exception as e:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Error checking Gmail: {e}")
        return 0


def main():
    """Main loop for Gmail watcher."""
    print("=" * 60)
    print("Gmail Watcher - Silver Tier")
    print("=" * 60)
    print(f"Keywords: {', '.join(KEYWORDS)}")
    print(f"Check interval: {CHECK_INTERVAL} seconds")
    print(f"Output directory: {OUTPUT_DIR}")
    print("=" * 60)
    
    # Ensure output directory exists
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # Check for credentials
    if not CREDENTIALS_FILE.exists():
        print(f"\nError: credentials.json not found at {CREDENTIALS_FILE}")
        print("Please download credentials.json from Google Cloud Console")
        print("Visit: https://developers.google.com/gmail/api/quickstart/python")
        return
    
    print("\nInitializing Gmail service...")
    service = get_gmail_service()
    print("Gmail service initialized successfully!\n")
    
    print(f"Starting Gmail watcher (Ctrl+C to stop)...")
    
    try:
        while True:
            count = check_gmail(service, OUTPUT_DIR)
            if count > 0:
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Processed {count} message(s)")
            
            time.sleep(CHECK_INTERVAL)
    
    except KeyboardInterrupt:
        print("\n\nGmail Watcher stopped by user")
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
