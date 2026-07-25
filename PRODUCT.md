# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

**Primary:** anyone who finds the site — it is intended to be publicly
reachable, so visitors arrive cold and unaccompanied. They range from people
fluent in prediction markets to strangers who do not know what an arbitrage
is. The owner is also a daily user and the most demanding one.

**The two situations that matter:**

1. **The glance** (99% of visits) — "is there anything worth my attention
   right now?" Answered in seconds, usually with "no", and that answer must
   still feel trustworthy rather than broken.
2. **The fire drill** (rare, decisive) — a real edge exists and will vanish
   in seconds. The visitor must go from arriving to placing two orders on two
   different venues with no thinking-time spent on the interface.

## Product Purpose

Track pricing inefficiencies between Polymarket and Kalshi in real time and
surface the moments when buying YES on one venue and NO on the other costs
less than the $1 the pair pays at resolution.

Success is: a visitor can tell at a glance whether money is on the table,
and when it is, can act on both venues before the edge disappears — without
being misled about how real that edge is.

## Positioning

Post-fee and honest, rather than a spread screenshot. ArbBot computes the
*all-in* cost of both legs — including Kalshi's taker fee and a slippage
buffer — instead of quoting a raw price gap, and it publishes the reasons an
apparent edge is usually not real: unverified pair matching, thin books,
edges that have sat unclaimed too long, and markets about to close. It also
accumulates its own per-minute record, so its claims can eventually be
checked against what actually happened instead of asserted.

## Operating Context

- **Two venues with different mechanics.** Polymarket: crypto (USDC on
  Polygon), CLOB order books, no taker fee. Kalshi: regulated, USD,
  brokerage-style, taker fee ≈ 0.07 · P · (1 − P) per contract.
- **Capital is split** across a crypto wallet and a brokerage-style account;
  rebalancing between them is slow, which constrains acting on any edge.
- **Real post-fee edges are rare, small, and short-lived** — often seconds.
  Sophisticated firms run the same strategy faster.
- **Both venues' market-data APIs are free and public** — no key, no account,
  no per-request cost. Only rate limits constrain scan frequency.
- **Jurisdiction and eligibility vary by visitor;** Polymarket restricts US
  access. Users are responsible for their own eligibility.

## Capabilities and Constraints

- **Discovery:** fuzzy-matches roughly 2,000 Polymarket against 8,000 Kalshi
  markets every 30 minutes, across all categories. Guards: close-date window,
  a name-conflict check (rejects "Netanyahu" ↔ "Bennett"-style false pairs),
  and a per-series cap so one event family cannot crowd out the list.
- **Pairs are auto-matched by title similarity and are NOT verified.** Two
  similarly titled markets can resolve on different rules, sources, or dates.
  This is the central risk of the entire product and must never be softened
  or hidden in any future design.
- **Scanning:** batched endpoints make a full rescan ~3 HTTP requests, polled
  every 5 seconds.
- **Read-only today.** The hosted site never places orders and holds no
  credentials or keys. **OPEN DECISION:** whether it should ever execute
  trades is undecided; until decided, read-only is the constraint. Choosing
  execution later would introduce credentials, authentication, confirmation
  flows, and far stricter safety requirements.
- **History:** per-minute price samples, opportunity episodes, and a best-edge
  series, exportable as CSV. SQLite locally; Postgres when `DATABASE_URL` is
  set. The free hosting tier's disk is ephemeral, so durable cloud history
  requires the external database.
- **Hosting:** free tier sleeps after ~15 idle minutes and wakes in ~30–60s;
  a scheduled keep-alive currently prevents that.
- **Predictive models are documented baselines on live public inputs**
  (ClubElo, MLB StatsAPI, ESPN standings) — Elo, Bill James log5, Pythagorean
  expectation, blended in log-odds. They carry no injury, lineup, starting
  pitcher, or rest information. Golf is deliberately absent because no free
  machine-readable strokes-gained source exists.
- **Terminology in use:** edge, cost/$1, depth, combo, leg, episode,
  consensus, +EV, arb.

## Brand Commitments

- **Name:** ArbBot, set lowercase as `arbbot` in the wordmark, with
  "poly ⇄ kalshi" as the descriptor.
- **Voice:** plain, anti-hype, and willing to say "no arbs right now, that's
  normal." It names its own failure modes out loud rather than being talked
  into confidence it has not earned.
- **Existing properties:** repository `github.com/iwjung55/arb-bot`, deployed
  at `poly-kalshi-tracker.onrender.com`.

## Evidence on Hand

- **Real live market data** from both venues, refreshed continuously — the
  numbers on the site are genuine, not sample data.
- **A growing first-party data book:** per-minute price samples and logged
  opportunity episodes with peak edge and duration, exported at
  `/export.csv`.
- **Live third-party feeds** behind the models: ClubElo ratings, MLB
  StatsAPI standings, ESPN NBA standings.

**Absences future work must not fabricate:** there are no testimonials, no
users besides the owner, no track record, no realized profit-and-loss, and no
measured returns. No trade has been placed through this site. Any "results",
"users", "accuracy", or performance claim would be invented.

## Product Principles

1. **Honesty outranks excitement.** Every number ships with the caveat that
   makes it interpretable. A caveat that would reduce a visitor's confidence
   is exactly the one that must be shown.
2. **The fire drill is the real test.** The design succeeds or fails on how
   fast someone can go from arriving to two placed orders, not on how the
   idle state looks.
3. **An honest "nothing right now" beats a manufactured opportunity.** The
   empty state is the most frequent state and must read as working, not
   broken.
4. **The data book is the long game.** Accumulated first-party history is
   what could eventually turn opinions about this strategy into evidence.
5. **Free and public inputs only.** No paid feeds, no credentials, no data
   the visitor could not verify themselves.

## Accessibility & Inclusion

Visitors arrive cold and without context, so domain jargon must be
self-explaining at the point of use rather than assumed. No specific
conformance standard has been established for this project yet.
