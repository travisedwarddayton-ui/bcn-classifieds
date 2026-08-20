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

### The terms of use forbid the browser assist plan. Read from the live page 2026-08-20

`about.wallapop.com/legal/condiciones-de-uso/` blocks curl and the fetch tool with 429 then 403,
but it loads fine in the real Chrome session. Read that way, HTTP 200, 112,970 characters,
title `Condiciones de uso - Wallapop`. In the list of user obligations immediately preceding
clause 3.2, verbatim:

> No utilizar herramientas de software externas (bots, etc.), salvo que dicho uso sea autorizado
> o permitido por nosotros.

> No extraer de forma sistemática ni reutilizar parte o todo del contenido de la Plataforma, sin
> nuestro expreso consentimiento por escrito. En particular, no se permite (i) el uso de
> herramientas o robots de búsqueda, ni (ii) la extracción de datos (ya sea en una o varias
> ocasiones o de forma masiva -minería de datos-).

> Excepto en el caso de que te identifiques como Usuario Profesional, utilizar nuestros Servicios
> únicamente para tu beneficio personal y no con fines comerciales.

**This kills the Playwright publish plan as designed.** A Playwright driver filling the publish
form is an external software tool, and the carve out is `salvo que dicho uso sea autorizado o
permitido por nosotros`. The thing Wallapop authorises is the Connect API, which needs partner
credentials. Draft and human clicks publish does not rescue it, since the tool still filled the
form.

Two clauses do NOT bite: selling my own used goods is `beneficio personal`, which is exactly
what the personal use clause permits, and we are not doing systematic extraction or data mining.
The only prohibited part is the automation of the browser itself.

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

## Revised recommendation 2026-08-20, after reading the terms

For under ten items, **do not build the automation**. The saving is maybe half an hour of form
filling. The exposure is account suspension part way through selling, on the account the buyers
are messaging. That trade is bad.

Build the **publish pack** instead: per item, the title, the description, the price with its
comparable, the category path, the attribute values, and the photos ordered and cropped in a
folder ready to drag in. Travis fills the Wallapop form himself, which takes about a minute per
item once the copy exists. None of that touches Wallapop with a tool, and the copy and the
pricing were always the larger half of the work.

Revisit automation only through the authorised door: request Connect API credentials from
Wallapop. `salvo que dicho uso sea autorizado o permitido por nosotros` means asking is the
legitimate path, and the API is what they point integrators at.

## Decided 2026-08-20, superseded in part by the section above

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

1. Photos arrive through Taildrop into `~/taildrop-inbox/` or straight into `inbox/`, plus one
   line per item and the pickup postcode.
2. Produce a publish pack per item under `packs/<slug>/` with `listing.md` and ordered photos.
3. Travis publishes each one by hand in the browser that is already open.
4. Decide whether to email Wallapop for Connect API credentials. Only worth it if this stops
   being a one off clearout.

## Open

* Travis decides: publish packs by hand, which is the recommendation, or accept the account risk
  and automate anyway. His call, the risk lands on his account.

## Browser session state

`bin/open_browser.sh wallapop` launches Chrome on `:1` with CDP on `127.0.0.1:9222` and profile
`profiles/wallapop`. `bin/attach.py` rides that same window rather than opening its own. Launched
2026-08-20 16:47, Chrome 150.0.7871.186. The Didomi consent wall was dismissed with Reject all.
Kept for reading pages by hand, not for publishing.

**Known bug, fixed:** the launcher poll loop used `read -t 0.5 </dev/null`, which returns instantly
at EOF, so it reported failure while Chrome was in fact coming up fine. Now a backgrounded sleep.
