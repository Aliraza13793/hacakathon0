# VaultProcessor

Reads files from Needs_Action, makes simple plan, moves to Done, updates Dashboard.

## Functions

### list_needs_action_files
List all `.md` files in the `Needs_Action` folder.

### read_file_content
Read the full content of a specified file from `Needs_Action`.

### create_plan_file
Create a new file in the `Plans` folder with the format:
```markdown
---
from: [original file name]
status: planned
---

## Simple Plan
- Summary: [one line summary]
- Done – move file to Done
```

### move_file_to_done
Move a file from `Needs_Action` to `Done` folder.

### update_dashboard
Append a line to `Dashboard.md`:
`- Processed: [original file name] on [today's date]`

---

## Sample Prompt

```
Process all files in Needs_Action folder using VaultProcessor:
1. List all .md files in Needs_Action
2. For each file:
   - Read its content
   - Create a one-line summary
   - Create plan_[filename].md in Plans folder
   - Move original file to Done
   - Add entry to Dashboard.md
```

## Code Structure (Python Example)

```python
import os
import shutil
from datetime import datetime

VAULT_PATH = "C:/Users/alira/Desktop/hacakathon/Personal AI-Emp/AI_Employee_Vault"

def list_needs_action_files():
    folder = os.path.join(VAULT_PATH, "Needs_Action")
    return [f for f in os.listdir(folder) if f.endswith('.md')]

def read_file_content(filename):
    path = os.path.join(VAULT_PATH, "Needs_Action", filename)
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def create_plan_file(original_name, summary):
    os.makedirs(os.path.join(VAULT_PATH, "Plans"), exist_ok=True)
    plan_name = f"plan_{original_name}"
    path = os.path.join(VAULT_PATH, "Plans", plan_name)
    content = f"""---
from: {original_name}
status: planned
---

## Simple Plan
- Summary: {summary}
- Done – move file to Done
"""
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

def move_file_to_done(filename):
    src = os.path.join(VAULT_PATH, "Needs_Action", filename)
    dst = os.path.join(VAULT_PATH, "Done", filename)
    shutil.move(src, dst)

def update_dashboard(filename):
    dashboard = os.path.join(VAULT_PATH, "Dashboard.md")
    today = datetime.now().strftime("%B %d, %Y")
    with open(dashboard, 'a', encoding='utf-8') as f:
        f.write(f"- Processed: {filename} on {today}\n")

def process_all():
    files = list_needs_action_files()
    for f in files:
        content = read_file_content(f)
        summary = generate_summary(content)  # Your summary logic here
        create_plan_file(f, summary)
        move_file_to_done(f)
        update_dashboard(f)
```
