import time
from pathlib import Path
import shutil

# Change this to your real folder path
vault = Path("AI_Employee_Vault")   # example: Path("C:/Users/Ali/AI_Employee_Vault")

inbox = vault / "Inbox"
needs = vault / "Needs_Action"

print("Watcher is running...")

while True:
    for file in list(inbox.glob("*.md")):
        dest = needs / file.name
        shutil.move(str(file), str(dest))
        print(f"Moved: {file.name} to Needs_Action")
    time.sleep(10)   # check every 10 seconds
