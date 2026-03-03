# Cross Domain Integrator - Gold Tier Skill

## Overview

Integrates personal (Gmail, WhatsApp) and business (LinkedIn, Twitter, Facebook) communication channels in one unified flow.

## Features

- **Unified Scanning**: Scans `/Needs_Action` for all pending items
- **Smart Classification**: Classifies items as personal or business using keyword and source analysis
- **Intelligent Routing**:
  - Personal items → HITL Approval Handler
  - Business items → Auto LinkedIn Poster
- **Unified Logging**: Creates consolidated summary in `/Logs/cross_domain_[date].md`

## Classification Logic

### Personal Domain
- **Sources**: Gmail, WhatsApp, Email, Messages
- **Keywords**: `email`, `message`, `whatsapp`, `gmail`, `personal`, `family`, `friend`
- **Routing**: → Pending_Approval (HITL review)

### Business Domain
- **Sources**: LinkedIn, Twitter, Facebook, Leads, Inquiries
- **Keywords**: `sales`, `client`, `project`, `business`, `invoice`, `payment`, `linkedin`, `lead`, `opportunity`
- **Routing**: → Auto LinkedIn Poster (draft post) + Pending_Approval

## Usage

### As Qwen Skill
```
@Cross Domain Integrator process Needs_Action
```

### Direct Execution
```bash
cd "C:\Users\alira\Desktop\hacakathon\Personal AI-Emp"
py .qwen/skills/CrossDomainIntegrator/cross_domain_integrator.py
```

## Workflow

```
┌─────────────────┐
│  Needs_Action   │
│   (Scan All)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Classify      │
│  Personal/Biz   │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌─────────┐ ┌──────────────┐
│Personal │ │   Business   │
│  Gmail  │ │  LinkedIn    │
│ WhatsApp│ │  Twitter     │
│         │ │  Facebook    │
└────┬────┘ └─────┬────────┘
     │            │
     ▼            ▼
┌─────────┐ ┌─────────────────┐
│   HITL  │ │ Auto LinkedIn   │
│ Approval│ │ Poster + HITL   │
└────┬────┘ └─────┬───────────┘
     │            │
     └──────┬─────┘
            │
            ▼
┌─────────────────────────┐
│  Unified Summary Log    │
│  /Logs/cross_domain_    │
│  [date].md              │
└─────────────────────────┘
```

## Output Files

### Personal Items → Pending_Approval
Files moved with metadata:
```yaml
HITL_Required: true
Category: personal
Route: HITL_Approval
```

### Business Items → Plans + Pending_Approval
- **Plan File**: `Plans/linkedin_post_[timestamp]_[original].md`
- **Original**: Moved to Pending_Approval with metadata:
```yaml
LinkedIn_Plan: [plan_filename]
Category: business
Route: Auto_LinkedIn_Poster
```

### Unified Log → Logs/cross_domain_[date].md
```markdown
# Cross Domain Integration Summary

**Generated:** 2026-03-04 10:30:00
**Total Items Processed:** 5
**Personal Items:** 2
**Business Items:** 3

---

## Personal Domain (Gmail, WhatsApp)

### 20260304_102500_urgent_meeting.md
- **Source:** Gmail
- **Confidence:** 85%
- **Status:** ✅ Routed to HITL
- **Reasons:** Personal keywords matched: 3, Source type: Email

---

## Business Domain (LinkedIn, Twitter, Facebook)

### 20260304_103000_project_inquiry.md
- **Source:** LinkedIn
- **Confidence:** 92%
- **Status:** ✅ Routed to Auto LinkedIn Poster (Plan: linkedin_post_20260304_103000_...)
- **Reasons:** Business keywords matched: 4, Source type: LinkedIn
```

## Example Session

```
@Cross Domain Integrator process Needs_Action

============================================================
Cross Domain Integrator - Gold Tier
============================================================

📥 Scanning Needs_Action folder...
Found 4 item(s) to process

📄 Processing: 20260304_083000_urgent_family.md
   → Category: Personal (confidence: 87%)
   → Routing: Personal → HITL Approval
   ✅ Success: routed_to_hitl

📄 Processing: 20260304_091500_sales_lead.md
   → Category: Business (confidence: 94%)
   → Routing: Business → Auto LinkedIn Poster
   ✅ Success: routed_to_linkedin
   📄 Plan created: Plans/linkedin_post_20260304_091500_...

📄 Processing: 20260304_094500_whatsapp_client.md
   → Category: Personal (confidence: 72%)
   → Routing: Personal → HITL Approval
   ✅ Success: routed_to_hitl

📄 Processing: 20260304_100000_project_proposal.md
   → Category: Business (confidence: 91%)
   → Routing: Business → Auto LinkedIn Poster
   ✅ Success: routed_to_linkedin
   📄 Plan created: Plans/linkedin_post_20260304_100000_...

📝 Creating unified summary log...
✅ Log created: C:\...\AI_Employee_Vault\Logs\cross_domain_20260304.md

============================================================
📊 Processing Summary
============================================================
Total Items: 4
Personal (→ HITL): 2
Business (→ LinkedIn): 2
Successful: 4/4

💡 Log path: C:\...\AI_Employee_Vault\Logs\cross_domain_20260304.md
============================================================
```

## Integration Points

| Skill | Integration |
|-------|-------------|
| **HITL Approval Handler** | Personal items routed to Pending_Approval for human review |
| **Auto LinkedIn Poster** | Business items trigger LinkedIn post draft generation |
| **Vault Processor** | Can process routed items after approval |
| **Task Analyzer** | Classification logic uses keyword analysis |

## Gold Tier Benefits

1. **Unified Workflow**: Single command processes all communication channels
2. **Cross-Domain Visibility**: One log shows both personal and business activity
3. **Smart Routing**: Automatic classification reduces manual sorting
4. **Audit Trail**: Complete tracking of all routing decisions
5. **Extensible**: Easy to add new channels (Twitter, Facebook) via keyword/source config

## Troubleshooting

### No items processed
- Check that files exist in `AI_Employee_Vault/Needs_Action/`
- Ensure files have `.md` extension

### Misclassification
- Review classification keywords in script
- Check YAML frontmatter `Type:` field
- Adjust PERSONAL_KEYWORDS/BUSINESS_KEYWORDS arrays

### Routing failures
- Verify Pending_Approval and Plans folders exist
- Check file permissions
- Review error messages in console output

## File Structure

```
.qwen/skills/CrossDomainIntegrator/
├── SKILL.md                      # This documentation
└── cross_domain_integrator.py    # Main skill script

AI_Employee_Vault/
├── Needs_Action/                 # Input folder (scanned)
├── Pending_Approval/             # Routed items (HITL)
├── Plans/                        # LinkedIn post drafts
└── Logs/
    └── cross_domain_YYYYMMDD.md  # Unified summary logs
```

---

*Gold Tier Skill - Cross Domain Integration*
