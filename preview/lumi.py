"""Drives the REAL installed Lumi on real Windows with real keyboard and mouse
input and saves real screenshots / recordings of the desktop.
The webview's debugging port is only used to read what is on screen (text and
button positions), so every click lands where a person would click."""
import ctypes as C, ctypes.wintypes as W, json, os, re, subprocess, sys, time, traceback
from pathlib import Path
from PIL import ImageGrab
from playwright.sync_api import sync_playwright

OUT = Path(os.environ["OUT"]); OUT.mkdir(parents=True, exist_ok=True)
LAD = os.environ["LOCALAPPDATA"]; HOME = Path(os.environ["USERPROFILE"])
EXE = os.environ.get("LUMI_EXE") or os.path.join(LAD, "Lumi", "lumi.exe")
u = C.windll.user32
try: C.windll.shcore.SetProcessDpiAwareness(2)
except Exception: pass

# ---------- real input ----------
class KI(C.Structure): _fields_ = [("vk", W.WORD), ("scan", W.WORD), ("flags", W.DWORD), ("time", W.DWORD), ("extra", C.c_size_t)]
class MI(C.Structure): _fields_ = [("dx", W.LONG), ("dy", W.LONG), ("data", W.DWORD), ("flags", W.DWORD), ("time", W.DWORD), ("extra", C.c_size_t)]
class UN(C.Union): _fields_ = [("ki", KI), ("mi", MI)]
class IN(C.Structure): _fields_ = [("type", W.DWORD), ("u", UN)]
def send(*xs):
    a = (IN * len(xs))(*xs); return u.SendInput(len(xs), a, C.sizeof(IN))
def k(vk, up=False, scan=None, flags=0):
    return IN(1, UN(ki=KI(vk, u.MapVirtualKeyW(vk, 0) if scan is None else scan, flags | (2 if up else 0), 0, 0)))
VK = dict(ctrl=0x11, shift=0x10, alt=0x12, win=0x5B, space=0x20, enter=0x0D, esc=0x1B, left=0x25, up=0x26, right=0x27, down=0x28)
EXT = {0x25, 0x26, 0x27, 0x28, 0x5B}
def vkof(n): return VK.get(n) or ord(n.upper())
def down(n): v = vkof(n); send(k(v, flags=1 if v in EXT else 0))
def up(n): v = vkof(n); send(k(v, True, flags=1 if v in EXT else 0))
def keys(combo, hold=0.05):
    ns = combo.split("+")
    for n in ns: down(n); time.sleep(0.02)
    time.sleep(hold)
    for n in reversed(ns): up(n); time.sleep(0.02)
def typ(text):
    for ch in text:
        for i in range(0, len(ch.encode("utf-16-le")), 2):
            s = int.from_bytes(ch.encode("utf-16-le")[i:i+2], "little")
            send(k(0, scan=s, flags=4)); send(k(0, True, scan=s, flags=4))
        time.sleep(0.012)
def move(x, y): u.SetCursorPos(int(x), int(y)); send(IN(0, UN(mi=MI(1, 0, 0, 1, 0, 0)))); send(IN(0, UN(mi=MI(-1, 0, 0, 1, 0, 0))))
def click(x, y, right=False):
    move(x, y); time.sleep(0.35); d, up_ = (8, 16) if right else (2, 4)
    send(IN(0, UN(mi=MI(0, 0, 0, d, 0, 0)))); time.sleep(0.06); send(IN(0, UN(mi=MI(0, 0, 0, up_, 0, 0))))

# ---------- windows ----------
def windows():
    r = []
    @C.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    def cb(h, _):
        if u.IsWindowVisible(h):
            b = C.create_unicode_buffer(300); u.GetWindowTextW(h, b, 300)
            if b.value: r.append((h, b.value))
        return True
    u.EnumWindows(cb, 0); return r
def find(rx): return next((h for h, t in windows() if re.search(rx, t, re.I) and t != "Lumi"), 0)
def wait_win(rx, t=20):
    e = time.time() + t
    while time.time() < e:
        h = find(rx)
        if h: return h
        time.sleep(0.4)
    return 0
def rect(h): r = W.RECT(); u.GetWindowRect(h, C.byref(r)); return r.left, r.top, r.right - r.left, r.bottom - r.top
def front(h, pos=(40, 40, 920, 640)):
    if not h: return False
    u.ShowWindow(h, 9)
    if pos: u.MoveWindow(h, *pos, True)
    send(k(0x12)); u.SetForegroundWindow(h); send(k(0x12, True)); time.sleep(0.5)
    return u.GetForegroundWindow() == h
def close(rx):
    for h, t in windows():
        if re.search(rx, t, re.I) and t != "Lumi": u.PostMessageW(h, 0x10, 0, 0)
def ps(cmd, t=60):
    r = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True, timeout=t, errors="replace")
    return (r.stdout + r.stderr).strip()
def notepad(text, name):
    p = OUT.parent / f"{name}.txt"; p.write_text(text, encoding="utf-8")
    subprocess.Popen(["notepad.exe", str(p)]); h = wait_win(re.escape(name)); front(h); return h

# ---------- capture ----------
def shot(name):
    p = OUT / f"{name}.png"; ImageGrab.grab().save(p); return p.name
class Video:
    def __init__(s, name, fps=15):
        import imageio_ffmpeg
        s.name = f"{name}.mp4"
        s.p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "gdigrab", "-framerate", str(fps), "-i", "desktop",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "27", "-pix_fmt", "yuv420p", str(OUT / s.name)], stdin=subprocess.PIPE)
    def stop(s):
        try: s.p.stdin.write(b"q"); s.p.stdin.flush(); s.p.wait(25)
        except Exception: s.p.kill()
        return s.name

STATE = r"""()=>{const vis=e=>{for(let x=e;x&&x!==document.documentElement;x=x.parentElement){const s=getComputedStyle(x);if(s.display=='none'||s.visibility=='hidden'||+s.opacity<0.05)return false}const r=e.getBoundingClientRect();return r.width>4&&r.height>4};
const o={};for(const [n,q] of Object.entries({bubble:'.bubble.show',ask:'.askbar.show',panel:'.jp.on',board:'.lb',tracker:'.tk',hub:'.hub.show',dress:'.wardrobe.show:not(.hub)',pill:'.pill.show',cmd:'.cmd-bar.on',hud:'.hero-hud',game:'.game-bar',privacy:'.privacy-pill',cine:'.cine-cap',star:'.cine-star',capsule:'.cine-capsule.knock',gift:'.gift',memory:'.memory',shard:'.shard',rank:'.rk-cap',reveal:'.reveal'})){
const e=[...document.querySelectorAll(q)].find(vis);if(e)o[n]=(e.innerText||'(shown)').trim().slice(0,1500)}return o}"""
RECT = r"""([sel,rx])=>{const vis=e=>{for(let x=e;x&&x!==document.documentElement;x=x.parentElement){const s=getComputedStyle(x);if(s.display=='none'||s.visibility=='hidden')return false}const r=e.getBoundingClientRect();return r.width>3&&r.height>3};
const e=[...document.querySelectorAll(sel)].filter(vis).find(e=>!rx||new RegExp(rx,'i').test(e.innerText||e.title||e.value||''));if(!e)return null;e.scrollIntoView&&e.closest('.wd-body,.jp-b')&&e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect(),d=devicePixelRatio;return [(screenX+r.left+r.width/2)*d,(screenY+r.top+r.height/2)*d,(e.innerText||'').trim()]}"""

class Lumi:
    def __init__(s, group):
        s.group, s.recs, s.pw, s.page = group, [], None, None
    def launch(s, wait=60):
        # tidy desktop: the test PC's own console window is not part of the preview
        for h, t in windows():
            if t not in ("Program Manager", "Lumi"): u.ShowWindow(h, 6)
        time.sleep(0.6)
        subprocess.Popen([EXE], cwd=os.path.dirname(EXE)); s.attach(wait)
    def attach(s, wait=60):
        if s.pw: 
            try: s.pw.stop()
            except Exception: pass
        s.pw = sync_playwright().start(); e = time.time() + wait; err = None
        while time.time() < e:
            try:
                b = s.pw.chromium.connect_over_cdp("http://127.0.0.1:9222", timeout=5000)
                ps_ = [p for c in b.contexts for p in c.pages if "tauri" in p.url]
                if ps_: s.page = ps_[0]; s.page.set_default_timeout(15000); return
            except Exception as x: err = x
            time.sleep(1)
        raise RuntimeError(f"can't see Lumi's window: {err}")
    def state(s):
        for _ in range(3):
            try: return s.page.evaluate(STATE)
            except Exception as x:
                last = x; time.sleep(1)
                if "closed" in str(x).lower(): s.attach(40)
        raise last
    def log(s):
        f = Path(LAD) / "app.lumi.buddy/logs/lumi.log"
        return f.read_text(errors="replace").splitlines() if f.exists() else []
    def js(s, code, *a): return s.page.evaluate(code, *a)
    def at(s, sel, rx=""): return s.page.evaluate(RECT, [sel, rx])
    def press(s, sel, rx="", wait=8, right=False):
        e = time.time() + wait
        while time.time() < e:
            r = s.at(sel, rx)
            if r:
                time.sleep(0.25); r = s.at(sel, rx) or r
                click(r[0], r[1], right); return r[2] or True
            time.sleep(0.3)
        return None
    def btn(s, rx, wait=8): return s.press(".bubble.show button, .jp.on button, .tk button, .lb button", rx, wait)
    def until(s, pred, timeout=30, log=None, every=0.4):
        t0 = time.time()
        while time.time() - t0 < timeout:
            st = s.state()
            if log is not None and (not log or log[-1][1] != st): log.append([round(time.time() - t0, 1), st])
            if pred(st): return st
            time.sleep(every)
        return None
    def open_ask(s):
        for how in ("Ctrl+Space", "Ctrl+Space", "click on Lumi"):
            if s.state().get("ask") is not None: return how
            if how == "Ctrl+Space": keys("ctrl+space", 0.08)
            else: s.press(".lumi")
            if s.until(lambda x: "ask" in x, 3): return how
        return None
    def say(s, text):
        """Open Lumi's bar with the shortcut, type the words, press Enter."""
        how = s.open_ask()
        if not how: raise RuntimeError("Lumi's ask bar never opened")
        time.sleep(0.35)
        for _ in range(2):
            typ(text); time.sleep(0.25)
            got = s.js("()=>document.querySelector('.askbar input').value")
            if got == text: break
            s.js("()=>{const i=document.querySelector('.askbar input');i.value='';i.focus()}"); time.sleep(0.2)
        else: raise RuntimeError(f"typed text didn't arrive: {got!r}")
        keys("enter"); return how
    def quiet(s):
        """Put away leftovers from the last feature."""
        for _ in range(3):
            st = s.state()
            if "ask" in st: keys("esc"); time.sleep(0.3)
            if "board" in st: s.js("()=>[...document.querySelectorAll('.lb button')].filter(b=>b.getBoundingClientRect().width>3).find(b=>/✕|×|close/i.test(b.innerText+b.title))?.click()")
            if "panel" in st: s.js("()=>[...document.querySelectorAll('.jp button')].reverse().find(b=>/close|✕/i.test(b.innerText+b.title))?.click()")
            if "bubble" in st: s.js("()=>[...document.querySelectorAll('.bubble button')].find(b=>/^(close|not now|later|cancel|done|ok|thanks|never mind|no thanks)/i.test(b.innerText))?.click()")
            time.sleep(0.4)
    def feature(s, fid, title, fn):
        r = dict(id=fid, title=title, group=s.group, at=time.strftime("%H:%M:%S"), shots=[], said=None, checks={}, states=[])
        t0 = time.time(); print(f"--- {fid}: {title}", flush=True); seen = len(s.log())
        try: s.state()
        except Exception as x: print("not reachable:", x)
        try: fn(r); r["error"] = None
        except Exception as x:
            r["error"] = f"{type(x).__name__}: {x}"[:600]; traceback.print_exc()
            try: r["shots"].append(shot(f"{fid}-error"))
            except Exception: pass
        r["secs"] = round(time.time() - t0, 1); r["log"] = s.log()[seen:]
        s.recs.append(r); print(json.dumps({k_: r[k_] for k_ in ("id", "said", "checks", "error", "secs")}, ensure_ascii=False), flush=True)
        for t, st in r["states"][-2:]: print("   ", t, json.dumps(st, ensure_ascii=False)[:500], flush=True)
        (OUT / f"report-{s.group}.json").write_text(json.dumps(s.recs, indent=1, ensure_ascii=False), encoding="utf-8")
        try: s.quiet()
        except Exception as x: print("quiet:", x)
    def ask(s, fid, title, text, done=None, timeout=30, after=None, before=None, settle=0.9, check=None):
        """One spoken-style request: say it, follow everything Lumi shows, capture the result."""
        def go(r):
            if before: before(r)
            r["said"] = text; r["input"] = s.say(text)
            wait = done or (lambda st: st.get("bubble") and not re.search(r"(…|\.\.\.)$|think", st["bubble"]))
            st = s.until(wait, timeout, r["states"])
            time.sleep(settle); r["shots"].append(shot(f"{fid}-1"))
            r["reached"] = bool(st); r["states"].append(["end", s.state()])
            if after:
                after(r); r["shots"].append(shot(f"{fid}-2")); r["states"].append(["after", s.state()])
            if check: r["checks"].update(check())
        s.feature(fid, title, go)
    def onboard(s, r=None, skip=False, brain=False):
        r = r if r is not None else dict(states=[], shots=[])
        g = s.group; r.setdefault("checks", {})
        s.until(lambda x: "cine" in x or s.at(".cine-skip"), 40, r["states"])
        if skip:
            time.sleep(1.5); r["shots"].append(shot(f"{g}-skip-before")); a = s.at(".cine-skip")
            r["checks"]["what is under the Skip button"] = s.js("()=>{const b=document.querySelector('.cine-skip').getBoundingClientRect();return document.elementsFromPoint(b.left+b.width/2,b.top+b.height/2).slice(0,4).map(e=>e.tagName+'.'+(e.className.baseVal??e.className))}")
            click(a[0], a[1]); time.sleep(3); r["shots"].append(shot(f"{g}-skip-after")); st = s.state(); r["states"].append(["3 s after clicking Skip", st])
            r["checks"]["intro skipped"] = not s.at(".cine-skip"); r["checks"]["ask bar opened instead"] = "ask" in st
            if "ask" in st: keys("esc")
        else:
            time.sleep(4); r["shots"].append(shot(f"{g}-intro-1"))
            if s.until(lambda x: "star" in x, 45, r["states"]):
                time.sleep(2.5); r["shots"].append(shot(f"{g}-intro-star"))
                for _ in range(12):
                    a = s.at(".cine-star")
                    if not a: break
                    u.SetCursorPos(int(a[0]) + 6, int(a[1])); time.sleep(0.08); send(IN(0, UN(mi=MI(0, 0, 0, 2, 0, 0)))); send(IN(0, UN(mi=MI(0, 0, 0, 4, 0, 0)))); time.sleep(0.15)
            if s.until(lambda x: "capsule" in x, 40, r["states"]):
                time.sleep(1); r["shots"].append(shot(f"{g}-intro-capsule")); s.press(".cine-capsule.knock")
        s.until(lambda x: s.at(".bubble-input"), 45, r["states"]); time.sleep(0.6)
        r["shots"].append(shot(f"{g}-first-name")); keys("enter"); time.sleep(0.4)
        for _ in range(3):
            if not s.at(".bubble-input"): break
            s.press(".bubble-input", wait=2); time.sleep(0.3); keys("enter"); time.sleep(0.8)
        time.sleep(1.5); r["shots"].append(shot(f"{g}-first-neon"))
        s.until(lambda x: "dress" in x, 25, r["states"]); time.sleep(1); r["shots"].append(shot(f"{g}-first-dress"))
        s.press(".wardrobe.show .wd-x"); time.sleep(0.8)
        s.until(lambda x: "Got it" in x.get("bubble", ""), 15, r["states"]); time.sleep(0.5); r["shots"].append(shot(f"{g}-first-tips"))
        s.btn("Got it"); s.until(lambda x: "heart core" in x.get("bubble", ""), 12, r["states"]); time.sleep(0.4); r["shots"].append(shot(f"{g}-first-heart"))
        s.until(lambda x: "need a brain" in x.get("bubble", ""), 40, r["states"]); time.sleep(0.4); r["shots"].append(shot(f"{g}-brain-offer"))
        if not brain: s.btn("^Later"); time.sleep(1); return
        t0 = time.time(); s.btn("Download now"); time.sleep(8); r["shots"].append(shot(f"{g}-brain-download"))
        ok = s.until(lambda x: re.search(r"brain is ready|download stopped|didn't start", x.get("bubble", "")), 1500, r["states"], 2)
        r.setdefault("checks", {})["brain"] = (ok or {}).get("bubble"); r["checks"]["brain_secs"] = round(time.time() - t0)
        r["shots"].append(shot(f"{g}-brain-ready"))
        time.sleep(3)
    def end(s):
        try:
            log = Path(LAD) / "app.lumi.buddy/logs/lumi.log"
            if log.exists(): (OUT / f"lumi-log-{s.group}.txt").write_bytes(log.read_bytes())
        except Exception as x: print(x)
        try: s.pw.stop()
        except Exception: pass
        subprocess.run(["taskkill", "/F", "/IM", "lumi.exe"], capture_output=True)
