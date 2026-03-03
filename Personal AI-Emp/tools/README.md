# Ralph Loop Runner

Claude Reasoning Loop using Ralph Wiggum Pattern for Silver Tier task processing.

## Quick Start

```bash
# Process all files in Needs_Action with max 3 iterations
py tools/ralph_loop_runner.py "Process Needs_Action" --max-iterations 3

# Process with custom prompt and 5 iterations
py tools/ralph_loop_runner.py "Process all files in /Needs_Action, analyze with Task Analyzer" --max-iterations 5

# Quiet mode (minimal output)
py tools/ralph_loop_runner.py "Process Needs_Action" -q

# Resume from previous state
py tools/ralph_loop_runner.py "Continue processing" --resume
```

## How to Test

### Step 1: Drop a test file in Needs_Action

Create a file like `AI_Employee_Vault/Needs_Action/test_lead.md`:

```markdown
---
Type: Sales Lead
From: John Doe
Subject: Project inquiry
Priority: high
---

# Sales Lead

We need your **sales** consulting for our new **client** **project**.

Contact: john@example.com
```

### Step 2: Run the loop

```bash
py tools/ralph_loop_runner.py "Process Needs_Action" --max-iterations 3
```

### Step 3: Verify results

Check these locations:

| Location | Expected Result |
|----------|-----------------|
| `AI_Employee_Vault/Done/` | Processed files moved here |
| `AI_Employee_Vault/Plans/` | Generated plan files |
| `AI_Employee_Vault/Pending_Approval/` | Files awaiting HITL review |
| `AI_Employee_Vault/Logs/loop_state.json` | Loop execution state |
| `AI_Employee_Vault/Dashboard.md` | Updated processing log |

## Loop Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    Ralph Wiggum Loop                        │
├─────────────────────────────────────────────────────────────┤
│  1. Scan Needs_Action folder for .md files                  │
│  2. For each file:                                          │
│     a. Analyze with Task Analyzer                           │
│     b. Determine task type (sales_lead, urgent, etc.)       │
│     c. Generate detailed action plan                        │
│  3. Execute plan steps sequentially                         │
│  4. On TASK_COMPLETE marker:                                │
│     - Mark task as completed                                │
│     - Move file to Done                                     │
│  5. Repeat until:                                           │
│     - All tasks complete OR                                 │
│     - Max iterations reached                                │
└─────────────────────────────────────────────────────────────┘
```

## Task Types

| Type | Keywords | Action Plan |
|------|----------|-------------|
| `sales_lead` | sales, client, project | Extract → Draft post → Save → HITL |
| `urgent_action` | urgent, invoice, payment | Review → Plan → Execute → Document |
| `communication` | email, message, whatsapp | Review → Draft → Save → Done |
| `social_media` | post, linkedin, social | Review → Check guidelines → Finalize |
| `general` | (default) | Review → Plan → Execute |

## Completion Promise

Tasks use `TASK_COMPLETE` marker to signal completion:

```python
plan = [
    "Step 1: Extract information",
    "Step 2: Create draft",
    "Step 3: Save to Plans",
    "TASK_COMPLETE"  # ← Completion promise
]
```

When the loop encounters this marker, it:
1. Marks task status as `completed`
2. Records completion timestamp
3. Moves source file to `Done` folder
4. Updates Dashboard.md

## State Management

Loop state is saved to `Logs/loop_state.json` after each task:

```json
{
  "iteration": 2,
  "max_iterations": 10,
  "tasks": [...],
  "completed_count": 5,
  "failed_count": 0,
  "status": "in_progress",
  "started_at": "2026-02-24T10:00:00",
  "last_updated": "2026-02-24T10:05:00"
}
```

Use `--resume` flag to continue from saved state.

## Multi-Step Task Example

**Sales Lead → Draft Post → HITL**

```
Input: Needs_Action/sales_lead.md
       (contains: "client project sales")

Iteration 1:
  → Analyze: type=sales_lead, priority=high
  → Plan: ["Extract lead info", "Draft LinkedIn post", 
           "Save to Plans", "Move to Pending_Approval", 
           "TASK_COMPLETE"]
  → Execute step 1: Extract info ✓
  → Execute step 2: Draft post ✓

Iteration 2:
  → Execute step 3: Save to Plans ✓
  → Execute step 4: Move to Pending_Approval ✓
  → Execute step 5: TASK_COMPLETE ✓
  → Move to Done ✓

Output: Plans/linkedin_post_20260224_100000.md
        Pending_Approval/sales_lead.md (HITL)
        Done/sales_lead.md
```

## Arguments

| Argument | Short | Default | Description |
|----------|-------|---------|-------------|
| `prompt` | - | (required) | Task prompt to process |
| `--max-iterations` | `-m` | 10 | Maximum loop iterations |
| `--quiet` | `-q` | false | Suppress verbose output |
| `--resume` | `-r` | false | Resume from saved state |

## Logs

All operations are logged with timestamps:

```
[2026-02-24 10:00:00] [INFO] Ralph Wiggum Loop - Starting
[2026-02-24 10:00:00] [INFO] Prompt: Process Needs_Action
[2026-02-24 10:00:00] [INFO] Found 3 file(s) in Needs_Action
[2026-02-24 10:00:01] [INFO] Analyzing: sales_lead.md
[2026-02-24 10:00:01] [INFO] Created task: task_1 (type: sales_lead)
[2026-02-24 10:00:02] [INFO] Executing: Extract lead info
[2026-02-24 10:00:03] [INFO] ✓ TASK_COMPLETE: sales_lead
```
