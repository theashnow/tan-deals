# TAN Deals: how to update (global build)

Run `python3 build.py` after any change, then commit and push.

## Add a country
Add one object to `countries.json` (cc, iso, name, currency, symbol, timezones). It gets a storefront automatically.

## Add or change a product offer
`products.json` -> each product has `offers`: `{ "us": {"store": "Amazon US", "url": "...", "image": "https://..."} }`
- `"local": false` marks a global/fallback link (for example Hostinger outside India).
  A country becomes **Live** (indexed, in sitemap, hreflang) only when it has at least one offer WITHOUT `"local": false`.
- Add `"image"` to an offer to show a real photo. Without it, a clean brand placeholder is shown.

## Add a TAN Picks post
Create `posts/<slug>.json` (copy the Casio example). Set `"date"` in the future to schedule it: it stays hidden until that day
(rebuild daily, or let a scheduled GitHub Action run `python3 build.py`).

## Old India URLs
`/p/...`, `/category/...`, `/products/` now redirect to `/in/...` (HTML stubs + `_redirects` for Cloudflare Pages).

## To verify before launch
- Hostinger link for non-India countries uses `https://www.hostinger.com?REFERRALCODE=THEASHNOW`. Open it once and confirm the code applies.
