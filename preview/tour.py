"""The first-time tutorial, used like a brand-new user on real Windows: real
mouse, real keyboard, the real first launch. Fails if any step doesn't work."""
import shutil, sys
from lumi import *

DATA = Path(LAD) / "app.lumi.buddy"
bad = []

def check(name, ok, info=""):
    print(("ok   " if ok else "FAIL ") + name, info, flush=True)
    if not ok: bad.append(name); shot("FAIL-" + re.sub(r"\W+", "-", name)[:40])
    return ok

def kill():
    subprocess.run(["taskkill", "/F", "/IM", "lumi.exe", "/T"], capture_output=True); time.sleep(3)

ONE = Lumi("tour")  # one browser link for the whole run

class T:
    def __init__(s, name): s.L = ONE
    def card(s): return s.L.js("()=>{const c=document.querySelector('.tour.show');return c?c.innerText:''}")
    def wait(s, rx, t=15):
        e = time.time() + t
        while time.time() < e:
            if re.search(rx, s.card()): return True
            time.sleep(0.2)
        return False
    def gone(s, t=6):
        e = time.time() + t
        while time.time() < e:
            if not s.card(): return True
            time.sleep(0.2)
        return False
    def press(s, sel): time.sleep(0.6); return s.L.press(".tour.show " + sel)
    def saved(s): return s.L.js("()=>JSON.parse(localStorage.getItem('lumi.settings.v1')||'{}')")
    def fresh(s):
        """A brand-new user up to the invitation: intro (skipped), name, look."""
        kill(); shutil.rmtree(DATA, ignore_errors=True); L = s.L; L.launch()
        L.until(lambda x: L.at(".cine-skip"), 40); time.sleep(1.5); L.press(".cine-skip")
        L.until(lambda x: L.at(".bubble-input"), 45); time.sleep(0.6); keys("enter"); time.sleep(0.6)
        for _ in range(3):
            if not L.at(".bubble-input"): break
            L.press(".bubble-input", wait=2); time.sleep(0.3); keys("enter"); time.sleep(0.8)
        L.until(lambda x: "dress" in x, 25); time.sleep(1); L.press(".wardrobe.show .wd-x")
        return s.wait("Want a quick tour", 20)

def skip():
    t = T("skip"); check("new user is offered the tour", t.fresh(), t.card()); time.sleep(0.5); shot("a1-invite")
    t.press("[data-do=skip]"); check("Skip closes it", t.gone())
    check("Skip still tells you the shortcut", bool(t.L.until(lambda x: "Ctrl+Space" in x.get("bubble", ""), 5))); shot("a2-skipped")
    check("skip is remembered", t.saved().get("tutorial", {}).get("state") == "skipped", str(t.saved().get("tutorial")))
    kill(); t.L.launch(); t.L.until(lambda x: "is here" in x.get("bubble", ""), 30); time.sleep(3)
    check("not offered again after Skip", not t.card())

def full():
    t = T("full"); L = t.L; check("invite", t.fresh())
    v = Video("tour", 12)
    try:
        t.press("[data-do=next]"); check("step 1 opens", t.wait("1 of 6"))
        a = L.at(".lumi"); x, y = int(a[0]), int(a[1]); move(x, y); time.sleep(0.4)
        send(IN(0, UN(mi=MI(0, 0, 0, 2, 0, 0))))
        for i in range(25): move(x - i * 12, y - i * 3); time.sleep(0.02)
        time.sleep(0.3); send(IN(0, UN(mi=MI(0, 0, 0, 4, 0, 0))))
        check("dragging Lumi finishes step 1", t.wait("2 of 6", 6), t.card()); time.sleep(0.6); shot("b2-call")
        keys("ctrl+space", 0.08); check("Ctrl+Space finishes step 2", t.wait("3 of 6", 6), t.card()); time.sleep(0.6); shot("b3-ask")
        t.press("[data-fill='open notepad']"); time.sleep(0.5); shot("b4-filled"); keys("enter")
        check("Lumi really opened Notepad", bool(wait_win("Notepad", 15))); shot("b5-notepad")
        check("asking finishes step 3", t.wait("4 of 6", 8), t.card()); time.sleep(0.6); shot("b6-stuck")
        t.press("[data-do=next]"); check("step 5 opens", t.wait("5 of 6"))
        a = L.at(".lumi"); move(a[0], a[1]); time.sleep(1); check("quick buttons show on hover", bool(L.at(".tools.show"))); shot("b7-buttons")
        t.press("[data-do=next]"); check("step 6 opens", t.wait("6 of 6")); time.sleep(0.5)
        L.press(".lumi", right=True); check("right-click shows the games", bool(L.until(lambda x: "Let me drive" in x.get("bubble", ""), 5))); time.sleep(0.5); shot("b8-games")
        t.press("[data-do=next]"); check("Finish closes the tour", t.gone()); time.sleep(0.8); shot("b9-done")
    finally: v.stop()
    s = t.saved(); check("reward and finish are saved", s.get("tutorial", {}).get("state") == "done" and s.get("sparks", 0) >= 30, str((s.get("tutorial"), s.get("sparks"))))
    check("then the heart core", bool(L.until(lambda x: "heart core" in x.get("bubble", ""), 15)))
    check("then the brain offer", bool(L.until(lambda x: "need a brain" in x.get("bubble", ""), 30))); shot("b10-brain")
    L.btn("^Later"); time.sleep(1); ps("Stop-Process -Name notepad -Force -EA 0")
    L.say("show me the tutorial"); check("'show me the tutorial' brings it back", t.wait("1 of 6", 8)); t.press("[data-do=skip]"); t.gone()

def name_box_survives():
    """An update offer (this test build is always older than the live one) must not replace the name box."""
    t = T("name"); L = t.L; kill(); shutil.rmtree(DATA, ignore_errors=True); L.launch()
    L.until(lambda x: L.at(".cine-skip"), 40); time.sleep(1.5); L.press(".cine-skip")
    check("name box opens", bool(L.until(lambda x: L.at(".bubble-input"), 45))); time.sleep(75)  # the update check runs 45 s after opening
    check("name box still there after the update check", bool(L.at(".bubble-input")), str(L.state().get("bubble"))[:80])

def closed_midway():
    t = T("midway"); check("invite again", t.fresh()); t.press("[data-do=next]"); t.wait("1 of 6"); t.press("[data-do=next]"); check("Next skips one step", t.wait("2 of 6"))
    time.sleep(1)  # closed right after: the save file must already have it
    kill(); t.L.launch(); check("closed halfway: offered to carry on", t.wait("Finish our tour", 30), t.card()); shot("c1-resume")
    t.press("[data-do=next]"); check("carries on where it stopped", t.wait("2 of 6"), t.card()); t.press("[data-do=skip]"); check("skip from a step", t.gone())
    kill(); t.L.launch(); check("skip survives closing Lumi at once", bool(t.L.until(lambda x: "is here" in x.get("bubble", ""), 40)) and not t.card(), str(t.saved().get("tutorial")))
    log = t.L.log(); check("Lumi never got stuck", not any("GUARD:" in l or "STUCK:" in l for l in log), str(log[-5:]))

for fn in (skip, full, name_box_survives, closed_midway):
    try: fn()
    except Exception as x: traceback.print_exc(); check(f"{fn.__name__} crashed: {x}", False)
kill()
print("FAILED: " + ", ".join(bad) if bad else "tutorial works start to finish"); sys.exit(1 if bad else 0)
