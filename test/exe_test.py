"""Opens the real PassStory.exe on Windows and checks copy and auto-clear.
Run: python test/exe_test.py path/to/PassStory.exe [screenshot.png]"""
import os, subprocess, sys, time
from playwright.sync_api import sync_playwright

exe = os.path.abspath(sys.argv[1])
env = dict(os.environ, WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS="--remote-debugging-port=9333")
results = []
def check(name, ok): results.append(ok); print(("PASS " if ok else "FAIL ") + name, flush=True)
def clip():
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"], capture_output=True, text=True)
    return r.stdout.strip()

app = subprocess.Popen([exe], env=env, cwd=os.path.dirname(exe))
try:
    with sync_playwright() as p:
        for _ in range(30):
            try: b = p.chromium.connect_over_cdp("http://127.0.0.1:9333"); break
            except Exception: time.sleep(1)
        else: raise SystemExit("PassStory.exe did not open a window")
        pg = b.contexts[0].pages[0]
        pg.wait_for_selector(".story")
        check("exe opens on its own, from an empty folder", app.poll() is None)
        words = " ".join(pg.locator(".words").all_inner_texts())
        check("shows 24 words", len(words.split()) == 24)
        pg.click("#copy"); time.sleep(1)
        check("copy puts the exact words on the clipboard", clip() == words)
        if len(sys.argv) > 2: pg.screenshot(path=sys.argv[2])
        time.sleep(63)
        check("clipboard is cleared after 60 seconds", clip() == "")
        pg.click('[data-key="oracle-watch"]'); time.sleep(1)
        check("copy command works", clip() == 'ssh-keygen -p -f "$HOME\\.ssh\\oracle-watch"')
finally:
    app.kill()
print(f"{sum(results)}/{len(results)} passed"); sys.exit(not (results and all(results)))
