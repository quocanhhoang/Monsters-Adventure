import os
import subprocess
import sys
import threading
import time
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer


PROJECT_ROOT = Path(__file__).resolve().parent.parent
WATCHED_EXTENSIONS = {".py", ".txt"}
IGNORED_DIRECTORIES = {".git", ".venv", "venv", "__pycache__", ".vscode", "changename.py", "system"} 
RELOAD_DELAY_SECONDS = 0.35


class SingleInstance:
    def __init__(self, path):
        self.path = path
        self.handle = None

    def acquire(self):
        if os.name != "nt":
            return True

        import msvcrt

        self.handle = open(self.path, "a+")
        try:
            msvcrt.locking(self.handle.fileno(), msvcrt.LK_NBLCK, 1)
            return True
        except OSError:
            self.handle.close()
            self.handle = None
            return False

    def release(self):
        if self.handle is not None:
            import msvcrt

            self.handle.seek(0)
            msvcrt.locking(self.handle.fileno(), msvcrt.LK_UNLCK, 1)
            self.handle.close()
            self.handle = None


class ReloadHandler(FileSystemEventHandler):
    def __init__(self, script):
        self.script = script
        self.process = None
        self.last_reload = 0.0
        self.reload_lock = threading.Lock()
        self.run_script()

    def run_script(self):
        with self.reload_lock:
            if self.process and self.process.poll() is None:
                self.process.terminate()
                try:
                    self.process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    self.process.kill()
                    self.process.wait()

            print(f"Running {self.script} ...")
            child_environment = os.environ.copy()
            child_environment["ADVENTURE_RELOAD_CHILD"] = "1"
            self.process = subprocess.Popen(
                [sys.executable, str(self.script)],
                cwd=PROJECT_ROOT,
                env=child_environment,
            )

    def should_reload(self, path):
        file_path = Path(path)
        return (
            file_path.suffix.lower() in WATCHED_EXTENSIONS
            and not any(part in IGNORED_DIRECTORIES for part in file_path.parts)
        )

    def on_modified(self, event):
        if event.is_directory or not self.should_reload(event.src_path):
            return

        now = time.monotonic()
        if now - self.last_reload < RELOAD_DELAY_SECONDS:
            return

        self.last_reload = now
        print(f"File changed: {event.src_path}, reloading...")
        self.run_script()

    def stop_script(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()


def auto_reload():
    script_to_run = PROJECT_ROOT / "main.py"
    instance = SingleInstance(PROJECT_ROOT / ".auto_reload.lock")
    if not instance.acquire():
        print("auto_reload is already running.")
        return

    handler = ReloadHandler(script_to_run)
    observer = Observer()
    observer.schedule(handler, str(PROJECT_ROOT), recursive=True)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    finally:
        observer.join()
        handler.stop_script()
        instance.release()


if __name__ == "__main__":
    auto_reload()