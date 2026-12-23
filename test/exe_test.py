"""Opens the real PassStory.exe on Windows, presses its buttons and checks the clipboard.
Needs: pip install pywinauto pillow
Run:   python test/exe_test.py path/to/PassStory.exe [screenshot.png]

It uses Windows UI Automation, not a WebView2 debug port: WebView2 ignores
WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS when the app runs as administrator, as it does on GitHub."""
import os, pathlib, re, subprocess, sys, time
from PIL import ImageGrab
from pywinauto import Application, Desktop

exe = os.path.abspath(sys.argv[1])
shot = sys.argv[2] if len(sys.argv) > 2 else None
html = (pathlib.Path(__file__).parent.parent / "ui" / "index.html").read_text(encoding="utf-8")
known = set(re.findall(r"[a-z]+", " ".join(re.findall(r'= words\("([^"]+)"\)', html))))
results = []

def check(name, ok):
    results.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name, flush=True)

def clip():
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"], capture_output=True, text=True)
    return r.stdout.strip()

def is_phrase(text):
    w = text.split(" ")
    return len(w) == 24 and all(x in known and len(x) <= 6 for x in w)

proc = subprocess.Popen([exe], cwd=os.path.dirname(exe))
try:
    app = Application(backend="uia").connect(process=proc.pid, timeout=40)
    win = app.window(title="PassStory")
    win.wait("visible", timeout=40)

    def press(name, index=0):
        b = win.child_window(title=name, control_type="Button", found_index=index)
        b.wait("exists", timeout=40)
        b.wrapper_object().invoke()
        time.sleep(1)

    check("exe opens its window, alone in an empty folder", proc.poll() is None)
    press("Copy all words")
    first = clip()
    check("Copy all words: 24 words from the list on the clipboard", is_phrase(first))
    if shot: ImageGrab.grab().save(shot)
    time.sleep(63)
    check("clipboard is cleared after 60 seconds", clip() == "")

    press("New stories")
    press("Copy all words")
    second = clip()
    check("New stories: different words", is_phrase(second) and second != first)
    press("Copy command")
    check("Copy command: exact command", clip() == 'ssh-keygen -p -f "$HOME\\.ssh\\oracle-watch"')

    time.sleep(2)
    press("Copy all words")
    check("words are on the clipboard before closing", clip() == second)
    win.close()
    proc.wait(timeout=15)
    check("closing the app clears the words", clip() == "")
except Exception as e:
    check(f"test ran to the end ({type(e).__name__}: {e})", False)
    print("app exit code:", proc.poll())
    print("open windows:", [w.window_text() for w in Desktop(backend="uia").windows()])
    if shot: ImageGrab.grab().save(shot)
finally:
    if proc.poll() is None: proc.kill()
print(f"{sum(results)}/{len(results)} passed"); sys.exit(not all(results))
