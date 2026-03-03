#!/usr/bin/env python3
"""
WhatsApp Keyword Scanner & Action Taker
Scans Needs_Action files for keywords and suggests actions.

Keywords: urgent, invoice, payments, sales, client, project
"""

from pathlib import Path
import re

# Configuration
VAULT_PATH = Path(__file__).parent / 'AI_Employee_Vault'
NEEDS_ACTION_PATH = VAULT_PATH / 'Needs_Action'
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

def scan_files():
    """Scan all files in Needs_Action for keywords."""
    print("=" * 60)
    print("WhatsApp Keyword Scanner & Action Taker")
    print("=" * 60)
    
    if not NEEDS_ACTION_PATH.exists():
        print(f"Needs_Action folder not found: {NEEDS_ACTION_PATH}")
        return []
    
    files = list(NEEDS_ACTION_PATH.glob('*.md'))
    print(f"\nFound {len(files)} file(s) in Needs_Action\n")
    
    results = []
    
    for file in files:
        content = file.read_text(encoding='utf-8')
        content_lower = content.lower()
        
        # Find matching keywords
        matches = []
        for keyword in KEYWORDS:
            if keyword in content_lower:
                matches.append(keyword)
        
        if matches:
            # Determine priority
            priority = 'LOW'
            for kw, prio in PRIORITY_KEYWORDS.items():
                if kw in content_lower:
                    if prio in ['CRITICAL', 'HIGH']:
                        priority = prio
                        break
                    elif priority == 'LOW':
                        priority = prio
            
            # Extract key info
            phone_match = re.search(r'(?:phone|contact|number)[:\s]*(\+?[\d\s-]+)', content, re.I)
            budget_match = re.search(r'(?:budget|price|cost)[:\s]*\$?([\d,]+)', content, re.I)
            subject_match = re.search(r'(?:subject|about)[:\s]*(.+?)(?:\n|$)', content, re.I)
            
            result = {
                'file': file.name,
                'keywords': matches,
                'priority': priority,
                'phone': phone_match.group(1).strip() if phone_match else None,
                'budget': budget_match.group(1).strip() if budget_match else None,
                'subject': subject_match.group(1).strip() if subject_match else 'General Inquiry',
                'content': content[:200]
            }
            results.append(result)
            
            # Print summary
            print(f"[FILE] {file.name}")
            print(f"   Keywords: {', '.join(matches)}")
            print(f"   Priority: {priority}")
            if result['budget']:
                print(f"   Budget: ${result['budget']}")
            if result['subject']:
                print(f"   Subject: {result['subject']}")
            print(f"   Action: Reply required")
            print()
        else:
            print(f"[WARN] {file.name}: No keywords found")
    
    return results

def suggest_actions(results):
    """Suggest actions for each result."""
    if not results:
        print("No actions needed.")
        return
    
    print("=" * 60)
    print("SUGGESTED ACTIONS")
    print("=" * 60)
    
    for r in results:
        print(f"\n[FILE] {r['file']}")
        print(f"   Priority: {r['priority']}")

        if r['priority'] == 'CRITICAL':
            print("   [!!] IMMEDIATE ACTION REQUIRED")
            print("   -> Reply within 1 hour")
        elif r['priority'] == 'HIGH':
            print("   [!] High Priority")
            print("   -> Reply within 4 hours")
        else:
            print("   -> Reply within 24 hours")

        # Suggest reply
        if 'sales' in r['keywords'] or 'project' in r['keywords']:
            print("\n   Suggested Reply:")
            print("   'Thank you for your interest! We'd love to discuss your project.")
            print("    When would be a good time for a call?'")

        if 'budget' in r['keywords']:
            print("\n   [$] Budget mentioned - prepare quote")

        if 'invoice' in r['keywords'] or 'payments' in r['keywords']:
            print("\n   [$] Payment related - forward to accounts")

        print(f"\n   To reply:")
        print(f"   py whatsapp_reply.py -t \"Contact\" -m \"Your message\"")

if __name__ == '__main__':
    results = scan_files()
    suggest_actions(results)
    
    print("\n" + "=" * 60)
    print("Scan Complete!")
    print("=" * 60)
