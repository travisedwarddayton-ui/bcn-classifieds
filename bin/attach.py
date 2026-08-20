#!/usr/bin/env python
"""Attach to the human-logged-in Chrome over CDP and report what is on screen.

The browser is launched by bin/open_browser.sh and stays open. This never opens
its own browser, so automation always rides the same session the human logged in
to, exactly like whatsapp-tap rides a normally linked WhatsApp Web session.

    ~/.venvs/browser/bin/python bin/attach.py            # report
    ~/.venvs/browser/bin/python bin/attach.py --shot x.png
"""
import argparse
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CDP = "http://127.0.0.1:9222"


def connect(pw, cdp=CDP):
    browser = pw.chromium.connect_over_cdp(cdp)
    if not browser.contexts:
        raise SystemExit("attached, but the browser has no context")
    ctx = browser.contexts[0]
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    return browser, ctx, page


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", help="write a screenshot to this path")
    ap.add_argument("--goto", help="navigate to this url first")
    args = ap.parse_args()

    with sync_playwright() as pw:
        browser, ctx, page = connect(pw)
        if args.goto:
            page.goto(args.goto, wait_until="domcontentloaded")
            page.wait_for_timeout(2500)

        print(f"pages open: {len(ctx.pages)}")
        for p in ctx.pages:
            print(f"  {p.url}")
        print(f"active url:   {page.url}")
        print(f"active title: {page.title()}")

        cookies = ctx.cookies()
        names = {c["name"] for c in cookies}
        print(f"cookies: {len(cookies)}")
        # Wallapop keeps the session in these; presence is a hint, not proof of login
        for hint in ("accessToken", "device_id", "MPID", "__Secure-next-auth.session-token"):
            if hint in names:
                print(f"  has {hint}")

        if args.shot:
            out = Path(args.shot)
            out.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(out), full_page=False)
            print(f"screenshot: {out}")

        browser.close()  # detaches CDP only, the human's window stays open
    return 0


if __name__ == "__main__":
    sys.exit(main())
