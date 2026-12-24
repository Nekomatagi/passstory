"""Button checklist for PassStory. Run: python test/ui_test.py"""
import pathlib, re, sys
from playwright.sync_api import sync_playwright
UI = pathlib.Path(__file__).parent.parent / "ui" / "index.html"
SHOTS = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
results = []
def check(name, ok): results.append(ok); print(("PASS " if ok else "FAIL ") + name)

with sync_playwright() as p:
    b = p.chromium.launch(channel=None)
    ctx = b.new_context(viewport={"width": 560, "height": 900}, permissions=["clipboard-read", "clipboard-write"])
    pg = ctx.new_page(); errs = []; reqs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
    pg.on("request", lambda r: reqs.append(r.url))
    pg.goto(UI.as_uri())
    text = lambda: " ".join(pg.locator(".words").all_inner_texts())
    clip = lambda: pg.evaluate("navigator.clipboard.readText()")
    def blinks(sel):
        pg.click(sel); on = pg.locator(sel).evaluate("e=>e.classList.contains('busy')")
        pg.wait_for_function("s=>!document.querySelector(s).classList.contains('busy')", arg=sel); return on

    w = text().split()
    check("starts with 24 words, 6 letters or fewer", len(w) == 24 and max(map(len, w)) <= 6)
    if SHOTS: pg.screenshot(path=SHOTS / "main.png", full_page=True)
    check("Copy all words: blinks", blinks("#copy"))
    check("Copy all words: exact text on clipboard", clip() == text())
    check("Copy all words: says Copied", "Copied" in pg.inner_text("#copy") and "Copied" in pg.inner_text("#say"))
    if SHOTS: pg.screenshot(path=SHOTS / "copied.png")
    old = text()
    check("New stories: blinks", blinks("#new")); check("New stories: words change", text() != old and len(text().split()) == 24)
    check("Use 18 words: blinks", blinks("#size")); check("Use 18 words: 18 words", len(text().split()) == 18)
    check("Use 24 words: blinks", blinks("#size")); check("Use 24 words: 24 words", len(text().split()) == 24)
    check("Test my memory: blinks", blinks("#test"))
    check("Test my memory: all stories covered", pg.locator(".covered").count() == 4)
    pg.click(".story >> nth=0"); check("Story: press shows it", pg.locator(".covered").count() == 3)
    if SHOTS: pg.screenshot(path=SHOTS / "test.png", full_page=True)
    pg.click(".story >> nth=0"); check("Story: press again covers it", pg.locator(".covered").count() == 4)
    check("Show the words: blinks", blinks("#test")); check("Show the words: nothing covered", pg.locator(".covered").count() == 0)
    check("Copy command: blinks", blinks("#cmd"))
    check("Copy command: starts with the usual key name", clip() == 'ssh-keygen -p -f "$HOME\\.ssh\\id_ed25519"')
    pg.fill("#key", "  my-server.key "); blinks("#cmd")
    check("Copy command: uses the typed name", clip() == 'ssh-keygen -p -f "$HOME\\.ssh\\my-server.key"')
    for bad in ("", "id_ed25519.pub", 'x"; calc', "$(calc)", "a`b", "..\\x", "-p", "a/b"):
        pg.evaluate("navigator.clipboard.writeText('old')"); pg.fill("#key", bad); blinks("#cmd")
        check(f"Copy command: refuses {bad!r}", clip() == "old" and pg.locator("#say.bad").count() == 1)
    pg.evaluate("navigator.clipboard.writeText('old')"); pg.fill("#key", "work"); pg.press("#key", "Enter"); pg.wait_for_timeout(600)
    check("Key name: Enter copies the command", clip().endswith('\\work"'))
    pg.evaluate("() => { navigator.clipboard.writeText = () => Promise.reject(1) }"); pg.wait_for_timeout(1900); pg.click("#copy"); pg.wait_for_timeout(500)
    check("Copy failure: tells you", "did not work" in pg.inner_text("#say") and "✓" not in pg.inner_text("#copy"))
    n = pg.evaluate("""()=>{const o=[];for(const l of LISTS){const w=l.map(x=>split(x).word);o.push([w.length,new Set(w).size,Math.max(...w.map(x=>x.length)),l.slice().every(x=>split(x).word.length>1)])}return o}""")
    check("word lists: 8/32 unique words each", [x[:2] for x in n] == [[8, 8]] + [[32, 32]] * 5 and max(x[2] for x in n) <= 6)
    counts = pg.evaluate("()=>{const c={};for(let i=0;i<32000;i++){const w=pick(ANIMAL).word;c[w]=(c[w]||0)+1}return Object.values(c)}")
    check("random pick is even", len(counts) == 32 and min(counts) > 850 and max(counts) < 1150)
    check("widest row fits", pg.evaluate("""()=>{stories=stories.map(()=>[split(NUM[7]),split('hungry'),split(ANIMAL[31]),split('throw'),split('yellow'),split(THING[14])]);draw();return document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll('.scene')].every(e=>e.scrollWidth<=e.clientWidth)}"""))
    pg.set_viewport_size({"width": 400, "height": 800})
    check("small window: no sideways scroll", pg.evaluate("document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll('.scene')].every(e=>e.scrollWidth<=e.clientWidth)"))
    if SHOTS: pg.screenshot(path=SHOTS / "narrow.png")
    check("no network requests", all(u.startswith("file:") for u in reqs)); check("no errors", not errs)
    if errs: print(errs)
    b.close()
print(f"{sum(results)}/{len(results)} passed"); sys.exit(not all(results))
