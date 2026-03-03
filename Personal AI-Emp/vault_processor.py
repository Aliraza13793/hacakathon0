import os
import shutil
from datetime import datetime
from pathlib import Path

# Vault path configuration
VAULT_PATH = Path(r"C:\Users\alira\Desktop\hacakathon\Personal AI-Emp\AI_Employee_Vault")
NEEDS_ACTION_PATH = VAULT_PATH / "Needs_Action"
DONE_PATH = VAULT_PATH / "Done"
PLANS_PATH = VAULT_PATH / "Plans"
DASHBOARD_PATH = VAULT_PATH / "Dashboard.md"


def list_needs_action_files():
    """List all .md files in the Needs_Action folder."""
    return [f.name for f in NEEDS_ACTION_PATH.glob("*.md")]


def read_file_content(filename):
    """Read the full content of a file from Needs_Action."""
    file_path = NEEDS_ACTION_PATH / filename
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def create_one_line_summary(content):
    """Create a one-line summary of the file content."""
    # Extract first non-empty line or title as summary
    lines = [line.strip() for line in content.split('\n') if line.strip()]
    if lines:
        # Remove markdown heading markers if present
        summary = lines[0].lstrip('#').strip()
        # Truncate if too long (max 150 chars)
        if len(summary) > 150:
            summary = summary[:147] + "..."
        return summary
    return "No content to summarize."


def ensure_plans_folder():
    """Create Plans folder if it doesn't exist."""
    PLANS_PATH.mkdir(parents=True, exist_ok=True)


def create_plan_file(original_filename, summary):
    """Create a plan file in the Plans folder."""
    plan_filename = f"plan_{original_filename}"
    plan_path = PLANS_PATH / plan_filename
    
    content = f"""---
from: {original_filename}
status: planned
---

## Simple Plan
- Summary: {summary}
- Done – move file to Done
"""
    with open(plan_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return plan_path


def move_file_to_done(filename):
    """Move a file from Needs_Action to Done folder."""
    src = NEEDS_ACTION_PATH / filename
    dst = DONE_PATH / filename
    shutil.move(str(src), str(dst))
    return dst


def update_dashboard(filename):
    """Add an entry to Dashboard.md."""
    today = datetime.now().strftime("%B %d, %Y")
    entry = f"- Processed: {filename} on {today}\n"
    
    with open(DASHBOARD_PATH, 'a', encoding='utf-8') as f:
        f.write(entry)
    
    return entry.strip()


def process_file(filename):
    """Process a single file through the complete 6-step workflow."""
    print(f"\n{'='*50}")
    print(f"Processing: {filename}")
    print('='*50)
    
    # Step 1: Read the file
    print("Step 1: Reading file...")
    content = read_file_content(filename)
    print(f"  [OK] File read ({len(content)} characters)")
    
    # Step 2: Make a one-line summary
    print("Step 2: Creating summary...")
    summary = create_one_line_summary(content)
    print(f"  [OK] Summary: {summary}")
    
    # Step 3: Ensure Plans folder exists
    print("Step 3: Checking Plans folder...")
    ensure_plans_folder()
    print("  [OK] Plans folder ready")
    
    # Step 4: Create plan file
    print("Step 4: Creating plan file...")
    plan_path = create_plan_file(filename, summary)
    print(f"  [OK] Created: {plan_path.name}")
    
    # Step 5: Move original file to Done
    print("Step 5: Moving file to Done...")
    dst_path = move_file_to_done(filename)
    print(f"  [OK] Moved to: {dst_path}")
    
    # Step 6: Update Dashboard
    print("Step 6: Updating Dashboard...")
    entry = update_dashboard(filename)
    print(f"  [OK] Added: {entry}")
    
    print('='*50)
    print(f"[OK] Complete: {filename} processed successfully!")
    print('='*50)


def process_all():
    """Process all .md files in Needs_Action folder."""
    files = list_needs_action_files()
    
    if not files:
        print("No files to process in Needs_Action folder.")
        return 0
    
    print(f"Found {len(files)} file(s) to process: {files}")
    
    for filename in files:
        try:
            process_file(filename)
        except Exception as e:
            print(f"[ERROR] Error processing {filename}: {e}")
    
    return len(files)


if __name__ == "__main__":
    print("="*50)
    print("VAULT PROCESSOR - Bronze Tier Workflow")
    print("="*50)
    print(f"Vault Path: {VAULT_PATH}")
    print(f"Needs_Action: {NEEDS_ACTION_PATH}")
    print(f"Done: {DONE_PATH}")
    print(f"Plans: {PLANS_PATH}")
    print(f"Dashboard: {DASHBOARD_PATH}")
    print("="*50)
    
    count = process_all()
    
    print(f"\n[OK] Processing complete. {count} file(s) processed.")
