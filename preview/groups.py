import sys, winreg, shutil
from lumi import *
G = sys.argv[1]; L = Lumi(G); A = L.ask; F = L.feature
DL = HOME / "Downloads"; DOCS = HOME / "Documents"; PICS = HOME / "Pictures"
for d in (DL, DOCS, PICS): d.mkdir(exist_ok=True)
ICS = "https://calendar.google.com/calendar/ical/en.singapore%23holiday%40group.v.calendar.google.com/public/basic.ics"
bub = lambda rx: (lambda st: bool(re.search(rx, st.get("bubble", ""), re.I)))
pan = lambda rx: (lambda st: bool(re.search(rx, st.get("panel", ""), re.I)))
def clipfiles(*fs): ps("Set-Clipboard -Path " + ",".join(f"'{f}'" for f in fs)); time.sleep(0.4)
def cliptext(): return ps("Get-Clipboard -Raw")
def files(d): return sorted(str(p.relative_to(d)) for p in Path(d).rglob("*") if p.is_file())
def pdf(path, lines):
    from fpdf import FPDF
    p = FPDF(); p.add_page(); p.set_font("Helvetica", size=13)
    for l in lines: p.multi_cell(0, 9, l, new_x="LMARGIN", new_y="NEXT")
    p.output(str(path))
def titles(): return [t for _, t in windows() if t not in ("Lumi", "Program Manager")]
def video(name, fps=15):
    v = Video(name, fps); time.sleep(0.7); return v
def vol():
    from pycaw.pycaw import AudioUtilities
    try: return round(AudioUtilities.GetSpeakers().EndpointVolume.GetMasterVolumeLevelScalar() * 100)
    except Exception as x: return f"no sound device on this PC ({type(x).__name__})"
def dark():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as q: return "dark" if winreg.QueryValueEx(q, "AppsUseLightTheme")[0] == 0 else "light"
    except OSError: return "light (default)"
def edge(url, rx):
    subprocess.Popen(["cmd", "/c", "start", "msedge", "--no-first-run", "--new-window", url]); h = wait_win(rx, 30); time.sleep(3); front(h); return h
def samples():
    pdf(DOCS / "tenancy agreement 2026.pdf", ["TENANCY AGREEMENT (sample)", "Landlord: Tan Wei. Tenant: Sample Person.", "Monthly rent: S$2,150, due on the 1st of each month.", "Security deposit: S$4,300, refundable within 14 days of the end of the lease.", "The lease ends on 30 June 2027. Either side must give two months notice.", "Pets are not allowed without written permission."])
    pdf(DOCS / "phone bill november.pdf", ["StarLink Mobile (sample bill)", "Bill for November 2026", "Plan charge S$38.00", "Roaming S$6.40", "Total due S$44.40 by 12 December 2026"])
    pdf(DOCS / "biology notes.pdf", ["Biology notes (sample)", "Photosynthesis turns light, water and carbon dioxide into glucose and oxygen."])
def junkdownloads():
    old = time.time() - 40 * 86400
    for n, b in {"holiday photo.jpg": 90_000, "beach.png": 60_000, "budget 2026.xlsx": 9_000, "old invoice.pdf": 20_000, "song demo.mp3": 70_000, "project.zip": 50_000, "notes.txt": 900, "clip.mp4": 200_000}.items():
        p = DL / n; p.write_bytes(os.urandom(b)); os.utime(p, (old, old))
def calendar_connect(r=None):
    L.say("connections"); L.until(pan("Calendar"), 10); time.sleep(0.8)
    if r: r["shots"].append(shot(f"{G}-connections"))
    L.press("[data-conn='calendar:connect']"); L.until(lambda s: L.at("#lumi-cal-url"), 8); time.sleep(0.4)
    if r: r["shots"].append(shot(f"{G}-calendar-setup"))
    L.press("#lumi-cal-url"); time.sleep(0.3); typ(ICS); L.btn("^Connect$")
    return L.until(lambda s: "Calendar" in s.get("panel", "") and "Only real events" in s.get("panel", "") or re.search("couldn't|error|wrong", s.get("panel", "")), 40, r["states"] if r else None)

def fight(n):
    x = ("left", "right")[n % 2]
    down(x); time.sleep(0.45); keys("j", 0.06); time.sleep(0.12); keys("j", 0.06); up(x)
    if n % 3 == 0: keys("up", 0.1)
    keys("k", 0.5 if n % 4 == 0 else 0.08); time.sleep(0.15)
    if n % 6 == 5: keys(str(1 + (n // 6) % 7))
    if n % 8 == 7: keys("l", 0.1)

# =============================== first day, looks, games ===============================
def g_play():
    def intro(r):
        v = video("play-first-launch", 12); L.launch()
        try: L.onboard(r, skip=False)
        finally: r["video"] = v.stop()
    F("intro", "First launch: the arrival story, naming Lumi, first look", intro)
    def hub(tab):
        def go(r):
            L.js("()=>0"); b = L.at(".lumi"); move(b[0], b[1]); time.sleep(0.9)
            if tab == "today": r["shots"].append(shot("hover-buttons"))
            t = L.at(".tool-daily"); click(t[0], t[1]); L.until(lambda s: "hub" in s, 6); time.sleep(0.6)
            L.press(f".hub [data-tab={tab}]"); time.sleep(1.2); r["shots"].append(shot(f"hub-{tab}")); r["states"].append([0, L.state()])
            if tab == "today":
                if L.press(".hub [data-login]", wait=3): time.sleep(1); r["shots"].append(shot("hub-gift-claimed")); r["states"].append([1, L.state()])
            if tab == "shop":
                if L.press(".hub [data-t]", wait=3): time.sleep(1.2); r["shots"].append(shot("shop-try-on"))
                L.js("()=>document.querySelector('#shop-get')?.scrollIntoView()"); time.sleep(0.6); r["shots"].append(shot("shop-buy-sparks"))
                if L.press(".hub [data-pack]", wait=3): time.sleep(1.2); r["shots"].append(shot("shop-payment")); r["states"].append([2, L.state()])
            L.press(".hub .wd-x", wait=3); time.sleep(0.6)
        return go
    for t, n in (("today", "Daily: streak, login gift, quests"), ("shop", "Sparks shop, try-on and payments"), ("memories", "Memories album")): F(f"hub-{t}", n, hub(t))
    def dress(r):
        b = L.at(".lumi"); move(b[0], b[1]); time.sleep(0.9); t = L.at(".tool-dress"); click(t[0], t[1]); L.until(lambda s: "dress" in s, 6); time.sleep(1); r["shots"].append(shot("dress-up")); r["states"].append([0, L.state()])
        n = L.js("()=>document.querySelectorAll('.wardrobe:not(.hub) .wd-tabs button').length"); r["checks"]["tabs"] = n
        for i in range(n):
            q = L.js("i=>{const b=document.querySelectorAll('.wardrobe:not(.hub) .wd-tabs button')[i];const r=b.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}", i); d = L.js("()=>devicePixelRatio"); click(q[0]*d, q[1]*d); time.sleep(0.7)
            t = L.at(".wardrobe:not(.hub) .wd-tile:not(.locked)");
            if t: click(t[0], t[1]); time.sleep(0.9)
            r["shots"].append(shot(f"dress-tab{i+1}"))
        L.press(".wardrobe.show:not(.hub) .wd-x", wait=3)
    F("dress", "Dress up: skins, gear, colours", dress)
    A("rank", "Rank", "what's my rank", timeout=8)
    A("face", "Expressions", "look fierce", timeout=5, settle=0.4)
    def pet(r):
        b = L.at(".lumi")
        for i in range(26): move(b[0] + (-26 if i % 2 else 26), b[1] - 30); time.sleep(0.09)
        time.sleep(0.4); r["shots"].append(shot("head-pat")); r["checks"]["pets"] = L.js("()=>JSON.parse(localStorage['lumi.settings.v1']).stats.pets")
    F("pet", "Head pats", pet)
    def menu(r): L.press(".lumi", right=True); L.until(bub("drive"), 5, r["states"]); time.sleep(0.5); r["shots"].append(shot("right-click-menu"))
    F("menu", "Right-click Lumi menu", menu)
    def game(name, start, acts, secs):
        def go(r):
            front(notepad("A window for Lumi to play on.\n" * 12, "lumi playground"), (260, 330, 700, 330)); v = video(name)
            try:
                r["said"] = start; r["input"] = L.say(start); time.sleep(2.5); r["states"].append([0, L.state()]); t0 = time.time(); n = 0
                while time.time() - t0 < secs:
                    acts(n); n += 1
                    if n in (4, 12, 24, 40): r["shots"].append(shot(f"{name}-{n}")); r["states"].append([round(time.time() - t0), L.state()])
                r["states"].append(["before stop", L.state()]); keys("esc"); time.sleep(1.5)
                if "game" in L.state(): keys("ctrl+space")
                time.sleep(2.5); r["shots"].append(shot(f"{name}-end")); r["states"].append(["end", L.state()])
            finally: r["video"] = v.stop(); close("playground")
        return go
    def fly(n):
        x = ("left", "up", "right", "down")[n % 4]; down(x); time.sleep(0.5); keys("j", 0.06); keys("k", 0.1); up(x)
        if n % 8 == 7: keys("l", 0.1)
    F("hero", "Hero mode: you drive Lumi against Hollowlings", game("hero-mode", "let me drive", fight, 34))
    F("hero-smash", "You drive Lumi in Smash", game("hero-smash", "/drive", fly, 22))
    # Playtime / Smash are in the tray menu; use their own command events through the tray is not scriptable, so say the words
    def tray(ev, name, secs, trick):
        def go(r):
            front(notepad("Lumi's playground\n" * 12, "lumi playground"), (260, 330, 700, 330)); v = video(name)
            try:
                r["input"] = "tray menu command, sent as the same app event the tray item sends"
                L.js("e=>window.__TAURI_INTERNALS__.invoke('plugin:event|emit',{event:e,payload:null})", ev); time.sleep(2.5); r["states"].append([0, L.state()])
                for i in range(secs):
                    time.sleep(1)
                    if i in (3, 9, 15): r["shots"].append(shot(f"{name}-{i}"))
                    if trick and i % 5 == 4:
                        b = L.at(".lumi"); b and click(b[0], b[1])
                r["states"].append(["before stop", L.state()]); keys("ctrl+space"); time.sleep(3); r["shots"].append(shot(f"{name}-end")); r["states"].append(["end", L.state()])
            finally: r["video"] = v.stop(); close("playground")
        return go
    F("playtime", "Playtime on your windows", tray("lumi://playtime", "playtime", 18, True))
    F("smash", "Smash mode (pretend)", tray("lumi://smash", "smash", 20, False))

def g_skip():
    L.launch(); F("skip-intro", "Skip the intro", lambda r: L.onboard(r, skip=True))

def g_soak():
    """Does Lumi stay responsive when Smash and Playtime are stopped with the shortcut? No screen recording running."""
    L.launch(); L.onboard()
    def one(ev):
        def go(r):
            front(notepad("Lumi's playground\n" * 12, "lumi playground"), (260, 330, 700, 330))
            L.js("e=>window.__TAURI_INTERNALS__.invoke('plugin:event|emit',{event:e,payload:null})", ev); time.sleep(2.5); r["checks"]["started"] = "game" in L.state(); time.sleep(18)
            keys("ctrl+space"); t0 = time.time(); r["checks"]["stopped"] = bool(L.until(lambda s: "game" not in s, 12)); r["checks"]["secs to stop"] = round(time.time() - t0, 1); r["shots"].append(shot(r["id"])); close("playground"); time.sleep(5); L.say("what is 2+2"); r["checks"]["answers after"] = bool(L.until(bub("4"), 15, r["states"]))
        return go
    for n in range(1, 6): F(f"soak-smash-{n}", "Smash, then stop with the shortcut", one("lumi://smash"))
    for n in range(1, 4): F(f"soak-playtime-{n}", "Playtime, then stop with the shortcut", one("lumi://playtime"))

def g_play2():
    L.launch(); L.onboard()
    def hunt(r):
        old = time.time() - 9 * 86400; t = Path(os.environ["TEMP"])
        (t / "old-app-cache").mkdir(exist_ok=True)
        for i in range(3): p = t / "old-app-cache" / f"cache{i}.tmp"; p.write_bytes(os.urandom(6_000_000)); os.utime(p, (old, old))
        a = DL / "report final.pdf"; a.write_bytes(os.urandom(2_000_000)); b = DL / "report final (1).pdf"; b.write_bytes(a.read_bytes())
        for p in (a, b): os.utime(p, (old, old))
        v = video("bug-hunt")
        try:
            r["said"] = "bug hunt"; r["input"] = L.say("bug hunt"); L.until(lambda s: "panel" in s and not re.search("Looking|Scanning|Checking", s["panel"]), 25, r["states"]); time.sleep(1); r["shots"].append(shot("bughunt-list"))
            r["checks"]["before"] = [p.exists() for p in (t / "old-app-cache", a, b)]
            r["checks"]["clicked"] = L.btn("let me drive|drive|hunt"); time.sleep(2); t0 = time.time(); n = 0
            while time.time() - t0 < 75 and "hud" in L.state():
                fight(n); n += 1
                if n in (3, 9): r["shots"].append(shot(f"bughunt-{n}"))
            if "hud" in L.state(): keys("esc")
            time.sleep(4); r["shots"].append(shot("bughunt-result")); r["states"].append(["result", L.state()]); r["checks"]["after"] = [p.exists() for p in (t / "old-app-cache", a, b)]; r["checks"]["left in cache"] = len(files(t / "old-app-cache")) if (t / "old-app-cache").exists() else 0
            r["checks"]["undo"] = L.btn("undo", 4); time.sleep(3); r["shots"].append(shot("bughunt-undo")); r["checks"]["after undo"] = [p.exists() for p in (t / "old-app-cache", a, b)]; r["states"].append(["undo", L.state()])
        finally: r["video"] = v.stop()
    F("bughunt", "Bug hunt: real junk becomes Hollowlings, with Undo", hunt)
    def priv(r):
        b = L.at(".lumi"); move(b[0], b[1]); time.sleep(0.9); t = L.at(".tool-privacy"); click(t[0], t[1]); L.until(lambda s: "privacy" in s, 5, r["states"]); time.sleep(0.6); r["shots"].append(shot("privacy-on"))
        r["checks"]["screen read while private"] = L.js("()=>window.__TAURI_INTERNALS__.invoke('read_window_text').then(()=>'READ',e=>String(e))")
        L.press(".privacy-pill"); time.sleep(1); r["shots"].append(shot("privacy-off")); r["states"].append(["off", L.state()])
    F("privacy", "Privacy switch", priv)
    def hide(r):
        b = L.at(".lumi"); move(b[0], b[1]); time.sleep(0.9); t = L.at(".tool-hide"); click(t[0], t[1]); time.sleep(1.5); h = u.FindWindowW(None, "Lumi"); r["checks"]["window visible after Hide"] = bool(u.IsWindowVisible(h)); r["shots"].append(shot("hidden")); keys("ctrl+space"); time.sleep(1.5); r["checks"]["back after shortcut"] = bool(u.IsWindowVisible(h)); r["shots"].append(shot("back"))
    F("hide", "Hide and bring back", hide)

# =============================== first-day moments: real waiting ===============================
def g_moments():
    L.launch(); L.onboard()
    seen, r, t0 = [], dict(id="moments", title="First-day moments (real 75+ minute wait)", group=G, shots=[], states=[], checks={}, said=None, error=None), time.time()
    petted = time.time()
    while time.time() - t0 < 82 * 60:
        st = L.state(); key = json.dumps(st, sort_keys=True)
        if st and key not in seen:
            seen.append(key); m = round((time.time() - t0) / 60, 1); time.sleep(0.5); r["states"].append([m, st]); print(m, key[:300], flush=True)
            if len(r["shots"]) < 70: r["shots"].append(shot(f"moment-{len(r['shots']):02d}-{m}min"))
        try:
            if "gift" in st: L.press(".gift", wait=1); time.sleep(1.2)
            elif "shard" in st: L.press(".shard", wait=1); time.sleep(1.2)
            elif "memory" in st and L.at(".memory button"): time.sleep(5); L.press(".memory button", wait=1); time.sleep(1)
            elif re.search("Wear it now", st.get("bubble", "")): L.btn("Wear it", 1)
            elif "hub" in st: L.press(".hub .wd-x", wait=2)
            elif re.search(r"\nClaim$", st.get("bubble", "")): time.sleep(2); L.btn("^Claim$", 1)
            elif not st and time.time() - petted > 110:  # she naps after 3 quiet minutes and saves her surprises, so pet her now and then
                petted = time.time(); p = L.at(".lumi svg")
                if p:
                    for i in range(14): move(p[0] + (18 if i % 2 else -18), p[1] - 34); time.sleep(0.07)
                    move(500, 300)
            elif re.search("Not now|Later", st.get("bubble", "")): time.sleep(4); L.btn("^(Not now|Later)$", 1)  # answer her offers, as a person would
        except Exception as x: print("act", x)
        time.sleep(0.6); L.recs = [r]; (OUT / f"report-{G}.json").write_text(json.dumps(L.recs, indent=1, ensure_ascii=False), encoding="utf-8")

# =============================== everyday PC help, no AI model ===============================
def g_everyday():
    samples(); L.launch(); L.onboard(); 
    A("open-app", "Open an app", "open notepad", done=lambda s: find("Notepad"), check=lambda: dict(windows=titles())); time.sleep(1)
    front(find("Notepad")); A("type", "Type for you", "type Hello from Lumi, typed for you", settle=1.5)
    A("app-chain", "Two steps in one request", "open notepad and type two jobs in one go", settle=5, check=lambda: dict(windows=titles())); close("Notepad"); time.sleep(1); ps("Stop-Process -Name notepad -Force -EA 0")
    A("website", "Open a website", "go to wikipedia", done=lambda s: find("Wikipedia"), timeout=30, settle=9, check=lambda: dict(windows=titles()))
    A("search", "Search the web for you", "search wikipedia for merlion", settle=7, check=lambda: dict(windows=titles()))
    A("maps", "Directions", "directions to changi airport from orchard road singapore", settle=8, check=lambda: dict(windows=titles()))
    ps("Stop-Process -Name msedge,chrome,firefox -Force -EA 0")
    b4 = vol(); A("volume", "Volume by words", "set volume to 30", settle=2, check=lambda: dict(before=b4, after=vol()))
    b5 = dark(); A("dark", "Change a Windows setting: dark mode", "turn on dark mode", settle=2.5, check=lambda: dict(before=b5, after=dark())); 
    A("light", "…and back", "turn off dark mode", settle=2.5, check=lambda: dict(after=dark()))
    A("settings", "Open the right settings page", "open bluetooth settings", done=lambda s: find("Settings"), settle=2.5, check=lambda: dict(windows=titles())); close("Settings")
    A("timer", "Timer", "set a timer for 8 seconds", settle=0.6, after=lambda r: r["checks"].update(rang=bool(L.until(bub("⏰"), 20, r["states"])))) 
    A("remind", "Reminder", "remind me to drink water in 6 seconds", settle=0.6, after=lambda r: r["checks"].update(rang=bool(L.until(bub("drink water") if 0 else bub("⏰"), 20, r["states"]))))
    A("math", "Exact maths", "what is 17.5% of 2,340", timeout=8); A("units", "Unit conversion", "26.2 miles to km", timeout=8); A("money", "Currency (live rate)", "100 usd to sgd", timeout=12)
    A("weather", "Weather", "weather in singapore today", timeout=20, done=bub("°")); A("umbrella", "Do I need an umbrella", "do i need an umbrella tomorrow", timeout=20, done=lambda s: s.get("bubble") and "Checking" not in s["bubble"])
    A("remember", "Remembers things you say", "my favourite food is laksa"); A("exam", "Remembers what's coming up", "I have an exam on Monday"); A("memory", "See and delete what Lumi remembers", "show my memory", done=lambda s: "panel" in s)
    A("plan-add", "Daily plan: add", "add buy milk, call the bank and finish slides to my to-do list"); A("plan-done", "Daily plan: tick off", "I finished call the bank"); A("plan", "Daily plan: show", "what's on my to-do list", check=lambda: dict(file=[(str(p), p.read_text(errors="replace")) for p in (DOCS / "Lumi").glob("plan*")]))
    n1 = notepad("Report draft\n", "report draft"); subprocess.Popen(["explorer.exe", "ms-settings:about"]); wait_win("Settings"); time.sleep(1.5)
    A("side", "Windows side by side", "put notepad and settings side by side", settle=1.6, check=lambda: dict(rects={t: rect(h) for h, t in windows() if re.search("Notepad|Settings", t)}))
    A("focus", "Focus mode", "focus on notepad", settle=1.8, check=lambda: dict(minimised=[t for h, t in windows() if u.IsIconic(h)])); A("restore", "Bring my windows back", "bring my windows back", settle=1.8, check=lambda: dict(minimised=[t for h, t in windows() if u.IsIconic(h)]))
    A("close", "Close an app", "close settings", settle=2, check=lambda: dict(windows=titles())); close("Notepad"); ps("Stop-Process -Name notepad -Force -EA 0")
    A("folder", "Open a folder", "open my downloads", settle=2.5, check=lambda: dict(windows=titles())); close("Downloads")
    os.startfile(str(DOCS / "phone bill november.pdf")); time.sleep(8); ps("Stop-Process -Name msedge -Force -EA 0")
    A("recent", "Open my last file", "open my last pdf", settle=5, check=lambda: dict(windows=titles())); ps("Stop-Process -Name msedge -Force -EA 0")
    A("find", "Find a file by name", "find phone bill", settle=5, check=lambda: dict(windows=titles())); ps("(New-Object -ComObject Shell.Application).Windows() | % { $_.Quit() }")
    A("snip", "Screenshot tool", "take a screenshot", settle=3, check=lambda: dict(windows=titles())); keys("esc"); time.sleep(1); ps("Stop-Process -Name SnippingTool,ScreenClippingHost -Force -EA 0")

def g_everyday2():
    samples(); L.launch(); L.onboard()
    def offer(r):
        L.quiet(); u.SetCursorPos(200, 200); pdf(DL / "course outline.pdf", ["Sample course outline"]); r["checks"]["offered"] = bool(L.until(bub("course outline.*(open|Want)"), 240, r["states"], 1)); time.sleep(0.5); r["shots"].append(shot("offer-download"))
        if r["checks"]["offered"]: L.btn("Open it"); time.sleep(6); r["shots"].append(shot("offer-opened")); r["checks"]["windows"] = titles()
    F("offer", "Offers by herself when a download lands", offer)
    ps("Stop-Process -Name msedge -Force -EA 0")
    A("checkup", "PC check-up", "check my pc", done=pan("Checked in"), timeout=30); A("ram", "Speed up PC", "speed up my pc", done=bub("GB free|couldn't"), timeout=20)
    def err(r):
        keys("win+r"); front(wait_win("^Run$", 6), None); typ("lumi-missing-program"); time.sleep(0.4); keys("enter"); h = wait_win("lumi-missing-program", 8); r["checks"]["real error box"] = bool(h)
        r["checks"]["offered by herself"] = bool(L.until(bub("error|fix|Uh-oh"), 15, r["states"])); time.sleep(0.6); r["shots"].append(shot("error-offer")); L.btn("fix|explain", 4); L.until(lambda s: "panel" in s, 8, r["states"]); time.sleep(1); r["shots"].append(shot("error-fix")); close("lumi-missing-program"); r["states"].append(["end", L.state()])
    F("error", "Error rescue: notices a real error box by herself", err)
    def watch(r):
        r["said"] = "tell me when a pdf arrives in downloads"; r["input"] = L.say(r["said"]); L.until(lambda s: "bubble" in s, 6, r["states"]); time.sleep(1.5); r["shots"].append(shot("watch-set")); pdf(DL / "exam timetable.pdf", ["Sample timetable"]); r["checks"]["noticed"] = bool(L.until(bub("exam timetable"), 20, r["states"])); time.sleep(0.4); r["shots"].append(shot("watch-hit"))
    F("watch", "Watch for a file", watch)
    A("connections", "Connections", "connections", done=pan("Google Drive"), timeout=12)
    F("calendar-connect", "Connect a calendar (public Singapore holidays calendar)", lambda r: (calendar_connect(r), time.sleep(1), r["shots"].append(shot("calendar-connected")), r["states"].append(["end", L.state()])))
    A("cal-week", "What's on this week", "what's on this week", done=pan("Only real events"), timeout=20); A("cal-free", "Am I free", "am i free tomorrow at 3", timeout=20, done=lambda s: "Only real events" in s.get("panel", ""))
    t = time.gmtime(time.time() + 3 * 3600); (DL / "invite.ics").write_text("BEGIN:VCALENDAR\nVERSION:2.0\nBEGIN:VEVENT\nUID:1\nDTSTART:" + time.strftime("%Y%m%dT%H0000Z", t) + "\nSUMMARY:Sample project catch-up\nLOCATION:Meeting room 2\nDESCRIPTION:Notes https://en.wikipedia.org/wiki/Meeting\nEND:VEVENT\nEND:VCALENDAR\n")
    A("meeting", "Meeting prep from an invite file", "prep me for my next meeting", done=lambda s: s.get("panel") and "Looking" not in s["panel"] or "couldn't" in s.get("bubble", ""), timeout=20)
    a, b = DOCS / "phone bill november.pdf", DOCS / "biology notes.pdf"
    A("merge", "Merge PDFs", "merge these pdfs", before=lambda r: clipfiles(a, b), done=pan("Will make"), after=lambda r: (L.btn("Merge into one"), L.until(pan("Done in|Didn't work"), 60, r["states"]), time.sleep(0.6)), check=lambda: dict(made=[f for f in files(DOCS) if "merged" in f.lower()]))
    A("text", "PDF to text", "turn this into text", before=lambda r: clipfiles(a), done=lambda s: "panel" in s, after=lambda r: (L.btn("text", 4), L.until(pan("Done in|Didn't work"), 60, r["states"]), time.sleep(0.6)), check=lambda: dict(made=[f for f in files(DOCS) if f.endswith(".txt")]))
    junkdownloads(); before = files(DL)
    A("tidy", "Tidy Downloads (preview, move, undo)", "tidy my downloads", done=pan("OK, do it"), timeout=30, after=lambda r: (L.btn("OK, do it"), L.until(pan("Undo"), 40, r["states"]), time.sleep(1), r["checks"].update(before=before, tidied=files(DL)), r["shots"].append(shot("tidy-done")), L.btn("Undo", 5), time.sleep(3), r["checks"].update(undone_same=files(DL) == before)))
    A("rename", "Rename many files", r"rename files in my downloads replace old with new", done=lambda s: "OK, do it" in s.get("panel", "") or "bubble" in s, timeout=20)
    A("undo-day", "Undo everything today", "undo everything today", settle=3)
    cp = lambda s: ps(f"Set-Clipboard -Value @'\n{s}\n'@")
    A("chart", "Chart numbers you copied", "chart this", before=lambda r: cp("Month\tSales\nJan\t120\nFeb\t150\nMar\t90\nApr\t210\nMay\t260"), settle=2.5, done=lambda s: True, timeout=8)
    L.js("()=>[...document.querySelectorAll('button')].filter(b=>/^[✕×]$/.test(b.innerText.trim())).forEach(b=>b.click())")
    A("spot", "Light pen spotlight", "spotlight this", before=lambda r: front(notepad("The light pen draws on top of your real screen.\n" * 6, "light pen"), (120, 120, 620, 320)), done=lambda s: True, settle=2); close("light pen")
    A("mag", "Magnifier", "turn on magnifier", settle=3); 
    A("mag-off", "Magnifier off", "magnifier off", settle=2); ps("Stop-Process -Name Magnify -Force -EA 0")
    A("read", "Read aloud", "read this aloud", before=lambda r: (front(notepad("Lumi can read this sentence out loud.", "read me")), keys("ctrl+a")), settle=1.2, check=lambda: dict(speaking=L.js("()=>speechSynthesis.speaking||speechSynthesis.pending"), voices=L.js("()=>speechSynthesis.getVoices().length"))); close("read me")
    def rec(r):
        h = notepad("recipe test", "recipe pad"); front(h, (420, 330, 760, 360)); r["said"] = "watch me"; r["input"] = L.say("watch me"); L.until(lambda s: "Recording" in s.get("panel", "") or "couldn't" in s.get("bubble", ""), 8, r["states"]); front(h, (420, 330, 760, 360)); x, y, w, hh = rect(h)
        for dx in (190, 145):  # Help, View on Notepad's menu bar
            click(x + dx, y + 42); time.sleep(1.2); keys("esc"); keys("esc"); time.sleep(0.8)
        time.sleep(1); r["shots"].append(shot("recipe-recording")); L.btn("Stop and save", 5); time.sleep(1.5); r["shots"].append(shot("recipe-name")); r["states"].append(["saved", L.state()])
        if L.press(".jp-rname", wait=3): typ("menu tour"); L.btn("Save recipe"); time.sleep(1); front(h); L.say("run menu tour"); L.until(lambda s: re.search("Done!|Stopped", s.get("bubble", "")), 25, r["states"]); time.sleep(0.5); r["shots"].append(shot("recipe-run"))
        close("recipe pad")
    F("recipe", "Show me once: record and replay a routine", rec)

def g_extra():
    samples(); L.launch(); L.onboard(); a, b = DOCS / "phone bill november.pdf", DOCS / "biology notes.pdf"
    A("merge", "Merge PDFs", "merge these pdfs", before=lambda r: clipfiles(a, b), done=pan("Will make"), after=lambda r: (L.btn("Merge into one"), L.until(pan("Done in|Didn't work"), 60, r["states"]), time.sleep(0.6)), check=lambda: dict(made=[f for f in files(DOCS) if "merged" in f.lower()]))
    A("text", "PDF to text", "turn this pdf to text", before=lambda r: clipfiles(a), done=lambda s: "panel" in s, after=lambda r: (L.btn("text", 4), L.until(pan("Done in|Didn't work"), 60, r["states"]), time.sleep(0.6)), check=lambda: dict(made=[(f, (DOCS / f).read_text(errors="replace")[:200]) for f in files(DOCS) if f.endswith(".txt")]))
    C.windll.shell32.SHAddToRecentDocs(3, C.c_wchar_p(str(a))); time.sleep(3)  # what Explorer does when you open a file
    A("recent", "Open my last file", "open my last pdf", settle=7, check=lambda: dict(windows=titles())); ps("Stop-Process -Name msedge -Force -EA 0")
    A("settings", "Open the right settings page", "open bluetooth settings", done=lambda s: find("Settings"), settle=7); close("Settings")
    A("ram", "Free up RAM", "free up ram", timeout=30, settle=3)

# =============================== the local AI brain ===============================
def g_screen():
    samples(); L.launch(); F("brain-install", "Install Lumi's local brain (one click)", lambda r: L.onboard(r, brain=True))
    T = 420; ans = lambda s: s.get("bubble") and not re.search(r"^(Hmm|Let me look|Speed boost|…)|think…|Waking", s["bubble"])
    def full(r):  # wait for a streamed answer to finish
        last, n = None, 0
        for _ in range(400):
            b = L.state().get("bubble"); n = n + 1 if b == last else 0; last = b
            if n >= 7: break
            time.sleep(0.5)
        r["shots"].append(shot(f"{r['id']}-full")); r["answer"] = last
    def Q(fid, title, text, before=None, timeout=T): A(fid, title, text, done=ans, timeout=timeout, before=before, settle=0.5, after=full)
    Q("ask", "Ask a question (offline brain)", "why is the sky blue?")
    page = lambda r: edge("https://en.wikipedia.org/wiki/Merlion", "Merlion")
    note = "From: Mei\nSubject: Friday\n\nHi! Can you send the slides by Thursday 5 pm? Also please book the room for Friday 10 am and call the caterer about the vegetarian lunch boxes. The budget is S$240.\nThanks, Mei"
    def chip(fid, title, label, before):
        def go(r):
            before(r); r["said"] = f"[button] {label}"; L.open_ask(); time.sleep(0.5)
            if fid == "explain-screen": r["shots"].append(shot("quick-menu"))
            L.press(".askbar-chips button", label); r["input"] = "real click"; st = L.until(ans, T, r["states"]); r["reached"] = bool(st); time.sleep(1); full(r)
        F(fid, title, go)
    np = lambda r: front(notepad(note, "message from Mei"))
    chip("explain-screen", "Explain my screen", "Explain my screen", np); chip("sum", "Sum it up", "Sum it up", page); ps("Stop-Process -Name msedge -Force -EA 0"); chip("todo", "To-do from this", "To-do from this", np)
    def dbl(r): np(r); keys("ctrl+space", 0.06); time.sleep(0.12); keys("ctrl+space", 0.06); r["input"] = "Ctrl+Space twice"; r["reached"] = bool(L.until(ans, T, r["states"])); full(r)
    F("double-tap", "Double-tap the shortcut to explain the screen", dbl); close("message from Mei")
    def fix(r):
        h = notepad("i has went to the shop yesterday and buyed three apple, they was very freshly.", "fix me"); keys("ctrl+a"); time.sleep(0.4); r["shots"].append(shot("fix-before")); L.open_ask(); time.sleep(0.5); L.press(".askbar-chips button", "Fix my writing"); r["input"] = "real click"
        r["reached"] = bool(L.until(lambda s: re.search("Replace it|already reads|Select the text|need my brain", s.get("bubble", "")), T, r["states"])); time.sleep(0.6); r["shots"].append(shot("fix-suggestion")); L.btn("Replace it", 4); time.sleep(3); r["shots"].append(shot("fix-after")); front(h); keys("ctrl+a"); keys("ctrl+c"); time.sleep(0.6); r["checks"]["text now"] = cliptext(); close("fix me")
    F("fix", "Fix my writing", fix)
    def tablepage(): (OUT.parent / "fruit prices.html").write_text("<title>fruit prices</title><table border=1 cellpadding=8><tr><th>Fruit</th><th>Price (S$)</th><th>In stock</th></tr><tr><td>Mango</td><td>2.40</td><td>18</td></tr><tr><td>Papaya</td><td>3.10</td><td>7</td></tr><tr><td>Durian</td><td>15.00</td><td>4</td></tr></table>")
    A("teach", "Teach mode: shows you where to click", "show me how to turn on word wrap", before=lambda r: front(notepad("teach me " * 40, "teach pad")), done=lambda s: s.get("bubble") and "Let me look" not in s["bubble"], timeout=T, settle=2); A("teach-stop", "Stop the lesson", "stop", done=lambda s: True, settle=1)
    boss = lambda s: s.get("bubble") and "cmd" not in s and not re.search("think|…$", s["bubble"])
    A("boss-easy", "Lumi drives: click a menu for you", "click the Help menu", before=lambda r: front(find("teach pad")), done=boss, timeout=T, settle=1)
    A("boss-hard", "Lumi drives: several steps", "select all the text, delete it and write a two line poem about rain for me", before=lambda r: front(find("teach pad")), done=boss, timeout=T, settle=1); close("teach pad"); ps("Stop-Process -Name notepad -Force -EA 0")
    A("table", "Table on a page to a sheet", "put this table into a sheet", before=lambda r: (tablepage(), edge((OUT.parent / "fruit prices.html").as_uri(), "fruit prices"), click(400, 400), keys("ctrl+a"), keys("ctrl+c"), time.sleep(1)), done=lambda s: s.get("bubble") and not re.search("…$", s["bubble"]), timeout=90, settle=3, check=lambda: dict(windows=titles(), csv=[f for f in files(HOME / "Documents") + files(DL) if f.endswith(".csv")]))

def g_brain():
    samples(); L.launch(); L.onboard(brain=True); T = 420
    A("index", "Read my files (stays on this PC)", "index my files", done=lambda s: True, settle=2); time.sleep(25)
    A("meaning", "Find by meaning", "find the pdf about my lease", done=pan("found in"), timeout=200, settle=1)
    A("askdocs", "Ask your documents, with sources", "ask my files how much is the security deposit?", done=pan("Sources"), timeout=T, settle=1)
    def board(fid, title, text, fin, t=900):
        def go(r):
            v = video(fid, 5); r["said"] = text
            try:
                r["input"] = L.say(text); time.sleep(3); r["shots"].append(shot(f"{fid}-start")); t0 = time.time(); last = None; n = 0
                while time.time() - t0 < t:
                    st = L.state(); c = L.js("()=>{const e=document.querySelector('.lb-c,.lb-cap');return e?e.innerText:''}")
                    if (st.get("board"), c) != last and "board" in st and n < 12: last = (st.get("board"), c); n += 1; time.sleep(0.7); r["shots"].append(shot(f"{fid}-{n:02d}")); r["states"].append([round(time.time() - t0), st])
                    if re.search(fin, json.dumps(st, ensure_ascii=False)): r["reached"] = True; break
                    time.sleep(1)
                time.sleep(1.5); r["shots"].append(shot(f"{fid}-end")); r["states"].append(["end", L.state()])
            finally: r["video"] = v.stop()
            if fid == "trip": r["checks"]["save"] = L.btn("Save as Word", 5); time.sleep(6); r["shots"].append(shot("trip-word")); r["checks"]["docx"] = [f for f in files(DOCS) if f.endswith(".docx")]
            L.press(".lb button", "✕", 3)
        F(fid, title, go)
    board("explain", "Explain anything with a live diagram", "explain how black holes work", r"So:|That's it")
    board("compare", "Compare two things", "compare malacca vs johor bahru", r"👑 [A-Z][^·]{2,30} · ", 900)
    board("trip", "Trip planner", "plan a 3D2N trip to penang", r"Save as Word", 900)
    A("report", "Write a report as a Word file", "write a short report on coral reefs", done=lambda s: any("oral" in f for f in files(DOCS)), timeout=1200, settle=3, check=lambda: dict(docx=[f for f in files(DOCS) if f.endswith(".docx")], windows=titles()))
    for f in DOCS.rglob("*.docx"): shutil.copy(f, OUT / f.name)
    ps("Stop-Process -Name msedge,WINWORD,wordpad -Force -EA 0")
def g_last():
    samples(); L.launch(); L.onboard(brain=True)
    def go(r):
        v = video("trip", 5); r["said"] = "plan a 3D2N trip to penang"
        try:
            r["input"] = L.say(r["said"]); t0 = time.time(); r["reached"] = bool(L.until(lambda s: re.search(r"Day 3 · Evening|Tip", s.get("board", "")), 240, r["states"], 1)); r["checks"]["secs"] = round(time.time() - t0); time.sleep(4); r["shots"].append(shot("trip-done"))
            r["checks"]["save"] = L.btn("Save as Word", 5); time.sleep(8); r["shots"].append(shot("trip-saved")); r["checks"]["docx"] = [f for f in files(DOCS) if f.endswith(".docx")]
            for f in DOCS.rglob("*.docx"): shutil.copy(f, OUT / f.name)
        finally: r["video"] = v.stop()
    F("trip", "Trip planner", go); L.press(".lb button", "✕", 3); keys("esc"); time.sleep(2)
    def summ(r):
        edge("https://en.wikipedia.org/wiki/Merlion", "Merlion"); click(700, 500); r["said"] = "[button] Sum it up"; L.open_ask(); time.sleep(0.6); L.press(".askbar-chips button", "Sum it up"); r["reached"] = bool(L.until(lambda s: len(s.get("bubble", "")) > 150, 180, r["states"])); time.sleep(8); r["shots"].append(shot("sum-again")); r["states"].append(["end", L.state()])
    F("sum", "Sum it up", summ)

# =============================== cute Jarvis test drive, 3 times each ===============================
def g_jarvis():
    samples(); L.launch(); L.onboard(brain=True); F("cal", "calendar connect", lambda r: calendar_connect(r))
    shutil.copy(Path(__file__).parent / "stock-sheet.csv", DOCS / "stock-sheet.csv"); junkdownloads(); pdf(DL / "newest one.pdf", ["Newest sample PDF"])
    for n in (1, 2, 3):
        i = lambda s: f"j{s}-run{n}"
        A(i(1), "Open Notepad", "open notepad", done=lambda s: find("Notepad"), settle=2, check=lambda: dict(opened=bool(find("Notepad")))); ps("Stop-Process -Name notepad -Force -EA 0")
        A(i(2), "Play lofi on YouTube", "play lofi on youtube", done=lambda s: find("YouTube"), timeout=40, settle=9, check=lambda: dict(windows=titles())); ps("Stop-Process -Name msedge,chrome,firefox -Force -EA 0")
        A(i(3), "What's on my calendar today", "what's on my calendar today", done=pan("Only real events"), timeout=25)
        def vol_(r):
            v = video(f"j4-volcano-run{n}", 5); r["said"] = "explain how volcanoes work"
            try: r["input"] = L.say(r["said"]); r["reached"] = bool(L.until(lambda s: re.search(r"So:|That's it", s.get("board", "")), 900, r["states"], 1)); time.sleep(1); r["shots"].append(shot(f"j4-run{n}"))
            finally: r["video"] = v.stop()
        F(i(4), "Explain how volcanoes work", vol_)
        A(i(5), "Find my newest PDF", "find my newest pdf", settle=6, timeout=60, check=lambda: dict(windows=titles())); ps("Stop-Process -Name msedge -Force -EA 0; (New-Object -ComObject Shell.Application).Windows() | % { $_.Quit() }")
        b = files(DL); A(i(6), "Tidy my Downloads (preview only)", "tidy my downloads", done=pan("OK, do it"), timeout=30, check=lambda: dict(nothing_moved=files(DL) == b)); L.btn("Cancel|Stop", 2)
        A(i(7), "Check up my PC", "check up my pc", done=pan("Checked in"), timeout=40)
        def photos(r):
            r["said"] = "sort these photos into folders by date"; r["input"] = L.say(r["said"]); L.until(lambda s: re.search(r"[1-9]\d* of \d+", s.get("tracker", "")), 60, r["states"]); r["shots"].append(shot(f"j8-run{n}-working")); r["reached"] = bool(L.until(lambda s: re.search("Complete|Failed", s.get("tracker", "")), 200, r["states"])); time.sleep(1); r["shots"].append(shot(f"j8-run{n}-done")); L.btn("Details", 3); time.sleep(1); r["shots"].append(shot(f"j8-run{n}-details"))
            d = PICS / "Lumi demo"; r["checks"]["files"] = {p.name: sum(1 for x in p.rglob("*") if x.is_file()) for p in d.iterdir()} if d.exists() else None
            r["checks"]["undo"] = L.btn("Undo", 4); time.sleep(5); r["checks"]["after undo"] = {p.name: sum(1 for x in p.rglob("*") if x.is_file()) for p in d.iterdir()} if d.exists() else None
            L.press(".tk button", "Close|Done|Dismiss|✕", 2)
        F(i(8), "Sort photos into folders by date (demo photos)", photos)
        def stock(r):
            front(notepad("", "x") if 0 else (subprocess.Popen(["notepad.exe", str(DOCS / "stock-sheet.csv")]), wait_win("stock-sheet"))[1]); src = (DOCS / "stock-sheet.csv").read_bytes(); r["said"] = "make this import-ready for DecorStock"; r["input"] = L.say(r["said"]); L.until(pan("Write the copy|OK"), 30, r["states"]); time.sleep(1); r["shots"].append(shot(f"j9-run{n}-preview")); L.btn("Write the copy|^OK", 5); r["reached"] = bool(L.until(pan("Read back"), 40, r["states"])); time.sleep(1); r["shots"].append(shot(f"j9-run{n}-done")); r["checks"].update(original_unchanged=src == (DOCS / "stock-sheet.csv").read_bytes(), made=[f for f in files(DOCS) if "DecorStock" in f]); L.btn("Undo", 4); time.sleep(2); r["checks"]["after undo"] = [f for f in files(DOCS) if "DecorStock" in f]; ps("Stop-Process -Name notepad -Force -EA 0")
        F(i(9), "Make a stock sheet import-ready (demo sheet)", stock)

# =============================== auto-update: older release updates itself ===============================
def g_update():
    ver = lambda: ps(f"(Get-Item '{EXE}').VersionInfo.FileVersion"); L.launch(); L.onboard()
    L.end(); time.sleep(3); L.launch()  # the next day's start: her quiet check runs 45 s after opening
    def go(r):
        r["checks"]["before"] = ver(); r["reached"] = bool(L.until(bub("shiny new me"), 420, r["states"], 1)); time.sleep(0.8); r["shots"].append(shot("update-offer")); r["checks"]["clicked"] = L.btn("Update me"); time.sleep(2); r["shots"].append(shot("update-going")); t0 = time.time()
        while time.time() - t0 < 180 and ver() == r["checks"]["before"]: time.sleep(2)
        r["checks"]["after"] = ver(); time.sleep(25); r["checks"]["running again"] = "lumi.exe" in ps("tasklist"); r["shots"].append(shot("update-after"))
    F("update", "Updates herself: 0.2.19 to 0.2.37", go)

try: globals()["g_" + G]()
except Exception: traceback.print_exc(); shot(f"{G}-crashed")
finally: L.end()
