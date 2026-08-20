# STATE

Last updated 2026-08-20.

## Goal

Publish my own used items to Barcelona classifieds without doing the form filling by hand.

## What was researched on 2026-08-20

### Wallapop has a real official API, but it is aimed at professionals

`https://developers.wallapop.com` documents the **Wallapop Connect API**: Items, Transactions
and Webhooks, OAuth 2.0 authorization code with PKCE against
`https://iam.wallapop.com/realms/wallapop-connect`.

Item endpoints: `POST /items`, `GET /items`, `GET /items/{id}`, `PUT /items/{id}`,
`DELETE /items/{id}`, `POST /items/{id}/images`, `GET /items/categories`,
`GET /items/categories/{id}/attributes`, `GET /items/limits`. There is an `external_id`
attribute for mapping our own SKU onto a listing, which is the natural idempotency key.

Three facts make this the wrong first path for a private seller:

1. `client_id` and `client_secret` are **provided by Wallapop**, so it is a partner onboarding,
   not a self serve signup.
2. The number of simultaneously active items is capped by a **subscription plan**. Publishing
   past the cap returns `201 Created` and then silently sets the item `inactive`. Activate and
   inactivate need a **Wallapop Pro** subscription.
3. **There is no sandbox.** Wallapop states plainly that testing is performed in production.

Rate limits: 174 token requests per 5 minutes per source IP, 36 requests per second per seller.

Declaring as a professional seller in Spain also drags in consumer law obligations that do not
belong on a used sofa. Revisit this path only if volume justifies it.

### The Wallapop terms of use could not be read from this box

`about.wallapop.com/legal/condiciones-de-uso/` returned 429 then 403 to both curl and the fetch
tool. The clause on automated access is therefore **unverified**. Read it through the real
browser profile before running anything unattended, and design for a human confirm on publish
until it is verified.

### Marketplaces that matter in Barcelona

* **Wallapop** is the default. Born in Barcelona, geolocated results, free to list, best fit for
  bulky pickup only items.
* **Milanuncios** is second and strongest on vehicles and property.
* **Vinted** is clothes first but now accepts most categories.
* **Facebook Marketplace** plus the Barcelona expat groups matters for whole flat clearouts.

## Environment facts

* Playwright 1.61 at `/home/deathstar/.venvs/browser/bin/python`, chromium already downloaded.
* `google-chrome` and `firefox` are both installed, so `channel="chrome"` works.
* The desktop display is `:1`. **`:99` is the live IWCS session and must never be touched.**
* Photos can arrive from the phone through Taildrop, landing in `~/taildrop-inbox/`.

## Decided 2026-08-20

* **Wallapop only** for now. Milanuncios, Vinted and Facebook stay out of scope until Wallapop works.
* **Scale is small, under about ten items.** Keep the build proportionate: the real value is the
  photo to copy to price step plus the form filling, not a cross posting fleet. The contract file
  still exists so a second marketplace is a JSON file later, but do not build for a fleet now.
* **Draft, human publishes.** The runtime fills the whole publish form and uploads the photos,
  then stops and hands over the window. Nothing goes public without a click from Travis. This also
  sidesteps the unverified automated access clause.
* **Lakehouse tenant `Classifieds`, new.** Holds the item inventory and the posting ledger. Create
  it only when the first real item exists, not before.

## Next actions

1. Travis runs `~/.venvs/browser/bin/python bin/login.py wallapop` on `:1` and logs in by hand.
2. Photos arrive through Taildrop into `~/taildrop-inbox/` or straight into `inbox/`.
3. Build the **UI atlas of the Wallapop publish form** from the logged in session before writing a
   single selector. Ground every field in the atlas, never guess. Same discipline as winin.
4. Write `contracts/wallapop.json` from the atlas, then `bin/draft.py`.
5. Read the terms of use through the real browser while the session is open, and record the
   automated access clause here.

## Open

* Nothing blocking. Waiting on the manual login and the first photos.
