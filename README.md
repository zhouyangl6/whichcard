# WhichCard (usewhichcard.com)

A static web app that ranks your credit cards by rewards for a merchant or category.
It covers 50 popular U.S. cards from Chase, Amex, Citi, Capital One, Discover, Wells Fargo,
Bank of America, U.S. Bank, Apple and Bilt.

- `index.html`: the app (no build step, no server code)
- `cards.json`: every card's earning rules, sources and verification dates
- `CNAME`: the custom domain for GitHub Pages

The app loads `cards.json` from the same folder, so keep them together.
Each visitor's wallet and settings are saved in their own browser.

## Deploy on GitHub Pages

1. Push these files to the root of the repository's `main` branch.
2. Settings → Pages → Build and deployment → Deploy from a branch → `main` / root.
3. At your domain registrar, add DNS records for `usewhichcard.com`:
   - `A` records for the apex (`@`) pointing to GitHub Pages' IP addresses (see GitHub's
     "Managing a custom domain for your GitHub Pages site" docs for the current list)
   - `CNAME` record: `www` → `<github-username>.github.io`
4. Back in Settings → Pages, confirm the custom domain and tick "Enforce HTTPS" once it's offered.

## Updating card rules

Edit `cards.json` (keep it valid JSON) and push. Each card has `rules` checked in order,
`base`, optional `rotating`, `sources` and `verifiedAt`.
Cards where you pick your bonus categories (Citi Custom Cash, Bank of America Customized Cash,
U.S. Bank Cash+, Amex Business Gold, Bilt Obsidian) use `choice`: groups of `options`
(`cats` and/or `mcc`), how many to `pick`, the `rate`, and a `default`. Users set their picks in the wallet.
Run `sh tests/run.sh` before pushing.
