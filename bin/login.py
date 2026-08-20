#!/usr/bin/env python
"""Open a dedicated, persistent Chrome profile so a human can log in by hand.

One profile per marketplace so a ban or a captcha on one never touches another.
The profile lives in profiles/<site>/ and is gitignored. Nothing is automated
here: this script only opens the window and waits for you to close it.

    ~/.venvs/browser/bin/python bin/login.py wallapop

Uses the desktop display (:1). It must NEVER touch :99, which is the live IWCS
session.
"""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent

HOME = {
    "wallapop": "https://es.wallapop.com/",
    "milanuncios": "https://www.milanuncios.com/",
    "vinted": "https://www.vinted.es/",
    "facebook": "https://www.facebook.com/marketplace/",
}


def main() -> int:
    site = (sys.argv[1] if len(sys.argv) > 1 else "").lower()
    if site not in HOME:
        print(f"usage: login.py {{{'|'.join(HOME)}}}", file=sys.stderr)
        return 2

    display = os.environ.get("DISPLAY", ":1")
    if display == ":99":
        print("refusing to run on :99, that display belongs to IWCS", file=sys.stderr)
        return 3
    os.environ["DISPLAY"] = display

    profile = ROOT / "profiles" / site
    profile.mkdir(parents=True, exist_ok=True)

    print(f"opening {site} on {display} with profile {profile}")
    print("log in, then close the browser window to finish")

    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(
            user_data_dir=str(profile),
            channel="chrome",
            headless=False,
            viewport=None,
            args=["--start-maximized"],
            locale="es-ES",
            timezone_id="Europe/Madrid",
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(HOME[site], wait_until="domcontentloaded")
        closed = {"v": False}
        ctx.on("close", lambda _: closed.__setitem__("v", True))
        try:
            while not closed["v"]:
                page.wait_for_timeout(1000)
        except Exception:
            pass
    print(f"session saved to {profile}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
