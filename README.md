# bcn-classifieds

Post my own second hand items to Barcelona classifieds, from an inventory I control.

One runtime, N JSON contracts, mirroring `/mnt/projects/dev/barcelona-re/agents` but in the
write direction: that project reads listings, this one publishes them. Adding a marketplace
should be a JSON file, not a code change.

## Layout

    bin/login.py      open a persistent Chrome profile so a human logs in by hand
    contracts/        one JSON per marketplace: form fields, selectors, category map
    profiles/         per site Chrome profiles, gitignored, never shared between sites
    inbox/            item photos land here, gitignored
    docs/STATE.md     what is known, what is decided, what is open

## First step

    ~/.venvs/browser/bin/python bin/login.py wallapop

Log in, close the window. The session is then reusable headed on `:1`.

## Rules that bind this project

* Never touch display `:99`, that is the live IWCS session.
* Listing copy is outbound copy: no em dashes, no pipes, no hyphens.
* Verify the listing landed by reading it back, never trust the click.
* Idempotent on item id, re running must not create duplicate listings.
