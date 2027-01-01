# The Better Daily Life

The website for **thebetterdailylife.com**.

## Files
```
index.html             the home page (redesigned Dec 2026)
families/index.html    the family money hub: calculator, lessons, quiz, investing lab
ask/index.html         the Ask page: 72 prepared answers, matched in the visitor's browser (no AI, no cost)
functions/question.js  "Send to Prashant" form on the Ask page (question -> email)
functions/join.js      newsletter signup from the home page and episode pages (email -> Beehiiv)
episodes/letter.js     the signup box on every episode page
share.jpg              picture shown when a page is shared (1200 x 630)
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

## The Ask page
Every answer is one entry in the list `T` near the bottom of `ask/index.html`. Change the words there.
An answer links to its episode as soon as that episode has a page in `episodes/`.
`/question` needs `RESEND_API_KEY` and `RESEND_FROM` (the same ones password resets use). Questions go to
hello@thebetterdailylife.com, or to `ASK_TO` if that is set.

## Adding an episode page
`tools/add_episode.py` builds the page for the next episode from its YouTube title and description, and links it
from the page before it, the episode list, the sitemap and the Ask page. Instructions are at the top of the file.
The weekly publishing task runs it for every new episode on YouTube.

## Hosting
Cloudflare Pages, connected to the GitHub repo. Every commit to `main` deploys in about a minute.
`/join` uses the same Cloudflare secrets as `/subscribe`: `BEEHIIV_API_KEY` and `BEEHIIV_PUBLICATION_ID`.

## Note
Figures in the family hub are educational estimates using virtual money. Not financial advice.
