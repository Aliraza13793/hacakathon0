#!/usr/bin/env python3
"""
Cross Domain Integrator - Gold Tier Skill
==========================================

Integrates personal (Gmail, WhatsApp) and business (LinkedIn, Twitter, Facebook) 
channels in one unified flow.

Features:
- Scans /Needs_Action for all pending items
- Classifies as personal (email/message) or business (sales/project/client)
- Routes personal to HITL approval handler
- Routes business to Auto LinkedIn Poster or similar
- Creates unified summary in /Logs/cross_domain_[date].md

Usage:
    python cross_domain_integrator.py

Or as skill:
    @Cross Domain Integrator process Needs_Action
"""

import os
import sys
import shutil
import re
from datetime import datetime
from pathlib import Path

# Fix Windows console encoding for Unicode emojis
if sys.platform == 'win32':
    os.system('chcp 65001 >nul 2>&1')

# Configuration - go up 2 levels: skills/CrossDomainIntegrator -> skills -> .qwen -> project root
VAULT_PATH = Path(__file__).parent.parent.parent.parent / "AI_Employee_Vault"
NEEDS_ACTION_PATH = VAULT_PATH / "Needs_Action"
PENDING_APPROVAL_PATH = VAULT_PATH / "Pending_Approval"
PLANS_PATH = VAULT_PATH / "Plans"
LOGS_PATH = VAULT_PATH / "Logs"

# Classification keywords
PERSONAL_KEYWORDS = ['email', 'message', 'whatsapp', 'gmail', 'personal', 'family', 'friend']
BUSINESS_KEYWORDS = ['sales', 'client', 'project', 'business', 'invoice', 'payment', 'linkedin', 'lead', 'opportunity']

# Source type indicators
PERSONAL_SOURCES = ['Email', 'WhatsApp', 'Gmail', 'Message']
BUSINESS_SOURCES = ['LinkedIn', 'Twitter', 'Facebook', 'Lead', 'Inquiry']


def ensure_directories():
    """Ensure all required directories exist."""
    for path in [NEEDS_ACTION_PATH, PENDING_APPROVAL_PATH, PLANS_PATH, LOGS_PATH]:
        path.mkdir(parents=True, exist_ok=True)


def scan_needs_action():
    """Scan Needs_Action for all pending files."""
    if not NEEDS_ACTION_PATH.exists():
        print(f"Warning: Needs_Action folder not found at {NEEDS_ACTION_PATH}")
        return []
    
    files = []
    for f in NEEDS_ACTION_PATH.glob("*.md"):
        try:
            content = f.read_text(encoding='utf-8')
            files.append({
                'name': f.name,
                'path': f,
                'content': content
            })
        except Exception as e:
            print(f"Error reading {f.name}: {e}")
    
    return files


def classify_item(content, filename):
    """
    Classify an item as personal or business based on content and metadata.
    
    Returns:
        dict: {
            'category': 'personal' | 'business',
            'confidence': float (0.0-1.0),
            'source_type': str,
            'reasons': list of strings
        }
    """
    content_lower = content.lower()
    
    # Extract source type from YAML frontmatter
    source_match = re.search(r'Type:\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
    source_type = source_match.group(1).strip() if source_match else 'Unknown'
    
    # Count keyword matches
    personal_score = 0
    business_score = 0
    
    # Check personal keywords
    for keyword in PERSONAL_KEYWORDS:
        if keyword in content_lower:
            personal_score += 1
    
    # Check business keywords
    for keyword in BUSINESS_KEYWORDS:
        if keyword in content_lower:
            business_score += 1
    
    # Check source type
    for source in PERSONAL_SOURCES:
        if source.lower() in source_type.lower() or source.lower() in content_lower:
            personal_score += 2
    
    for source in BUSINESS_SOURCES:
        if source.lower() in source_type.lower() or source.lower() in content_lower:
            business_score += 2
    
    # Determine classification
    total_score = personal_score + business_score
    if total_score == 0:
        # Default to business if unclear
        return {
            'category': 'business',
            'confidence': 0.5,
            'source_type': source_type,
            'reasons': ['No clear indicators, defaulting to business']
        }
    
    if personal_score > business_score:
        confidence = personal_score / total_score
        reasons = [f"Personal keywords matched: {personal_score}"]
        if source_match:
            reasons.append(f"Source type: {source_type}")
        return {
            'category': 'personal',
            'confidence': confidence,
            'source_type': source_type,
            'reasons': reasons
        }
    else:
        confidence = business_score / total_score
        reasons = [f"Business keywords matched: {business_score}"]
        if source_match:
            reasons.append(f"Source type: {source_type}")
        return {
            'category': 'business',
            'confidence': confidence,
            'source_type': source_type,
            'reasons': reasons
        }


def route_to_hitl(file_info):
    """
    Route personal item to HITL approval handler.
    Moves file to Pending_Approval with appropriate metadata.
    """
    try:
        # Add HITL metadata to frontmatter
        content = file_info['content']
        
        # Check if already has HITL metadata
        if 'HITL_Required: true' not in content:
            # Insert HITL metadata after existing frontmatter
            if content.startswith('---'):
                end_frontmatter = content.find('---', 3)
                if end_frontmatter > 0:
                    # Insert before closing ---
                    hitl_metadata = f"\nHITL_Required: true\nCategory: personal\nRoute: HITL_Approval\n"
                    content = content[:end_frontmatter] + hitl_metadata + content[end_frontmatter:]
        
        # Write to Pending_Approval
        dest_path = PENDING_APPROVAL_PATH / file_info['name']
        with open(dest_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Remove from Needs_Action
        file_info['path'].unlink()
        
        return {
            'success': True,
            'action': 'routed_to_hitl',
            'destination': str(dest_path)
        }
    except Exception as e:
        return {
            'success': False,
            'action': 'hitl_route_failed',
            'error': str(e)
        }


def route_to_auto_linkedin(file_info):
    """
    Route business item to Auto LinkedIn Poster.
    Creates a plan file and moves to Pending_Approval for review.
    """
    try:
        # Extract key information for LinkedIn post
        content = file_info['content']
        
        # Extract subject/title
        subject_match = re.search(r'Subject:\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
        subject = subject_match.group(1).strip() if subject_match else 'Business Opportunity'
        
        # Extract from field
        from_match = re.search(r'From:\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
        from_field = from_match.group(1).strip() if from_match else 'Unknown'
        
        # Create LinkedIn post plan
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        plan_name = f"linkedin_post_{timestamp}_{file_info['name']}"
        plan_path = PLANS_PATH / plan_name
        
        # Generate post draft
        post_draft = f"""---
Type: LinkedIn_Post
Source: {file_info['name']}
Category: business
HITL_Required: true
Priority: high
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
---

# LinkedIn Post Draft

## Source Information
- **Original File:** {file_info['name']}
- **From:** {from_field}
- **Subject:** {subject}
- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Suggested Post Content

🚀 Exciting opportunity ahead! 

We're working on innovative solutions that drive real business value. 
Stay tuned for updates on how we're helping clients achieve their goals.

#Business #Innovation #ClientSuccess #Growth

---

## Next Steps
- [ ] Review and customize post content
- [ ] Check Company_Handbook.md for tone guidelines
- [ ] Approve for posting via HITL

---
*Generated by Cross Domain Integrator - Gold Tier*
"""
        
        with open(plan_path, 'w', encoding='utf-8') as f:
            f.write(post_draft)
        
        # Move original to Pending_Approval with reference to plan
        updated_content = content
        if 'LinkedIn_Plan:' not in content:
            if updated_content.startswith('---'):
                end_frontmatter = updated_content.find('---', 3)
                if end_frontmatter > 0:
                    metadata = f"\nLinkedIn_Plan: {plan_name}\nCategory: business\nRoute: Auto_LinkedIn_Poster\n"
                    updated_content = updated_content[:end_frontmatter] + metadata + updated_content[end_frontmatter:]
        
        dest_path = PENDING_APPROVAL_PATH / file_info['name']
        with open(dest_path, 'w', encoding='utf-8') as f:
            f.write(updated_content)
        
        # Remove from Needs_Action
        file_info['path'].unlink()
        
        return {
            'success': True,
            'action': 'routed_to_linkedin',
            'plan_file': str(plan_path),
            'destination': str(dest_path)
        }
    except Exception as e:
        return {
            'success': False,
            'action': 'linkedin_route_failed',
            'error': str(e)
        }


def create_unified_summary(results, log_path):
    """
    Create unified summary log with both personal and business domains.
    """
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    date_suffix = datetime.now().strftime('%Y%m%d')
    
    personal_items = [r for r in results if r['classification']['category'] == 'personal']
    business_items = [r for r in results if r['classification']['category'] == 'business']
    
    summary = f"""# Cross Domain Integration Summary

**Generated:** {timestamp}
**Total Items Processed:** {len(results)}
**Personal Items:** {len(personal_items)}
**Business Items:** {len(business_items)}

---

## Personal Domain (Gmail, WhatsApp)

"""
    
    if personal_items:
        for item in personal_items:
            status = "✅ Routed to HITL" if item['routing']['success'] else f"❌ Error: {item['routing'].get('error', 'Unknown')}"
            summary += f"""### {item['file_name']}
- **Source:** {item['classification']['source_type']}
- **Confidence:** {item['classification']['confidence']:.1%}
- **Status:** {status}
- **Reasons:** {', '.join(item['classification']['reasons'])}

"""
    else:
        summary += "*No personal items processed in this run.*\n\n"
    
    summary += """---

## Business Domain (LinkedIn, Twitter, Facebook)

"""
    
    if business_items:
        for item in business_items:
            if item['routing']['success']:
                plan_file = item['routing'].get('plan_file', 'N/A')
                status = f"✅ Routed to Auto LinkedIn Poster (Plan: {Path(plan_file).name})"
            else:
                status = f"❌ Error: {item['routing'].get('error', 'Unknown')}"
            
            summary += f"""### {item['file_name']}
- **Source:** {item['classification']['source_type']}
- **Confidence:** {item['classification']['confidence']:.1%}
- **Status:** {status}
- **Reasons:** {', '.join(item['classification']['reasons'])}

"""
    else:
        summary += "*No business items processed in this run.*\n\n"
    
    summary += f"""---

## Integration Notes

- Personal items routed to HITL for human review before response
- Business items routed to Auto LinkedIn Poster for content drafting
- All items tracked in unified log for cross-domain visibility
- Gold Tier: Unified workflow across all communication channels

---
*Generated by Cross Domain Integrator - Gold Tier Skill*
"""
    
    # Write summary to logs
    summary_filename = f"cross_domain_{date_suffix}.md"
    summary_path = log_path / summary_filename
    
    # Append to existing log or create new
    if summary_path.exists():
        with open(summary_path, 'a', encoding='utf-8') as f:
            f.write(f"\n\n---\n\n## New Run: {timestamp}\n")
            # Add just the new items
            for item in results:
                category = item['classification']['category'].title()
                status = "✅" if item['routing']['success'] else "❌"
                summary_line = f"- {status} [{category}] {item['file_name']}: {item['routing']['action']}\n"
                f.write(summary_line)
    else:
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(summary)
    
    return summary_path


def process_needs_action():
    """
    Main processing function for Cross Domain Integrator.
    """
    print("=" * 60)
    print("Cross Domain Integrator - Gold Tier")
    print("=" * 60)
    
    # Ensure directories exist
    ensure_directories()
    
    # Scan Needs_Action
    print("\n[SCAN] Scanning Needs_Action folder...")
    files = scan_needs_action()
    
    if not files:
        print("[OK] No items found in Needs_Action folder")
        print("\n[INFO] Log path: Check Logs/cross_domain_*.md for previous runs")
        return []
    
    print(f"Found {len(files)} item(s) to process\n")
    
    # Process each file
    results = []
    for file_info in files:
        print(f"[FILE] Processing: {file_info['name']}")
        
        # Classify
        classification = classify_item(file_info['content'], file_info['name'])
        print(f"   -> Category: {classification['category'].title()} (confidence: {classification['confidence']:.1%})")
        
        # Route based on classification
        if classification['category'] == 'personal':
            print(f"   -> Routing: Personal -> HITL Approval")
            routing_result = route_to_hitl(file_info)
        else:
            print(f"   -> Routing: Business -> Auto LinkedIn Poster")
            routing_result = route_to_auto_linkedin(file_info)
        
        results.append({
            'file_name': file_info['name'],
            'classification': classification,
            'routing': routing_result
        })
        
        # Print result
        if routing_result['success']:
            print(f"   [OK] Success: {routing_result['action']}")
        else:
            print(f"   [ERROR] Error: {routing_result.get('error', 'Unknown error')}")
        print()
    
    # Create unified summary
    print("[LOG] Creating unified summary log...")
    log_path = create_unified_summary(results, LOGS_PATH)
    print(f"[OK] Log created: {log_path}")
    
    # Print summary
    personal_count = sum(1 for r in results if r['classification']['category'] == 'personal')
    business_count = sum(1 for r in results if r['classification']['category'] == 'business')
    success_count = sum(1 for r in results if r['routing']['success'])
    
    print("\n" + "=" * 60)
    print("Processing Summary")
    print("=" * 60)
    print(f"Total Items: {len(results)}")
    print(f"Personal (-> HITL): {personal_count}")
    print(f"Business (-> LinkedIn): {business_count}")
    print(f"Successful: {success_count}/{len(results)}")
    print(f"\n[INFO] Log path: {log_path}")
    print("=" * 60)
    
    return results


if __name__ == '__main__':
    try:
        process_needs_action()
    except KeyboardInterrupt:
        print("\n\n[WARN] Cross Domain Integrator stopped by user")
    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()
