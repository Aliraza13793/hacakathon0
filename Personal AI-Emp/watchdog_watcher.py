import time
from pathlib import Path
import shutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Change this to your real folder path
vault = Path(r"C:\Users\alira\Desktop\hacakathon\Personal AI-Emp\AI_Employee_Vault")

inbox = vault / "Inbox"
needs = vault / "Needs_Action"

class InboxHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        if event.src_path.endswith(".md"):
            file = Path(event.src_path)
            if file.parent == inbox:
                dest = needs / file.name
                shutil.move(str(file), str(dest))
                print(f"Moved: {file.name} to Needs_Action")

print("Watcher is running...")
print(f"Monitoring: {inbox}")

observer = Observer()
observer.schedule(InboxHandler(), str(inbox), recursive=False)
observer.start()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    observer.stop()
    print("Watcher stopped.")
observer.join()
