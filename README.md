# The Better Daily Life

The website for **thebetterdailylife.com**.

## Files
```
index.html             the home page (redesigned Dec 2026)
families/index.html    the family money hub: calculator, lessons, quiz, investing lab
functions/join.js      newsletter signup from the home page (email -> Beehiiv)
functions/subscribe.js newsletter opt-in for Google sign-ins in the hub
functions/auth.js      hub accounts
functions/market.js    hub market data
functions/portfolio.js hub virtual portfolios
```

## How the home page stays current
- Latest episodes, the "play the latest episode" button and the season bars are read
  from the Buzzsprout feed each time the page loads. Publishing an episode updates the site.
- If the feed cannot be reached, a built-in list of episodes shows instead.
- The five "small shifts" are written in the script at the bottom of `index.html`.

## Hosting
Cloudflare Pages, connected to the GitHub repo. Every commit to `main` deploys in about a minute.
`/join` uses the same Cloudflare secrets as `/subscribe`: `BEEHIIV_API_KEY` and `BEEHIIV_PUBLICATION_ID`.

## Note
Figures in the family hub are educational estimates using virtual money. Not financial advice.
