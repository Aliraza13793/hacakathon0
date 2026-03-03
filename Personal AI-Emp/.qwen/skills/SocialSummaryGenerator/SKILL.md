# Social Summary Generator - Gold Tier Skill

## Overview

Processes Facebook/Instagram messages from `/Needs_Action`, generates detailed summaries, and drafts responses for sales leads. All responses require HITL approval before sending.

## Features

- **Platform Detection**: Automatically identifies Facebook vs Instagram messages
- **Message Analysis**: Extracts sender, priority, keywords, and intent
- **Summary Generation**: Creates detailed message summaries
- **Response Drafting**: Generates contextual responses based on message intent
- **Sales Lead Detection**: Prioritizes sales inquiries for immediate response
- **HITL Integration**: Routes all drafts to Pending_Approval for human review

## Usage

### As Qwen Skill
```
@Social Summary Generator process Needs_Action
```

### Direct Execution
```bash
cd "C:\Users\alira\Desktop\hacakathon\Personal AI-Emp"
py .qwen/skills/SocialSummaryGenerator/social_summary_generator.py
```

## Workflow

```
┌─────────────────────────┐
│    Needs_Action/        │
│  (Facebook/Instagram)   │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Scan & Detect         │
│   Platform Type         │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Extract Message Info  │
│   - Sender              │
│   - Priority            │
│   - Keywords            │
│   - Intent              │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Classify Intent       │
│   - Sales Inquiry       │
│   - Project Collab      │
│   - Client Inquiry      │
│   - General             │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Draft Response        │
│   (Contextual template) │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Save to Plans/        │
│   facebook_draft_*.md   │
│   instagram_draft_*.md  │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│   Route to HITL         │
│   Pending_Approval/     │
└─────────────────────────┘
```

## Intent Classification

| Intent | Triggers | Response Type |
|--------|----------|---------------|
| **Sales Inquiry** | buy, purchase, price, cost, quote, interested | Quote request + details |
| **Project Collaboration** | project, collaborate, partnership, work together | Scope discussion |
| **Client Inquiry** | client, hire, service, help | Service offering |
| **General Message** | No specific keywords | Standard acknowledgment |

## Output Files

### Draft Files → Plans/
```
facebook_draft_20260304_103000_John_Doe.md
instagram_draft_20260304_104500_Jane_Smith.md
```

**Content:**
```markdown
---
Type: Social Media Response Draft
Platform: Facebook
Original_File: 20260304_103000_facebook_John_Doe.md
From: John Doe
Generated: 2026-03-04 10:30:00
Priority: high
Is_Sales_Lead: true
HITL_Required: true
Status: draft
---

# Facebook Response Draft

## Message Summary

**Platform:** Facebook
**From:** John Doe
**Received:** 2026-03-04 10:30:00
**Priority:** high
**Keywords:** sales, project
**Intent:** Sales Inquiry - High Priority

**Message Preview:** Hi, I'm interested in your AI services for a sales project...

---

## Drafted Response

Hi there! 

Thank you for your interest in our services! We'd love to help you with your needs.

Could you please share more details about:
- Your specific requirements
- Timeline expectations
- Budget range (if comfortable sharing)

...

---

## HITL Approval Required

**This draft requires human approval before sending.**
```

### Approval Files → Pending_Approval/
```
approval_facebook_draft_20260304_103000_John_Doe.md
```

### Log Files → Logs/
```
social_summary_20260304.md
```

## Example Session

```
@Social Summary Generator process Needs_Action

============================================================
Social Summary Generator - Gold Tier
============================================================

[SCAN] Scanning Needs_Action for Facebook/Instagram files...
Found 2 social media file(s)

[FILE] Processing: 20260304_103000_facebook_John_Doe.md (Facebook)
   -> From: John Doe
   -> Priority: high
   -> Sales Lead: true
   -> Summary generated
   -> Response drafted
   -> Draft saved: facebook_draft_20260304_103000_John_Doe.md
   -> Routed to approval: approval_facebook_draft_20260304_103000_John_Doe.md

[FILE] Processing: 20260304_104500_instagram_Jane_Smith.md (Instagram)
   -> From: Jane Smith
   -> Priority: medium
   -> Sales Lead: false
   -> Summary generated
   -> Response drafted
   -> Draft saved: instagram_draft_20260304_104500_Jane_Smith.md
   -> Routed to approval: approval_instagram_draft_20260304_104500_Jane_Smith.md

[LOG] Creating processing log...
[OK] Log created: C:\...\AI_Employee_Vault\Logs\social_summary_20260304.md

============================================================
Processing Summary
============================================================
Total Files: 2
Successful: 2/2
Sales Leads: 1
Drafts Created: 2

[INFO] Log path: C:\...\AI_Employee_Vault\Logs\social_summary_20260304.md
[INFO] Check Plans/ for draft responses
[INFO] Check Pending_Approval/ for items awaiting approval
============================================================
```

## Integration Points

| Component | Integration |
|-----------|-------------|
| **Facebook/Instagram Watcher** | Provides input files from social platforms |
| **HITL Approval Handler** | Reviews and approves drafts before sending |
| **Cross Domain Integrator** | Routes social messages to this skill |
| **Vault Processor** | Processes completed social interactions |

## Gold Tier Benefits

1. **Unified Social Management**: Handle Facebook + Instagram in one workflow
2. **Smart Response Drafting**: Contextual responses based on message intent
3. **Sales Prioritization**: Automatic detection and prioritization of sales leads
4. **Audit Trail**: Complete logging of all social media interactions
5. **HITL Protection**: All responses require human approval before sending

## Response Templates

### Sales Inquiry
- Requests requirements, timeline, budget
- Professional tone with clear call-to-action
- Includes contact information placeholders

### Project Collaboration
- Focuses on scope and deliverables
- Suggests follow-up call
- Collaborative tone

### General Inquiry
- Acknowledges message
- Requests more details
- Sets response time expectation

## Troubleshooting

### No files processed
- Ensure Facebook/Instagram watcher has created files in `Needs_Action/`
- Check file has `Type: Facebook Message` or `Type: Instagram Message` in frontmatter

### Incorrect platform detection
- Verify `Platform:` field in YAML frontmatter
- Check filename contains `facebook` or `instagram`

### Drafts not created
- Verify `Plans/` folder exists and is writable
- Check for Python errors in console output

## File Structure

```
.qwen/skills/SocialSummaryGenerator/
├── SKILL.md                        # This documentation
└── social_summary_generator.py     # Main skill script

AI_Employee_Vault/
├── Needs_Action/                   # Input from watchers
│   ├── 20260304_103000_facebook_*.md
│   └── 20260304_104500_instagram_*.md
├── Plans/                          # Draft responses
│   ├── facebook_draft_*.md
│   └── instagram_draft_*.md
├── Pending_Approval/               # Awaiting HITL
│   └── approval_facebook_draft_*.md
└── Logs/
    └── social_summary_*.md         # Processing logs
```

---

*Gold Tier Skill - Social Media Management*
