#!/usr/bin/env python3
"""
Social Summary Generator - Gold Tier Skill
===========================================

Processes Facebook/Instagram messages from /Needs_Action, generates summaries,
and drafts responses for sales leads. Requires HITL approval before sending.

Features:
- Scans /Needs_Action for Facebook/Instagram files
- Generates detailed message/post summary
- Drafts response for sales leads
- Saves to /Plans/facebook_draft_[date].md or instagram_draft_[date].md
- Routes to HITL for approval

Usage:
    python social_summary_generator.py

Or as skill:
    @Social Summary Generator process Needs_Action
"""

import os
import sys
import re
from datetime import datetime
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    os.system('chcp 65001 >nul 2>&1')

# Configuration - go up 2 levels: skills/SocialSummaryGenerator -> skills -> .qwen -> project root
VAULT_PATH = Path(__file__).parent.parent.parent.parent / "AI_Employee_Vault"
NEEDS_ACTION_PATH = VAULT_PATH / "Needs_Action"
PLANS_PATH = VAULT_PATH / "Plans"
PENDING_APPROVAL_PATH = VAULT_PATH / "Pending_Approval"
LOGS_PATH = VAULT_PATH / "Logs"

# Platform indicators
FACEBOOK_INDICATORS = ['Facebook', 'facebook', 'FB', 'fb']
INSTAGRAM_INDICATORS = ['Instagram', 'instagram', 'IG', 'ig', 'DM']


def ensure_directories():
    """Ensure all required directories exist."""
    for path in [NEEDS_ACTION_PATH, PLANS_PATH, PENDING_APPROVAL_PATH, LOGS_PATH]:
        path.mkdir(parents=True, exist_ok=True)


def scan_social_files():
    """Scan Needs_Action for Facebook/Instagram files."""
    if not NEEDS_ACTION_PATH.exists():
        print(f"[WARN] Needs_Action folder not found at {NEEDS_ACTION_PATH}")
        return []
    
    files = []
    for f in NEEDS_ACTION_PATH.glob("*.md"):
        try:
            content = f.read_text(encoding='utf-8')
            # Check if it's a social media file
            if is_social_media_file(content, f.name):
                files.append({
                    'name': f.name,
                    'path': f,
                    'content': content,
                    'platform': detect_platform(content, f.name)
                })
        except Exception as e:
            print(f"[ERROR] Reading {f.name}: {e}")
    
    return files


def is_social_media_file(content, filename):
    """Check if file is from Facebook or Instagram."""
    content_lower = content.lower()
    filename_lower = filename.lower()
    
    # Check for platform indicators in content
    for indicator in FACEBOOK_INDICATORS + INSTAGRAM_INDICATORS:
        if indicator.lower() in content_lower or indicator.lower() in filename_lower:
            return True
    
    # Check YAML frontmatter for Type
    type_match = re.search(r'Type:\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
    if type_match:
        type_value = type_match.group(1).lower()
        if 'facebook' in type_value or 'instagram' in type_value:
            return True
    
    return False


def detect_platform(content, filename):
    """Detect which platform the file is from."""
    content_lower = content.lower()
    filename_lower = filename.lower()
    
    # Check filename first
    if 'facebook' in filename_lower or 'fb' in filename_lower:
        return 'Facebook'
    if 'instagram' in filename_lower or 'ig_' in filename_lower:
        return 'Instagram'
    
    # Check content
    for indicator in FACEBOOK_INDICATORS:
        if indicator.lower() in content_lower:
            return 'Facebook'
    
    for indicator in INSTAGRAM_INDICATORS:
        if indicator.lower() in content_lower:
            return 'Instagram'
    
    return 'Unknown'


def extract_message_info(content):
    """Extract message information from YAML frontmatter and body."""
    info = {
        'from': 'Unknown',
        'subject': 'No Subject',
        'received': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'platform': 'Unknown',
        'priority': 'medium',
        'keywords': [],
        'body': '',
        'summary': ''
    }
    
    # Extract YAML frontmatter fields
    patterns = {
        'from': r'From:\s*(.+?)(?:\n|$)',
        'subject': r'Subject:\s*(.+?)(?:\n|$)',
        'received': r'Received:\s*(.+?)(?:\n|$)',
        'platform': r'Platform:\s*(.+?)(?:\n|$)',
        'priority': r'Priority:\s*(.+?)(?:\n|$)',
        'keywords': r'Keywords:\s*(.+?)(?:\n|$)',
    }
    
    for field, pattern in patterns.items():
        match = re.search(pattern, content, re.IGNORECASE)
        if match:
            value = match.group(1).strip()
            if field == 'keywords':
                info[field] = [k.strip() for k in value.split(',')]
            else:
                info[field] = value
    
    # Extract body (after the last ---)
    body_match = re.search(r'## Message Content\s*\n(.*?)(?=---|\Z)', content, re.DOTALL | re.IGNORECASE)
    if body_match:
        info['body'] = body_match.group(1).strip()
    
    # Extract existing summary
    summary_match = re.search(r'## Summary\s*\n(.*?)(?=---|\Z)', content, re.DOTALL | re.IGNORECASE)
    if summary_match:
        info['summary'] = summary_match.group(1).strip()
    
    return info


def generate_detailed_summary(info):
    """Generate a detailed summary of the social media message."""
    summary_parts = []
    
    # Platform and sender
    summary_parts.append(f"**Platform:** {info['platform']}")
    summary_parts.append(f"**From:** {info['from']}")
    summary_parts.append(f"**Received:** {info['received']}")
    summary_parts.append(f"**Priority:** {info['priority']}")
    
    if info['keywords']:
        summary_parts.append(f"**Keywords:** {', '.join(info['keywords'])}")
    
    # Determine intent
    intent = classify_intent(info['body'], info['keywords'])
    summary_parts.append(f"**Intent:** {intent}")
    
    # Generate summary text
    body_preview = info['body'][:200] + "..." if len(info['body']) > 200 else info['body']
    summary_parts.append(f"\n**Message Preview:** {body_preview}")
    
    return "\n".join(summary_parts)


def classify_intent(body, keywords):
    """Classify the intent of the message."""
    body_lower = body.lower()
    
    # Sales inquiry
    if any(word in body_lower for word in ['buy', 'purchase', 'price', 'cost', 'quote', 'interested']):
        return "Sales Inquiry - High Priority"
    
    # Project collaboration
    if any(word in body_lower for word in ['project', 'collaborate', 'partnership', 'work together']):
        return "Project Collaboration"
    
    # Client inquiry
    if 'client' in keywords or any(word in body_lower for word in ['hire', 'service', 'help']):
        return "Client Inquiry"
    
    # General inquiry
    if keywords:
        return "Business Inquiry"
    
    return "General Message"


def is_sales_lead(info):
    """Determine if the message is a sales lead."""
    sales_keywords = ['sales', 'buy', 'purchase', 'price', 'cost', 'quote', 'budget', 'investment']
    body_lower = info['body'].lower()
    
    # Check keywords
    if 'sales' in info['keywords'] or 'client' in info['keywords']:
        return True
    
    # Check body content
    if any(kw in body_lower for kw in sales_keywords):
        return True
    
    # Check priority
    if info['priority'].lower() in ['high', 'critical']:
        return True
    
    return False


def draft_response(info, platform):
    """Draft a response for the social media message."""
    intent = classify_intent(info['body'], info['keywords'])
    
    if platform == 'Facebook':
        greeting = "Hi there!"
        signoff = "Best regards"
    else:  # Instagram
        greeting = "Hey!"
        signoff = "Thanks"
    
    # Determine response type
    if 'Sales Inquiry' in intent:
        response_body = f"""{greeting} 

Thank you for your interest in our services! We'd love to help you with your needs.

Could you please share more details about:
- Your specific requirements
- Timeline expectations
- Budget range (if comfortable sharing)

This will help us provide you with the most accurate quote and solution.

Looking forward to hearing from you!

{signoff},
[Your Name]
[Company Name]
[Contact Information]"""
    
    elif 'Project Collaboration' in intent:
        response_body = f"""{greeting}

Thanks for reaching out about this project opportunity!

We're definitely interested in exploring a collaboration. To better understand how we can help:

- What's the project scope?
- What's your expected timeline?
- Are there any specific deliverables you have in mind?

Let's schedule a quick call to discuss the details.

{signoff},
[Your Name]
[Company Name]"""
    
    else:
        response_body = f"""{greeting}

Thank you for your message!

We appreciate you reaching out. Could you please provide more details about your inquiry so we can assist you better?

We typically respond within 24 hours during business days.

{signoff},
[Your Name]
[Company Name]"""
    
    return response_body


def create_draft_file(info, platform, draft_response, output_dir):
    """Create a draft file in the Plans folder."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    platform_lower = platform.lower()
    filename = f"{platform_lower}_draft_{timestamp}_{info['from'][:20].replace(' ', '_')}.md"
    
    # Clean filename
    filename = re.sub(r'[^a-zA-Z0-9_\-\.]', '_', filename)
    
    filepath = output_dir / filename
    
    detailed_summary = generate_detailed_summary(info)
    is_lead = is_sales_lead(info)
    
    content = f"""---
Type: Social Media Response Draft
Platform: {platform}
Original_File: {info['name']}
From: {info['from']}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Priority: {info['priority']}
Is_Sales_Lead: {str(is_lead)}
HITL_Required: true
Status: draft
---

# {platform} Response Draft

## Message Summary

{detailed_summary}

---

## Drafted Response

{draft_response}

---

## Recommended Actions

"""
    
    if is_lead:
        content += """- [ ] Review and customize the response
- [ ] Verify pricing/quote information
- [ ] Submit for HITL approval
- [ ] Send via platform after approval
- [ ] Log interaction in CRM
"""
    else:
        content += """- [ ] Review and customize the response
- [ ] Submit for HITL approval
- [ ] Send via platform after approval
"""
    
    content += f"""
---

## HITL Approval Required

**This draft requires human approval before sending.**

Reason: {platform} response to {info['from']} regarding "{info['subject'][:50]}..."

To approve:
1. Review the draft response above
2. Customize as needed
3. Submit to Pending_Approval folder
4. Wait for HITL approval before sending

---
*Generated by Social Summary Generator - Gold Tier Skill*
"""
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filepath


def route_to_pending_approval(draft_path, info):
    """Move draft to Pending_Approval for HITL review."""
    try:
        # Read draft
        with open(draft_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Add approval metadata
        if 'HITL_Required: true' not in content:
            content = content.replace(
                'Status: draft',
                'Status: draft\nHITL_Required: true\nApproval_Type: social_response'
            )
        
        # Create approval file
        approval_filename = f"approval_{draft_path.name}"
        approval_path = PENDING_APPROVAL_PATH / approval_filename
        
        with open(approval_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return approval_path
    except Exception as e:
        print(f"[ERROR] Routing to approval: {e}")
        return None


def create_log_entry(results, log_path):
    """Create a log entry for the processing run."""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    date_suffix = datetime.now().strftime('%Y%m%d')
    
    log_filename = f"social_summary_{date_suffix}.md"
    log_filepath = log_path / log_filename
    
    # Build log content
    log_content = f"""# Social Summary Generator Log

**Generated:** {timestamp}
**Total Files Processed:** {len(results)}
**Sales Leads:** {sum(1 for r in results if r.get('is_sales_lead', False))}
**Drafts Created:** {sum(1 for r in results if r.get('draft_created', False))}

---

## Processing Results

"""
    
    for result in results:
        status = "[OK]" if result.get('success', False) else "[ERROR]"
        log_content += f"""### {result['file_name']}
- **Status:** {status}
- **Platform:** {result.get('platform', 'Unknown')}
- **Is Sales Lead:** {result.get('is_sales_lead', False)}
- **Draft File:** {result.get('draft_file', 'N/A')}
- **Approval File:** {result.get('approval_file', 'N/A')}

"""
    
    log_content += f"""---

## Notes

- All drafts require HITL approval before sending
- Sales leads are prioritized for immediate response
- Response templates follow company guidelines

---
*Generated by Social Summary Generator - Gold Tier Skill*
"""
    
    # Write log
    with open(log_filepath, 'w', encoding='utf-8') as f:
        f.write(log_content)
    
    return log_filepath


def process_social_files():
    """Main processing function for Social Summary Generator."""
    print("=" * 60)
    print("Social Summary Generator - Gold Tier")
    print("=" * 60)
    
    # Ensure directories exist
    ensure_directories()
    
    # Scan for social media files
    print("\n[SCAN] Scanning Needs_Action for Facebook/Instagram files...")
    files = scan_social_files()
    
    if not files:
        print("[OK] No Facebook/Instagram files found in Needs_Action")
        print("\n[INFO] Log path: Check Logs/social_summary_*.md for previous runs")
        return []
    
    print(f"Found {len(files)} social media file(s)\n")
    
    # Process each file
    results = []
    for file_info in files:
        print(f"[FILE] Processing: {file_info['name']} ({file_info['platform']})")
        
        try:
            # Extract message info
            info = extract_message_info(file_info['content'])
            info['name'] = file_info['name']
            print(f"   -> From: {info['from']}")
            print(f"   -> Priority: {info['priority']}")
            
            # Check if sales lead
            is_lead = is_sales_lead(info)
            print(f"   -> Sales Lead: {is_lead}")
            
            # Generate detailed summary
            summary = generate_detailed_summary(info)
            print(f"   -> Summary generated")
            
            # Draft response
            draft = draft_response(info, file_info['platform'])
            print(f"   -> Response drafted")
            
            # Create draft file
            draft_path = create_draft_file(info, file_info['platform'], draft, PLANS_PATH)
            print(f"   -> Draft saved: {draft_path.name}")
            
            # Route to approval
            approval_path = route_to_pending_approval(draft_path, info)
            if approval_path:
                print(f"   -> Routed to approval: {approval_path.name}")
            
            results.append({
                'file_name': file_info['name'],
                'platform': file_info['platform'],
                'is_sales_lead': is_lead,
                'draft_created': True,
                'draft_file': str(draft_path),
                'approval_file': str(approval_path) if approval_path else 'N/A',
                'success': True
            })
            
        except Exception as e:
            print(f"   -> [ERROR] {e}")
            results.append({
                'file_name': file_info['name'],
                'platform': file_info['platform'],
                'success': False,
                'error': str(e)
            })
        
        print()
    
    # Create log
    print("[LOG] Creating processing log...")
    log_path = create_log_entry(results, LOGS_PATH)
    print(f"[OK] Log created: {log_path}")
    
    # Print summary
    successful = sum(1 for r in results if r.get('success', False))
    sales_leads = sum(1 for r in results if r.get('is_sales_lead', False))
    
    print("\n" + "=" * 60)
    print("Processing Summary")
    print("=" * 60)
    print(f"Total Files: {len(results)}")
    print(f"Successful: {successful}/{len(results)}")
    print(f"Sales Leads: {sales_leads}")
    print(f"Drafts Created: {successful}")
    print(f"\n[INFO] Log path: {log_path}")
    print(f"[INFO] Check Plans/ for draft responses")
    print(f"[INFO] Check Pending_Approval/ for items awaiting approval")
    print("=" * 60)
    
    return results


if __name__ == '__main__':
    try:
        process_social_files()
    except KeyboardInterrupt:
        print("\n\n[WARN] Social Summary Generator stopped by user")
    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()
