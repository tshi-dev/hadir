<p align="center"><img src="docs/img/cover.svg" alt="Hadir: order-ahead that starts when you are about to arrive"></p>

**Order-ahead that starts when you are about to arrive. Curbside without a phone call. Points that live in your wallet. The pager is your lock screen.**

A proposal for cafés and quick-service restaurants in Saudi Arabia. Status: idea and plan, no code yet. Everything is in [PLAN.md](PLAN.md).

## The problem

Every café app in Saudi Arabia already has order-ahead, loyalty points and notifications. They all share the same three failures:

1. **The order fires when you pay, not when you arrive.** The latte sits for ten minutes, or the barista has not started when you walk in.
2. **Curbside means calling the café** and describing your car.
3. **App orders bury the walk-in queue** at 8am, so kitchens quietly hate order-ahead.

Starbucks KSA, Barn's, Kyan, Drinkit and Foodics Online all ship order-ahead. None of them times the order to the customer's arrival and the bar's current load. That is the one thing this plan builds that nobody sells.

<img src="docs/img/timeline.svg" alt="Today the order fires at payment and is held 13 minutes. Hadir fires it at arrival minus prep time and holds it 30 seconds.">

## The idea

| Piece | What it does |
|---|---|
| **Timing engine** | Fires each order at `arrival time − learned prep time − buffer`, with a cap on orders per five-minute slot so walk-ins are protected. Prep times are learned per item, per café, per hour from real kitchen data. |
| **Curbside protocol** | Numbered bays with a QR sign. Scan equals "I'm in bay 4". Car saved once. Zero calls. |
| **Zero-install ordering** | QR to web page to Apple Pay to WhatsApp pager. Points go into Apple and Google Wallet. The native app is for regulars only. |
| **Lock-screen pager** | iOS Live Activities and Dynamic Island, Android 16 Live Updates, WhatsApp as the always-on fallback. Two-way: "running 5 minutes late", "hold my order". |
| **Built for KSA** | Pause or shift around prayer times per store, Ramadan mode, Arabic as the source language of the UI, no email anywhere. |
| **Sits beside Foodics** | The café keeps its POS. We sync the menu, push orders in, read status back. Foodics issues the ZATCA invoice. We are never in the money path. |

## What it looks like

<table><tr><td width="50%" valign="top"><img src="docs/img/customer-status.svg" alt="Customer status screen: order code, state word, countdown, bay number, I have arrived button" width="360"></td><td width="50%" valign="top"><img src="docs/img/wallet-pass.svg" alt="Wallet pass: balance, tier, nearest store, reward, scannable code" width="320"></td></tr></table>
<table><tr><td width="50%" valign="top"><img src="docs/img/bay-sign.svg" alt="Curbside bay sign: the bay number, a QR code, scan from your car" width="300"></td><td width="50%" valign="top"><img src="docs/img/staff-queue.svg" alt="Staff tablet: the queue on the right, the bay board on the left"></td></tr></table>

The design direction is a departure board, not a dashboard: big numbers, typographic status, hard edges, one green. The bay sign is the most-seen piece of UI the product has.

## How it works

<img src="docs/img/lifecycle.svg" alt="Order lifecycle: draft, paid, scheduled, fired, preparing, ready, handed, with cancelled, refunded and no_show branches">

<img src="docs/img/architecture.svg" alt="System shape: four clients, one API service, Postgres and pg-boss, five integrations">

<img src="docs/img/erd.svg" alt="Data model: tenancy, menu, global customers, orders as an event log, loyalty as a ledger">

## What is in the plan

| Section | Decides |
|---|---|
| [Where it is based](PLAN.md#1-where-it-is-based) | Riyadh first, in-Kingdom servers, Saudi LLC, the team |
| [Business](PLAN.md#4-business) | Who pays, 349 SAR per branch per month plus 1% per order, why Foodics is channel and risk at once, the legal lines (ZATCA, PDPL, SAMA) |
| [Product](PLAN.md#5-product) | Three surfaces (customer, staff, owner), the order lifecycle, four releases, what we refuse to build |
| [System](PLAN.md#6-system) | One TypeScript service on Postgres, every integration, the timing engine in detail |
| [Database](PLAN.md#7-database) | Full Postgres DDL: orders as an event log, loyalty as a ledger, row-level security per brand |
| [Design](PLAN.md#8-design) | "The board": a departure board, not a dashboard. IBM Plex Sans Arabic, two neutrals, one green, fourteen components |
| [Open source](PLAN.md#9-open-source-borrow-fork-avoid) | What to use as a library, what to read for ideas, what to avoid, with links |
| [Roadmap](PLAN.md#10-roadmap-12-months) | A four-week validation gate before any code, then four phases over twelve months |

## Before any code: the gate

Nothing gets built until four cheap tests pass, under 7,000 SAR in total:

1. **Incumbent audit.** Place pickup orders on ten target cafés' live Foodics pages and in the Starbucks KSA app. Write down what curbside, check-in and scheduled release actually do today.
2. **Fifteen owner interviews.** Car orders per day, how they learn a customer arrived, drinks remade last week, who runs to cars at peak, what they would pay.
3. **Stopwatch at three cafés**, two morning and two evening peaks each: order, ready, arrival, handoff, calls, remakes, walk-in wait, bay occupancy.
4. **Manual pilot at two branches.** No software. The customer sends an ETA on WhatsApp and a person fires the ticket by hand. Alternate shifts with and without.

If holding time and customer wait both drop without hurting walk-ins, the plan stands. If not, the timing engine has no buyer and the rest is a crowded loyalty business.

## Fixed decisions

1. Foodics-integrated first. Standalone mode comes later because it drags in ZATCA invoicing.
2. No prepaid wallet, ever. SAMA requires a licensed bank to operate stored value. Points are not money.
3. No app required to order.
4. TypeScript everywhere, Postgres only. No Redis, no microservices until a measured bottleneck says so.
5. Arabic is the source language of the UI. English is the translation.

## On the name and the mark

<img src="docs/img/logo.svg" alt="Hadir logo: a square for the bay, a line for the approach, a dot for the arrival" width="360">

The mark is the bay (a square), the approach (a line) and the moment of arrival (a dot). حاضر is what a Saudi says for "I'm here" and for "at your service, done". Those are the two moments this product owns. It is a working name: trademark (SAIP) and `.sa` availability have not been checked.

## Status and contact

Proposal stage. Looking for pilot cafés in Riyadh with marked parking bays and Foodics. Open an issue or reach the author through GitHub.
