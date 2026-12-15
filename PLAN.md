# Hadir (حاضر): order-ahead, curbside pickup, loyalty and a phone pager for cafés in Saudi Arabia

Single-file plan. Everything is here: the business, the product, the system, the database, the design, the open-source research and the 12-month roadmap.

**Thesis in one line:** the order starts when the customer is *about to arrive*, not when they tap "pay". Loyalty, the pager and curbside all hang off that.

## Contents

1. [Where it is based](#1-where-it-is-based)
2. [The idea on one page](#2-the-idea-on-one-page)
3. [Fixed decisions](#3-fixed-decisions)
4. [Business](#4-business)
5. [Product](#5-product)
6. [System](#6-system)
7. [Database](#7-database)
8. [Design](#8-design)
9. [Open source: borrow, fork, avoid](#9-open-source-borrow-fork-avoid)
10. [Roadmap](#10-roadmap-12-months)

---

## 1. Where it is based

| What | Where | Why |
|---|---|---|
| **Company** | Saudi LLC, Riyadh | Needed for Moyasar, Foodics partner program, ZATCA, PDPL registration. Without a CR nothing else opens |
| **First market** | Riyadh: independent specialty cafés with parking, 1–5 branches, already on Foodics | Car-bound customers, regulars, owners who all know each other, no in-house engineering |
| **Second market** | Jeddah, then Eastern Province | Same café culture; expand only after the Riyadh pilot numbers hold |
| **Data / servers** | In-Kingdom: GCP `me-central2` (Dammam) or Oracle Cloud Riyadh/Jeddah: pick one and get PDPL data-residency confirmation in writing | PDPL favours local data; café owners ask "where is my customers' data" |
| **Payments** | Moyasar (Riyadh) primary, Tap secondary | mada + Apple Pay + hosted fields; both Saudi-licensed |
| **POS we sit beside** | Foodics | The dominant café POS in KSA; its marketplace is the sales channel |
| **Customer channel** | WhatsApp (Meta Cloud API) + push; no email | How KSA customers actually communicate |
| **Team** | Riyadh; you + one senior full-stack + a part-time designer; third engineer at month 6 | Sell on a tablet in the café at 3pm; remote doesn't work for that |

## 2. The idea on one page

<img src="docs/img/timeline.svg" alt="Today vs Hadir: when the order reaches the bar">

**The three things you listed**, loyalty points, order-ahead with pickup/curbside, and a phone pager, are the *minimum* every café app in KSA already has. They are table stakes, not the product.

**What is broken today** (and what we fix):

| Broken | Fix |
|---|---|
| Order-ahead fires the order the moment you pay → latte sits 10 minutes, or isn't started when you walk in | **Timing engine:** fire the order at `arrive_at − prep_time − buffer`, learned per item per café per hour from real kitchen data |
| App orders bury walk-ins at 8am; kitchens hate order-ahead | **Slot capacity:** max N order-ahead per 5-minute window; the customer is offered the next slot |
| Curbside = call the café and describe your car | **Spot protocol:** numbered spots with a QR; scan = "I'm in spot 4". Car saved once. Zero calls |
| Nobody installs one app per café | **Zero-install:** QR → web page → Apple Pay → WhatsApp pager. Points live in Apple/Google Wallet. The native app is for regulars only |
| Pager hardware dies; push notifications get buried | **Lock-screen pager:** iOS Live Activities / Dynamic Island, Android 16 Live Updates, WhatsApp as the always-on fallback. Two-way: "running 5 min late", "hold my order" |
| Apps ignore prayer and Ramadan | **Built in, not a plugin:** pause or shift around adhan per store (Umm al-Qura), Ramadan mode as a date switch |
| Loyalty just burns margin | **Off-peak multipliers** move demand; points earned on hand-off (no points for no-shows); one-tap "your usual" |
| Every vendor wants the café to switch POS | **Foodics stays.** We connect, sync the menu, push orders in, read status back. Foodics issues the ZATCA invoice |

**Who pays:** the café owner. 349 SAR/branch/month + 1% per order (hypothesis). The sale is outcomes: walk-in wait time, no-shows, repeat rate: not features.

**What we never build:** delivery, dine-in, reservations, inventory, a chatbot, a prepaid wallet (SAMA requires a bank), email.

## 3. Fixed decisions

Don't reopen without a reason.

1. **Foodics-integrated first.** v1 does not replace the POS. Standalone mode (we are the POS) is Phase 3 because it drags in ZATCA invoicing.
2. **No prepaid wallet / stored money.** SAMA requires a licensed bank as operator. Points are not money and never convert to cash.
3. **No app required to order.** QR → web page → pay → WhatsApp/web-push pager. The native app is for regulars (Live Activities, Wallet, saved car, one-tap reorder).
4. **One language for the whole codebase:** TypeScript. Postgres is the only database. No Redis, no Kafka, no microservices until a measured bottleneck says so.
5. **Arabic is the source language of the UI.** English is the translation.
6. **Name:** not chosen. `Hadir` is the placeholder. Short, works in Arabic and Latin, not a generic word another café app uses, trademark-checked (SAIP) and `.sa` available before any public use.

---
## 4. Business

### The problem, stated by the people who have it

**Customer:** "I ordered ahead and the latte sat for ten minutes" / "I ordered ahead and they hadn't started" / "I don't want another app for one café" / "Curbside means calling the shop and describing my car."

**Café owner:** "App orders bury my walk-ins at 8am" / "Foodics Online is a menu with a pay button, it doesn't know when the customer will arrive" / "Every loyalty vendor wants me to switch POS" / "I'm paying 20–30% to delivery aggregators for customers who live 3 km away."

**Staff:** "Which car is order 47?" / "The pager batteries are dead again."

### What exists today in KSA (benchmarks, not competitors in the strict sense)

| Who | What they ship | Gap we exploit |
|---|---|---|
| Starbucks KSA app | "Starbucks Pickup": order and pay ahead for Rewards members, in the app since ~April 2025 (starbucks.sa; App Store release notes) | Customers now know order-ahead. It is one brand's app, fires on payment, and is not for sale to independents |
| Barn's / Kyan apps (built on `cloud.cofe`, a white-label app vendor) | Pickup, curbside, delivery, tiered points, QR scanned at till | Per-brand app; no timing logic; curbside is "call us" |
| Drinkit | App ordering, "smart pickup areas", slot pickup | Single-brand, not a platform |
| Foodics Online + Foodics Loyalty | Menu + pay + basic points, native to the POS the café already has | No arrival-aware timing, no curbside flow, no pager, no cross-café wallet |
| Leap (Riyadh), Kaffeen (Dammam, 2018, closed) | Multi-café coffee pre-ordering apps, the closest precedent to a platform play | Kaffeen is gone; Leap's status and timing logic to verify. Both are consumer marketplaces, not a layer the café owns |
| LoyaltyPass / Niqati / Watily | Wallet-pass stamp cards for small cafés | Loyalty only; no ordering |

**The wedge is one thing: releasing the order to the bar based on the customer's arrival and the bar's load.** Nobody above documents that. Curbside-without-a-call is a supporting feature, not a wedge: Foodics may already ship an "I have arrived" flow (reported, not confirmed: check it on a live café account before writing a line of curbside code). Order-ahead, points and notifications are table stakes that anyone can copy.

### Customer segments (in order of attack)

1. **Independent specialty cafés with parking, 1–5 branches, already on Foodics.** Riyadh first. They have regulars, a car-bound customer base, and no engineering. This is the ICP.
2. **Regional chains, 5–30 branches** (the Barn's/Kyan tier). They have an app already; we sell the timing engine + curbside + Foodics sync as a layer, or replace a white-label app that nobody updates.
3. **Non-café QSR with curbside** (shawarma, juice, bakeries). Same mechanics, later.

Explicitly not: full-service restaurants, delivery-only kitchens, anyone wanting us to replace Foodics in year one.

### Revenue model (hypothesis: validate in pilot)

| Line | Price | Note |
|---|---|---|
| Platform fee | 349 SAR / branch / month | Flat. Includes ordering, curbside, pager, loyalty, dashboard |
| Order fee | 1.0% of order value | Invoiced monthly from the order count. Never deducted from the payment: the café's money goes straight to the café (see Payments below) |
| Onboarding | 0 | We do it on site in the pilot; later a self-serve wizard |
| Chain tier | custom | Multi-branch, SSO, API access, white-label app |

Why this and not pure percentage: café owners in KSA have been burned by aggregator percentages. A flat line they can forecast plus a small per-order line reads as fair. Why not pure flat: usage-aligned revenue funds payment and push costs.

**Sanity check:** a branch doing 60 app orders/day at 28 SAR average = ~50k SAR/month through us → 500 SAR order fee + 349 platform = ~850 SAR/month/branch. 100 branches ≈ 85k SAR MRR. That pays a small team; it does not make a venture story until branch count is in the thousands or the cross-café wallet (Phase 4) exists.

### Go-to-market

- **Pilot (months 1–4):** 5 cafés in Riyadh, free, on-site installation, we reimburse their gateway fees. Goal is not revenue, it's prep-time data and a case study with real numbers ("walk-in wait time down X%, order-ahead share Y%").
- **Foodics Marketplace listing** once the integration is certified. This is the channel; Foodics' sales team meets every café in the country.
- **Owner-to-owner referral:** one month free per referred branch. Café owners in Riyadh all know each other.
- **No paid ads in year one.** The product is sold on a tablet in the café at 3pm when the owner is free.

### Competitive risk, honestly

**Foodics builds this.** They have the POS, the payment rail, and the sales team. Mitigation: (a) be live in their marketplace before they prioritise it, (b) the timing engine needs months of per-item prep-time data per café, which is a data moat only if we collect it first, (c) be a good partner, not a threat: we increase their GMV.

**Cloud.cofe-style white-label vendors add timing.** Mitigation: they sell apps; we sell outcomes to owners (walk-in wait, no-shows). Different buyer conversation.

**Customers won't change behaviour.** Real risk. Mitigation: web ordering with zero install, and the loyalty points land in the pass they already have in Apple Wallet.

### Legal and compliance lines

| Area | Rule | What we do |
|---|---|---|
| **ZATCA e-invoicing (Phase 2)** | Every B2C sale needs a simplified invoice with QR, XML (UBL 2.1), crypto stamp, reported within 24h | **Foodics issues the invoice** in v1; we send the order into Foodics, Foodics closes it. We never issue invoices until Phase 3 (standalone) and then via a certified provider, not our own signer |
| **PDPL (Personal Data Protection Law)** | Consent, purpose limitation, data residency preferences, breach notification | Data in-Kingdom (GCP Dammam `me-central2` or Oracle Riyadh/Jeddah: pick one, verify PDPL-fit in writing). Car plate stored only with consent, deletable in one tap. Location used only for ETA, never stored as a trail |
| **SAMA prepaid / stored value** | Closed-loop stored value needs a bank as operator; non-reloadable ≤400 SAR has lighter KYC | **No wallet, no top-up, no gift cards** in-house. Points are promotional, non-transferable, non-redeemable for cash, expire. Gift cards later only through a licensed issuer |
| **Payments** | mada is mandatory for KSA cards; Apple Pay widely used | **We are never in the money path.** Each café is the merchant of record on its own gateway account (Moyasar/Tap, or Foodics' own online payments); funds settle to the café. Collecting for cafés and paying them out is settlement, a SAMA-licensed activity. We are a technical provider only. Never touch card data (hosted fields / Apple Pay tokens) |
| **Commercial registration** | Needed for Moyasar, Foodics partner program, ZATCA | Saudi LLC + CR in Phase 0, before the first paid order. Foreign founders need a MISA licence first |
| **Consumer protection** | Clear cancellation/refund rules | Refund path through the gateway; owner sets a cancellation window (default: free until the order is fired to the kitchen) |

### Key numbers to collect in the pilot (these are the business)

1. Order-ahead share of total orders per branch (target: 15% in 60 days)
2. **Holding time** (ready → handed) and **customer wait** (arrived → handed), reported separately. Target: both medians < 3 min. One number alone is gameable: firing late shrinks holding and grows the wait
3. Avoidable curbside phone calls per 100 curbside orders (baseline first, then the drop)
4. No-show rate on order-ahead
5. Repeat rate 30 days, same customers before vs after joining. Not members vs non-members: members are self-selected regulars
6. Walk-in queue time at peak before/after

---

## 5. Product

### Three surfaces

<table><tr><td width="50%" valign="top"><img src="docs/img/customer-status.svg" alt="Customer status screen" width="360"></td><td width="50%" valign="top"><img src="docs/img/staff-queue.svg" alt="Staff tablet"></td></tr></table>

| Surface | Who | Where | Why that form |
|---|---|---|---|
| **Customer web** (`order.hadir.sa/<café>`) | Anyone with a phone | Mobile web, PWA-installable | Zero install; reached by QR on the table, window, parking spot, receipt |
| **Customer app** (iOS + Android) | Regulars | Expo / React Native | Needed for Live Activities, Android Live Updates, geofence arrival, Apple/Google Wallet pass that updates itself |
| **Staff** (`staff.hadir.sa`) | Barista, runner, manager | Web, tablet-sized, works on the café's existing iPad | Install nothing, log in with a 4-digit PIN per staff member |
| **Owner** (`app.hadir.sa`) | Owner / ops lead | Web, desktop + mobile | Menu sync, timing settings, loyalty rules, numbers |

The customer web and app share one codebase for screens (React), so a feature ships to both.

### The order lifecycle (the spine of everything)

<img src="docs/img/lifecycle.svg" alt="Order lifecycle">

```
draft → paid → scheduled → fired → preparing → ready → handed | no_show | cancelled | refunded
```

- **paid**: money captured, invoice is Foodics' job once fired.
- **scheduled**: the timing engine has computed `fire_at` (when to send to the kitchen). Customer sees "we'll start it at 8:14 so it's ready when you arrive".
- **fired**: pushed into Foodics (appears on their KDS/printer) / our KDS in standalone mode.
- **preparing / ready**: comes back from Foodics webhooks or staff tap.
- **ready**: pager fires (Live Activity / Live Update / WhatsApp / web push).
- **handed**: staff taps "handed" (counter) or "delivered to car" (curbside). Points are earned *here*, not at payment: no points for no-shows.
- **no_show**: ready + N minutes (owner-set, default 20) with no hand-off. Owner decides refund policy.

Every transition is a row in `order_events`. The UI is a projection of that log.

### Release 1: Pilot (what we install in 5 cafés)

#### Customer
- Open café page via QR or link. Menu with modifiers, photos, prices incl. VAT.
- Pickup mode: **counter** or **curbside**. Curbside asks for car (plate, colour, model) once, then remembered (consent + one-tap delete).
- Pay: Apple Pay, mada, cards (Moyasar). Guest checkout with phone number only (OTP). No account creation screen: the phone number *is* the account.
- "When will you arrive?": three choices: **now** (~ASAP), **in X minutes**, **at a time**. The app variant can use location to refine this; the web variant never asks for location.
- Order status page that works on the lock screen as much as a web page can (web push on iOS ≥16.4 if installed to home screen; otherwise WhatsApp message on "ready").
- "I'm here" button → for curbside, scan the QR on the parking spot *or* type the spot number. That's the whole arrival protocol. No calls.
- Two-way: "running 5 min late" (pushes `arrive_at`, re-plans fire time if not yet fired) and "cancel" (free until fired).
- Loyalty: points earned on hand-off, balance on the status page, Add to Apple Wallet / Google Wallet. Redeem = pick a reward at checkout.
- Reorder "your usual" in one tap (last 3 orders, pinned at top).

#### Staff
- **Queue view**: cards ordered by `fire_at`, colour by state, big order code + customer first name + car if curbside. Ageing timer on every card.
- **Curbside board**: spots as a grid; arrived cars light up with their order. "Delivered" tap.
- **Fire now / hold** overrides (barista knows better than the engine; every override is logged and feeds the model).
- **Pause order-ahead** switch (prayer, rush, machine broke). Customers see "next available 8:40".
- Prep-time per item is learned from fired→ready timestamps automatically. Staff never fills a form.

#### Owner
- Connect Foodics (OAuth), choose branch, menu syncs. Items hidden in Foodics are hidden here.
- Set: pickup spots (count + QR print sheet), slot capacity (max orders per 5-min window), no-show window, cancellation window, prayer handling (pause / accept and shift), opening hours.
- Loyalty rules: points per SAR, tiers (optional), rewards list, expiry, double-points windows (off-peak).
- Dashboard: the six pilot numbers from [Business](#4-business), nothing else.

#### Prayer time (built-in, not a plugin)
- Prayer times computed locally (Umm al-Qura method) per store coordinates.
- Owner picks per store: **pause** (stop taking orders X min before adhan until Y min after) or **shift** (accept orders, show "ready after Asr", fire time moves).
- Customer-facing copy says it plainly: "نتوقف لصلاة العصر، طلبك بانتظارك ٣:٥٠".

#### Ramadan mode (a date-range switch, not a feature)
- Store hours flip, iftar/suhoor pre-order windows, slot capacity raised for the 10 minutes before iftar. Owner enables once a year.

### Release 2: Native app + the pager done right
- iOS Live Activity: starts at payment (push-to-start via APNs, iOS 17.2+), shows countdown to ready, spot number, "I'm here" button in the Dynamic Island.
- Android 16 Live Updates (`ProgressStyle`, promoted notification, status-bar chip). Pre-16: ongoing notification.
- Geofence arrival: app detects arrival at the store radius; curbside still needs the spot (QR or number).
- Wallet passes update balance on hand-off (Apple pass web service + Google Wallet objects API).
- Group order: one link, friends add drinks, one person pays, one pickup.

### Release 3: Standalone mode
- Cafés not on Foodics: our KDS (web, tablet), ticket printer (ESC/POS over LAN), and **ZATCA simplified invoices via a certified e-invoicing provider** (we do not build the signer).
- Plate recognition camera at curbside (premium; one vendor camera, we consume its webhook).

### Release 4: Network
- One customer identity across cafés. Each café keeps its own points; the customer has one wallet pass showing all of them. "Cafés near you with a reward waiting."
- Owner-side: benchmark against anonymised peers (your holding time and customer wait vs city median).

### Things we are not building (so nobody asks)
- Delivery. Aggregators do it; we're the anti-aggregator for the 3-km customer.
- Table reservation / dine-in ordering. Different product.
- Inventory, HR, accounting. Foodics' job.
- A chatbot. The whole point is fewer taps, not a conversation.
- Our own payment wallet / stored value (SAMA).
- Email anything. Phone number + WhatsApp + push is how KSA works.

---

## 6. System

### Shape

<img src="docs/img/architecture.svg" alt="System shape">

```
                 ┌────────────────────────────────────────────┐
  Customer web ──┤                                            │
  Customer app ──┤   API  (TypeScript, one service)           │── Postgres (only store)
  Staff web    ──┤   HTTP + WebSocket (per-store channel)     │── pg-boss (jobs, on Postgres)
  Owner web    ──┤                                            │
                 └──┬────────┬─────────┬──────────┬───────────┘
                    │        │         │          │
                 Foodics  Moyasar   APNs/FCM   WhatsApp Cloud API
                 (menu,   (pay,     (push,     (pager fallback,
                  orders,  refund,   Live       OTP)
                  status)  webhook)  Activity)
                                        │
                              Apple Wallet web service
                              Google Wallet objects API
```

One deployable service. Modules inside it, not services across a network. Split only when a module has a measured different scaling need (the WebSocket fan-out is the first candidate, maybe at ~500 stores).

### Stack (decided)

| Layer | Choice | Why this and not the alternatives |
|---|---|---|
| Language | TypeScript everywhere | One hiring profile, shared types from DB to screen |
| API | Node 22 + Fastify + Drizzle ORM | Fastify: fast, boring, typed. Drizzle: SQL you can read, migrations as SQL files, no magic |
| DB | PostgreSQL 16 | Ledger, JSONB for modifiers snapshot, LISTEN/NOTIFY for realtime, `pg_cron` not needed because pg-boss |
| Jobs | pg-boss | Scheduled "fire order at T", retries, no Redis to run |
| Realtime | WebSocket from the API, fed by `NOTIFY` on `order_events` | Staff tablets need sub-second; no Pusher bill |
| Web apps | Next.js (customer, staff, owner as three apps in one monorepo) | SSR for the QR landing (fast first paint on café wifi), one component library |
| Mobile | Expo (React Native) with a small native module for ActivityKit + Android Live Updates | Shares screens with web via `react-native-web`; the native bits are < 500 lines each |
| Auth | Phone OTP (WhatsApp first, SMS fallback) for customers; email + password + TOTP for owners; 4-digit PIN per staff inside an owner session | Nobody in KSA wants email for a coffee |
| Payments | The café's own Moyasar or Tap account, connected per brand | mada + Apple Pay + hosted fields; both have webhooks. We hold API keys, never funds |
| Hosting | GCP `me-central2` (Dammam) or Oracle Riyadh; Cloud Run for the API, Cloud SQL Postgres, Cloudflare in front | In-Kingdom for PDPL; Cloud Run keeps ops at zero until it doesn't |
| Monorepo | pnpm + Turborepo | `apps/{api,web-customer,web-staff,web-owner,mobile}`, `packages/{db,domain,ui,i18n}` |

### Multi-tenancy

- `brand` (the company) → `store` (the branch). Everything hangs off `store_id`; brand-level only for menu templates, loyalty rules, owner users.
- **Postgres Row-Level Security** on every tenant table, with `SET LOCAL app.brand_id` per request. Belt and braces with application-level checks. One leaked query across brands is a company-ending event; RLS makes it structurally hard.
- Customers are **global** (one phone number = one person across all brands) from day one, even though the cross-café wallet is Phase 4. Retrofitting this is the single most painful migration in this category; do it now.

### The timing engine (the thing that is ours)

Inputs per order: `arrive_at` (customer's intent, updated by taps/geofence), items, store load.

```
prep_estimate(order) = max over items of p90_prep(item, store, hour_bucket)
                       + queue_penalty(open_fired_orders_at_store)
fire_at              = arrive_at − prep_estimate − handoff_buffer (default 90s)
```

- `p90_prep(item, store, hour_bucket)` is learned from `order_events` (fired→ready) per item per store per hour-of-day bucket. Seed with brand defaults (espresso 90s, pour-over 240s, sandwich 300s…). Use p90 not mean: late is worse than early for a coffee, but not by much, so p90 with the buffer is the right side of the trade.
- `queue_penalty` is a simple step: +20s per already-fired-not-ready order beyond N (N = owner's "baristas on shift", default 2). Replace with something smarter only when the pilot data says the step is wrong.
- **Slot capacity**: `max_orders_per_5min` per store. If the slot at `arrive_at` is full, offer the next one. This is what makes kitchens trust order-ahead.
- Re-planning: any change to `arrive_at` before `fired` reschedules the pg-boss job. After `fired`, nothing moves; the customer is told "already being made".
- Arrival signals, in order of trust: staff tap > spot QR scan > "I'm here" tap > geofence enter > `arrive_at` timer. Each is an `arrival_signal` row; the order's `arrived_at` is the earliest trusted one.
- Every staff override ("fire now", "hold") is a labelled data point. The model is a SQL view over `order_events` in the pilot. A real model is a Phase 4 luxury.

### Foodics integration (v1 is nothing without it)

- OAuth connect per brand; store branch mapping.
- **Menu**: pull categories/products/modifiers/prices nightly + on webhook; store as our `menu_item` with `pos_ref`. We never edit the menu; Foodics is the source.
- **Orders**: on `fired`, `POST` the order into Foodics as a pickup order with the customer name/phone and our order code in the reference field. Foodics prints/KDS-displays it like any online order.
- **Status back**: Foodics order-status webhooks → `order_events` (preparing/ready/closed). If a café has no KDS and status never comes back, staff tap "ready" in our staff app and we close the order in Foodics.
- **Invoice**: Foodics issues the ZATCA invoice. We store its reference and show the QR on our status page.
- Sandbox exists per the API directory listing; get partner credentials early: this is on the critical path and it is a human process, not a code one. *The Foodics developer docs did not surface in search; confirm the exact endpoints and webhook list against their portal before writing the adapter.*

### Pager (the "bijer")

| Channel | When | Mechanism |
|---|---|---|
| iOS Live Activity | App users, iOS 17.2+ | Push-to-start token registered on login; APNs `liveactivity` push on each state change; ends on `handed` |
| Android Live Update | App users, Android 16+ | `Notification.ProgressStyle`, `POST_PROMOTED_NOTIFICATIONS`, FCM data message → local update |
| Ongoing notification | Android < 16 | Same FCM path, plain ongoing notification |
| Web push | Web users who installed to home screen (iOS ≥ 16.4) or any Android browser | VAPID; ask permission only *after* payment, with the reason |
| WhatsApp template | Web users without push; also sent to *everyone* on `ready` as the reliable channel | Meta Cloud API, pre-approved Arabic/English templates: `order_ready`, `curbside_on_way`, `otp` |
| SMS | WhatsApp delivery failed | Unifonic or Taqnyat |

Rule: `ready` always goes out on at least two channels. The customer who never sees it is a no-show, and no-shows are the business risk.

### Wallet passes

- Apple: generate `.pkpass` (loyalty style) with `@walletpass/pass-js`; implement the **pass web service** (register device, push update on balance change). Signing cert from Apple Developer.
- Google: Wallet Objects API, `LoyaltyClass` per brand, `LoyaltyObject` per customer, "Save to Google Wallet" JWT link; update object on balance change.
- Pass shows: balance, tier, nearest store, QR of the customer's loyalty code (for the till in cafés that still scan). Location-triggered on lock screen near the store (Apple `locations`, Google `locations`).

### Prayer times

- Compute locally with `adhan` (npm) using Umm al-Qura parameters and store lat/long. No external API on the hot path.
- Nightly job writes tomorrow's `prayer_window` rows per store (start, end, mode) from the owner's settings. The timing engine and the "accepting orders" check read those rows; nothing recomputes at request time.

### Security basics that are not optional

- Card data never touches us (Moyasar hosted fields / Apple Pay token).
- Webhooks (Moyasar, Foodics, WhatsApp) verified by signature, idempotent by provider event id.
- Staff PIN sessions are per device, expire nightly, show the staff name on every action in `order_events`.
- Plate numbers encrypted at rest with a per-brand key; shown to staff only while the order is active.
- Rate limit OTP per phone and per IP. OTP via WhatsApp first because SMS pumping fraud is a real cost.
- Audit log is `order_events` + `audit_log` for everything outside orders (settings, loyalty rule edits, refunds).

### Observability

- Structured logs to Cloud Logging. One dashboard: order volume, fire-job lag, webhook failures, pager delivery per channel, p50/p90 ready→handed.
- Sentry for the three web apps and the mobile app.
- Uptime check on the customer QR page per store. If the café's page is down at 7am, that's the only incident that matters.

---

## 7. Database

PostgreSQL 16. One schema `app`. Conventions: `uuid` primary keys (`gen_random_uuid()`), `timestamptz` everywhere, money as `integer` halalas (no floats, no `numeric`: 1 SAR = 100), text in Arabic + English as two columns, never a JSON blob for translatable fields. Soft delete only where legal retention needs it (`customer`), otherwise real deletes.

Rules that shape the schema:

1. **Orders are append-only in spirit.** State lives in `order.state`, history in `order_events`. The current state is always derivable from events.
2. **Loyalty is a ledger.** Never update a balance column; insert a ledger row and read `SUM`. A materialised balance on `loyalty_account` is a cache, refreshed by trigger, never written by application code.
3. **Snapshot what you sold.** `order_item` copies name and price at the time of purchase. Menu edits never change history.
4. **Customers are global, memberships are per brand.** One phone number, many loyalty accounts.
5. **RLS on everything with `brand_id`.**

### Entity map

<img src="docs/img/erd.svg" alt="Data model">

```
brand ─┬─ store ─┬─ pickup_spot
       │         ├─ prayer_window
       │         ├─ store_hours
       │         ├─ menu_item_availability
       │         └─ order ─┬─ order_item ─ order_item_modifier
       │                   ├─ order_event
       │                   ├─ payment
       │                   ├─ arrival_signal
       │                   └─ pager_delivery
       ├─ staff_user
       ├─ owner_user
       ├─ menu_category ─ menu_item ─ modifier_group ─ modifier
       ├─ loyalty_program ─┬─ loyalty_tier
       │                   ├─ loyalty_reward
       │                   └─ loyalty_account ─┬─ loyalty_ledger
       │                                       └─ wallet_pass
       └─ pos_connection

customer ─┬─ customer_vehicle
          ├─ customer_device   (push tokens, live-activity tokens)
          └─ loyalty_account

prep_time_sample (derived, per store/item/hour)
audit_log
webhook_inbox   (every inbound provider event, idempotency)
```

### DDL

```sql
create schema app;
set search_path = app;

-- ───────────────────────────── tenancy ─────────────────────────────
create table brand (
  id            uuid primary key default gen_random_uuid(),
  slug          text not null unique,                -- url: order.hadir.sa/<slug>
  name_ar       text not null,
  name_en       text not null,
  cr_number     text,                                -- commercial registration
  vat_number    text,
  created_at    timestamptz not null default now()
);

create table store (
  id            uuid primary key default gen_random_uuid(),
  brand_id      uuid not null references brand(id),
  slug          text not null,
  name_ar       text not null,
  name_en       text not null,
  lat           double precision not null,
  lng           double precision not null,
  geofence_m    integer not null default 150,
  timezone      text not null default 'Asia/Riyadh',
  -- timing engine knobs (owner-set)
  max_orders_per_5min  integer not null default 8,
  baristas_on_shift    integer not null default 2,
  handoff_buffer_s     integer not null default 90,
  no_show_after_s      integer not null default 1200,
  cancel_until         text not null default 'fired'
                       check (cancel_until in ('paid','scheduled','fired')),
  prayer_mode   text not null default 'shift'
                check (prayer_mode in ('off','pause','shift')),
  prayer_before_s integer not null default 300,
  prayer_after_s  integer not null default 900,
  accepting     boolean not null default true,       -- staff "pause" switch
  created_at    timestamptz not null default now(),
  unique (brand_id, slug)
);

create table store_hours (
  store_id  uuid not null references store(id) on delete cascade,
  dow       smallint not null check (dow between 0 and 6),
  opens     time not null,
  closes    time not null,                            -- may be < opens (crosses midnight)
  primary key (store_id, dow, opens)
);

create table prayer_window (                          -- written nightly by job
  store_id  uuid not null references store(id) on delete cascade,
  prayer    text not null check (prayer in ('fajr','dhuhr','asr','maghrib','isha')),
  adhan_at  timestamptz not null,
  pause_from timestamptz not null,
  pause_to   timestamptz not null,
  mode      text not null check (mode in ('pause','shift')),
  primary key (store_id, adhan_at)
);

create table pickup_spot (
  id        uuid primary key default gen_random_uuid(),
  store_id  uuid not null references store(id) on delete cascade,
  label     text not null,                            -- "4", "A2"
  qr_token  text not null unique,                     -- printed on the sign
  active    boolean not null default true,
  unique (store_id, label)
);

create table owner_user (
  id         uuid primary key default gen_random_uuid(),
  brand_id   uuid not null references brand(id),
  email      text not null unique,
  pw_hash    text not null,
  totp_secret text,
  role       text not null default 'owner' check (role in ('owner','manager','viewer')),
  created_at timestamptz not null default now()
);

create table staff_user (
  id         uuid primary key default gen_random_uuid(),
  store_id   uuid not null references store(id) on delete cascade,
  name       text not null,
  pin_hash   text not null,
  role       text not null default 'barista' check (role in ('barista','runner','manager')),
  active     boolean not null default true
);

create table pos_connection (
  brand_id     uuid primary key references brand(id),
  provider     text not null check (provider in ('foodics','none')),
  access_token text,                                  -- encrypted at app layer
  refresh_token text,
  expires_at   timestamptz,
  branch_map   jsonb not null default '{}',           -- {store_id: foodics_branch_id}
  last_sync_at timestamptz
);

-- ───────────────────────────── menu ─────────────────────────────
create table menu_category (
  id        uuid primary key default gen_random_uuid(),
  brand_id  uuid not null references brand(id),
  pos_ref   text,
  name_ar   text not null,
  name_en   text not null,
  sort      integer not null default 0
);

create table menu_item (
  id          uuid primary key default gen_random_uuid(),
  brand_id    uuid not null references brand(id),
  category_id uuid references menu_category(id),
  pos_ref     text,
  name_ar     text not null,
  name_en     text not null,
  desc_ar     text,
  desc_en     text,
  price_h     integer not null check (price_h >= 0),  -- halalas, VAT-inclusive
  image_url   text,
  default_prep_s integer not null default 120,        -- seed for the timing engine
  active      boolean not null default true,
  unique (brand_id, pos_ref)
);

create table menu_item_availability (                 -- per-store overrides
  store_id   uuid not null references store(id) on delete cascade,
  item_id    uuid not null references menu_item(id) on delete cascade,
  available  boolean not null default true,
  primary key (store_id, item_id)
);

create table modifier_group (
  id        uuid primary key default gen_random_uuid(),
  brand_id  uuid not null references brand(id),
  item_id   uuid not null references menu_item(id) on delete cascade,
  pos_ref   text,
  name_ar   text not null,
  name_en   text not null,
  min_pick  smallint not null default 0,
  max_pick  smallint not null default 1
);

create table modifier (
  id        uuid primary key default gen_random_uuid(),
  group_id  uuid not null references modifier_group(id) on delete cascade,
  pos_ref   text,
  name_ar   text not null,
  name_en   text not null,
  price_h   integer not null default 0,
  extra_prep_s integer not null default 0,
  sort      integer not null default 0
);

-- ───────────────────────────── customers ─────────────────────────────
create table customer (
  id          uuid primary key default gen_random_uuid(),
  phone_e164  text not null unique,                   -- the identity
  name        text,
  lang        text not null default 'ar' check (lang in ('ar','en')),
  consent_marketing boolean not null default false,
  consent_at  timestamptz,
  deleted_at  timestamptz,                            -- PDPL erasure keeps the row for order history, blanks PII
  created_at  timestamptz not null default now()
);

create table customer_vehicle (
  id          uuid primary key default gen_random_uuid(),
  customer_id uuid not null references customer(id) on delete cascade,
  plate_enc   bytea not null,                         -- encrypted
  plate_hint  text not null,                          -- last 2 chars, for staff "…47"
  colour      text not null,
  model       text,
  is_default  boolean not null default false
);

create table customer_device (
  id            uuid primary key default gen_random_uuid(),
  customer_id   uuid not null references customer(id) on delete cascade,
  platform      text not null check (platform in ('ios','android','web')),
  push_token    text,                                 -- APNs / FCM / web-push subscription json
  live_start_token text,                              -- ActivityKit push-to-start
  os_version    text,
  last_seen_at  timestamptz not null default now(),
  unique (customer_id, push_token)
);

-- ───────────────────────────── orders ─────────────────────────────
create type order_state as enum (
  'draft','paid','scheduled','fired','preparing','ready','handed','no_show','cancelled','refunded'
);
create type pickup_mode as enum ('counter','curbside');

create table "order" (
  id            uuid primary key default gen_random_uuid(),
  brand_id      uuid not null references brand(id),
  store_id      uuid not null references store(id),
  customer_id   uuid not null references customer(id),
  code          text not null,                        -- "A47", unique per store per day
  state         order_state not null default 'draft',
  mode          pickup_mode not null,
  vehicle_id    uuid references customer_vehicle(id),
  spot_id       uuid references pickup_spot(id),
  arrive_at     timestamptz not null,                 -- customer intent, updatable until fired
  fire_at       timestamptz,                          -- engine output
  prep_estimate_s integer,
  fired_at      timestamptz,
  ready_at      timestamptz,
  arrived_at    timestamptz,
  handed_at     timestamptz,
  subtotal_h    integer not null,
  discount_h    integer not null default 0,
  vat_h         integer not null,
  total_h       integer not null,
  reward_redemption_id bigint,                        -- fk to loyalty_ledger.id, added after loyalty tables
  pos_order_ref text,                                 -- Foodics order id
  invoice_ref   text,                                 -- ZATCA invoice reference from POS
  note          text,
  created_at    timestamptz not null default now(),
  unique (store_id, code, created_at)
);
create index on "order" (store_id, state, fire_at);
create index on "order" (customer_id, created_at desc);

create table order_item (
  id          uuid primary key default gen_random_uuid(),
  order_id    uuid not null references "order"(id) on delete cascade,
  item_id     uuid references menu_item(id),
  name_ar     text not null,                          -- snapshot
  name_en     text not null,
  qty         smallint not null check (qty > 0),
  unit_price_h integer not null,
  line_total_h integer not null,
  prep_s      integer not null                        -- estimate used at scheduling
);

create table order_item_modifier (
  order_item_id uuid not null references order_item(id) on delete cascade,
  modifier_id   uuid references modifier(id),
  name_ar       text not null,
  name_en       text not null,
  price_h       integer not null default 0,
  primary key (order_item_id, modifier_id)
);

create table order_event (                            -- the truth
  id          bigserial primary key,
  order_id    uuid not null references "order"(id) on delete cascade,
  at          timestamptz not null default now(),
  from_state  order_state,
  to_state    order_state not null,
  actor_type  text not null check (actor_type in ('customer','staff','system','pos','gateway')),
  actor_id    uuid,
  reason      text,                                   -- 'override:fire_now', 'webhook:foodics', ...
  data        jsonb
);
create index on order_event (order_id, at);

create table arrival_signal (
  id        bigserial primary key,
  order_id  uuid not null references "order"(id) on delete cascade,
  at        timestamptz not null default now(),
  source    text not null check (source in ('staff','spot_qr','tap','geofence','anpr','timer')),
  spot_id   uuid references pickup_spot(id),
  data      jsonb
);

create table payment (
  id            uuid primary key default gen_random_uuid(),
  order_id      uuid not null references "order"(id),
  provider      text not null check (provider in ('moyasar','tap')),
  provider_ref  text not null unique,
  method        text,                                 -- 'applepay','mada','visa'
  amount_h      integer not null,
  state         text not null check (state in ('initiated','authorized','captured','failed','refunded','partially_refunded')),
  refunded_h    integer not null default 0,
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now()
);

create table pager_delivery (
  id         bigserial primary key,
  order_id   uuid not null references "order"(id) on delete cascade,
  channel    text not null check (channel in ('live_activity','live_update','push','web_push','whatsapp','sms')),
  event      text not null,                           -- 'scheduled','ready','curbside_on_way'
  sent_at    timestamptz not null default now(),
  delivered  boolean,
  provider_ref text,
  error      text
);

-- ───────────────────────────── loyalty ─────────────────────────────
create table loyalty_program (
  brand_id        uuid primary key references brand(id),
  points_per_sar  numeric(6,2) not null default 1,    -- rule, not money
  earn_on         text not null default 'handed' check (earn_on in ('handed','paid')),
  expire_days     integer,                            -- null = never
  tiers_enabled   boolean not null default false,
  offpeak_multiplier numeric(4,2) not null default 1,
  offpeak_windows jsonb not null default '[]'          -- [{dow:[0..6], from:"15:00", to:"17:00"}]
);

create table loyalty_tier (
  id           uuid primary key default gen_random_uuid(),
  brand_id     uuid not null references brand(id),
  name_ar      text not null,
  name_en      text not null,
  min_points_12m integer not null,                    -- rolling 12-month earned
  multiplier   numeric(4,2) not null default 1,
  sort         smallint not null
);

create table loyalty_reward (
  id          uuid primary key default gen_random_uuid(),
  brand_id    uuid not null references brand(id),
  name_ar     text not null,
  name_en     text not null,
  cost_points integer not null check (cost_points > 0),
  kind        text not null check (kind in ('free_item','discount_h','percent')),
  item_id     uuid references menu_item(id),
  value       integer,                                -- halalas or percent
  active      boolean not null default true
);

create table loyalty_account (
  id           uuid primary key default gen_random_uuid(),
  brand_id     uuid not null references brand(id),
  customer_id  uuid not null references customer(id),
  code         text not null unique,                  -- scannable at till, in the wallet pass
  balance      integer not null default 0,            -- CACHE, trigger-maintained
  tier_id      uuid references loyalty_tier(id),
  created_at   timestamptz not null default now(),
  unique (brand_id, customer_id)
);

create table loyalty_ledger (
  id          bigserial primary key,
  account_id  uuid not null references loyalty_account(id),
  at          timestamptz not null default now(),
  delta       integer not null,                       -- +earn, -redeem, -expire, ±adjust
  kind        text not null check (kind in ('earn','redeem','expire','adjust','reverse')),
  order_id    uuid references "order"(id),
  reward_id   uuid references loyalty_reward(id),
  expires_at  timestamptz,                            -- for earn rows
  actor_id    uuid,
  note        text
);
create index on loyalty_ledger (account_id, at);

alter table "order" add constraint order_redemption_fk
  foreign key (reward_redemption_id) references loyalty_ledger(id);

create or replace function loyalty_balance_refresh() returns trigger language plpgsql as $$
begin
  update loyalty_account set balance = (
    select coalesce(sum(delta),0) from loyalty_ledger where account_id = new.account_id
  ) where id = new.account_id;
  return new;
end $$;
create trigger trg_loyalty_balance after insert on loyalty_ledger
  for each row execute function loyalty_balance_refresh();

create table wallet_pass (
  id            uuid primary key default gen_random_uuid(),
  account_id    uuid not null references loyalty_account(id) on delete cascade,
  platform      text not null check (platform in ('apple','google')),
  serial        text not null unique,                 -- apple serialNumber / google objectId
  device_token  text,                                 -- apple pushToken for pass updates
  registered_at timestamptz,
  last_pushed_at timestamptz
);

-- ───────────────────────────── derived + ops ─────────────────────────────
create table prep_time_sample (                       -- rebuilt nightly from order_event
  store_id   uuid not null references store(id) on delete cascade,
  item_id    uuid not null references menu_item(id) on delete cascade,
  hour_bucket smallint not null check (hour_bucket between 0 and 23),
  n          integer not null,
  p50_s      integer not null,
  p90_s      integer not null,
  computed_at timestamptz not null default now(),
  primary key (store_id, item_id, hour_bucket)
);

create table webhook_inbox (                          -- idempotency + replay
  provider    text not null,
  event_id    text not null,
  received_at timestamptz not null default now(),
  payload     jsonb not null,
  processed_at timestamptz,
  error       text,
  primary key (provider, event_id)
);

create table audit_log (
  id        bigserial primary key,
  brand_id  uuid references brand(id),
  at        timestamptz not null default now(),
  actor_type text not null,
  actor_id  uuid,
  action    text not null,                            -- 'store.settings.update', 'loyalty.rule.update', 'payment.refund'
  target    text,
  before    jsonb,
  after     jsonb
);

-- ───────────────────────────── RLS ─────────────────────────────
alter table store enable row level security;
create policy brand_isolation on store
  using (brand_id = current_setting('app.brand_id', true)::uuid);
-- repeat for every table with brand_id; customer and customer_* are global and
-- are reached only through order / loyalty_account joins that are themselves RLS'd.
```

### Queries the product lives on

**Staff queue** (one query, one WebSocket refresh per `NOTIFY`):
```sql
select o.id, o.code, o.state, o.mode, o.fire_at, o.arrive_at, o.arrived_at,
       c.name, v.colour, v.model, v.plate_hint, s.label as spot,
       extract(epoch from now() - coalesce(o.fired_at, o.fire_at)) as age_s
from "order" o
join customer c on c.id = o.customer_id
left join customer_vehicle v on v.id = o.vehicle_id
left join pickup_spot s on s.id = o.spot_id
where o.store_id = $1 and o.state in ('scheduled','fired','preparing','ready')
order by o.fire_at;
```

**Prep estimate** for an order (engine input):
```sql
select coalesce(max(coalesce(p.p90_s, i.default_prep_s) + oi.extra), 0) as prep_s
from unnest($items::uuid[], $extras::int[]) as oi(item_id, extra)
join menu_item i on i.id = oi.item_id
left join prep_time_sample p
  on p.store_id = $store and p.item_id = oi.item_id
 and p.hour_bucket = extract(hour from $arrive_at at time zone 'Asia/Riyadh');
```

**Nightly prep-time rebuild** (the "model" in the pilot):
```sql
insert into prep_time_sample (store_id, item_id, hour_bucket, n, p50_s, p90_s)
select o.store_id, oi.item_id,
       extract(hour from o.fired_at at time zone 'Asia/Riyadh')::smallint,
       count(*),
       percentile_cont(0.5) within group (order by extract(epoch from o.ready_at - o.fired_at)),
       percentile_cont(0.9) within group (order by extract(epoch from o.ready_at - o.fired_at))
from "order" o join order_item oi on oi.order_id = o.id
where o.fired_at is not null and o.ready_at is not null
  and o.fired_at > now() - interval '60 days'
group by 1,2,3 having count(*) >= 5
on conflict (store_id, item_id, hour_bucket) do update
  set n = excluded.n, p50_s = excluded.p50_s, p90_s = excluded.p90_s, computed_at = now();
```

**Slot capacity check**:
```sql
select count(*) < s.max_orders_per_5min
from "order" o join store s on s.id = o.store_id
where o.store_id = $1 and o.state in ('paid','scheduled','fired','preparing')
  and o.arrive_at >= date_bin('5 min', $arrive_at, timestamptz '2000-01-01')
  and o.arrive_at <  date_bin('5 min', $arrive_at, timestamptz '2000-01-01') + interval '5 min'
group by s.max_orders_per_5min;
```

### Migrations and seed

- Drizzle migrations as plain SQL files in `packages/db/migrations`. Reviewed like code.
- Seed: one demo brand, two stores (one curbside, one counter-only), 25 menu items with Arabic names, 6 pickup spots, 3 staff PINs, 50 fake customers, and a generator that writes 2,000 historical orders with realistic fired→ready times so the staff queue and dashboard have data on day one.
- Erasure job (PDPL): `customer.deleted_at` set → blank `name`, `phone_e164 → 'deleted:'||id`, delete `customer_vehicle`, `customer_device`, `wallet_pass`; keep orders and ledger for tax retention.

---

## 8. Design

### What "not AI-looking" means here, concretely

The tells to refuse: purple-to-blue gradients, glassmorphism cards, glowing buttons, gradient text, emoji as icons, "✨ New" badges, rounded-everything, three-column feature grids with icon-title-blurb, hero copy like "Elevate your coffee experience", pulsing dots, uniform 24px padding on everything, Inter + Poppins, stock photos of latte art from above.

What we do instead: the interface is a **ticket**. Order code, time, spot. Big numbers, hard edges, one accent colour used for exactly one meaning. Think the departure board at an airport, a receipt, a parking sign: things people read in two seconds while walking. That is also the Arabic typographic tradition: signage, not dashboards.

### Direction: "لوحة" (the board)

- **Information first, decoration zero.** Every customer screen answers one question: *when, where, what do I do now.*
- **Status is typographic, not iconographic.** The state word is the biggest thing on the screen: `بانتظارك`. Not a green checkmark in a circle.
- **Numbers are the heroes.** Order code `A47`, spot `4`, countdown `3:20`. Tabular figures, large, high contrast.
- **Edges, not blobs.** 4px radius maximum on controls, 0 on cards. Dividers are 1px lines, not shadows.
- **Flat colour fills for state.** No gradients anywhere, ever.

### Typography

- **Arabic UI face:** IBM Plex Sans Arabic. Free, excellent Arabic/Latin harmony, tabular numerals, works at 72px and 12px. Not Cairo (overused by every Saudi app), not Tajawal (too soft), not Noto (fine but characterless).
- **Latin:** IBM Plex Sans, same family, so mixed strings sit on one baseline.
- **Numerals:** Western Arabic (0–9) by default, with an owner-level switch to Eastern Arabic (٠–٩) per brand. Order codes are always Latin letter + Western digits (`A47`) because staff shout them.
- Scale: 12 / 14 / 16 / 20 / 28 / 40 / 72. Weights: 400, 500, 700. Nothing else.
- Line height for Arabic: 1.6 body, 1.1 display. Arabic needs more vertical room than Latin; the default Tailwind leading clips descenders.

### Colour

Two neutrals, one accent, four state colours. That's the palette.

| Token | Light | Dark (staff/kitchen) | Use |
|---|---|---|---|
| `ink` | `#141414` | `#F2F0EB` | text |
| `paper` | `#F7F5F0` (warm off-white) | `#121212` | background |
| `line` | `#D9D5CC` | `#2A2A2A` | dividers |
| `accent` | `#1F5F4A` (deep green) | `#4FB38A` | one meaning: the primary action |
| `state.scheduled` | `#6B6B6B` | | waiting |
| `state.preparing` | `#B8741A` (amber) | | being made |
| `state.ready` | `#1F5F4A` (same as accent: "ready" *is* the action) | | come get it |
| `state.late` | `#B42318` | | ageing past target / no-show risk |

No brand purple. No "coffee brown" theme (every café app does it). Each café can set one brand colour used **only** on their logo mark and the wallet pass; the ordering UI stays ours so staff and customers learn one system across cafés (this matters for Phase 4).

### Layout rules

- **RTL is the source.** Design in Arabic first, mirror to LTR. Icons that imply direction (arrows, back) flip; icons that don't (clock, car) don't.
- Mobile web customer flow is **one column, max-width 480px**, centred on desktop: a café QR is scanned on a phone 99% of the time; don't build a desktop layout for it.
- Staff tablet: landscape, two panes: queue left (RTL: right), curbside board right. Minimum tap target 56px. No hover states; it's a touchscreen with wet hands.
- Owner web: standard sidebar app. Spend design effort on the *six numbers*, not on charts. One line chart (orders per hour) and six big stat tiles. No pie charts.

### Components (the whole library)

Button (primary, secondary, danger), text field, OTP field (6 boxes), stepper (qty), segmented control (counter/curbside, now/later), bottom sheet (modifiers, arrival time), order ticket card, status banner, pickup-spot tile, countdown, stat tile, data table, toast, dialog. Fourteen components. If a screen needs a fifteenth, the screen is wrong.

### Motion

- State changes animate the **text**, not the container: `قيد التحضير` → `بانتظارك` is a 200ms crossfade plus the countdown stopping. Nothing bounces.
- Staff queue: new card slides in from the top with a sound (owner-selectable: chime / none). Ready cards pulse the border once, not forever.
- Respect `prefers-reduced-motion`.

### Copy voice (Arabic first; the English follows the Arabic, not the reverse)

- Short, direct, no exclamation marks. "طلبك بانتظارك" not "طلبك بانتظارك! 🎉".
- Tell the time, not the feeling: "بانتظارك الساعة ٣:٥٠" beats "قريباً".
- Prayer pause is stated as a fact: "نتوقف لصلاة العصر. نبدأ طلبك ٣:٤٥."
- Staff screens use kitchen vocabulary, one word per action: ابدأ / تم / سُلّم.
- Never call the user "hero", "friend", "coffee lover". The customer has a name; use it or use nothing.

### Imagery

- Menu photos: café-supplied, square crop, enforced min 800px, no filter. If no photo, show no photo: a text-only menu row is better than a placeholder illustration.
- No illustrations in the product. No mascots. No 3D blobs.
- Marketing site (later): photographs of real cafés' curbside spots with our sign, shot on location, daylight. The product *is* the sign.

### Physical design (yes, this is part of the product)

<table><tr><td width="50%" valign="top"><img src="docs/img/bay-sign.svg" alt="Curbside bay sign" width="300"></td><td width="50%" valign="top"><img src="docs/img/wallet-pass.svg" alt="Wallet pass" width="320"></td></tr></table>

- **Curbside spot sign:** A4, weatherproof, the spot number at 300pt, the QR at 8cm, one line: "امسح وأنت بسيارتك". Same type family, same green. The sign is the most-seen piece of UI we have.
- **Window / till QR card:** the café's name, the QR, "اطلب قبل ما توصل". Nothing else.
- **Wallet pass:** café logo, balance as the big number, tier as a word, the loyalty QR. Strip image = the café's one brand colour, flat.

### Logo

<img src="docs/img/logo.svg" alt="Hadir logo" width="360">

The mark is three strokes: a square (the bay), a line (the approach), a dot (the arrival). It is drawn in the accent green on paper and in the light green on dark, never in a gradient, never with a drop shadow. Files: `docs/img/mark.svg`, `docs/img/logo.svg`, `docs/img/logo-dark.svg`. Minimum size for the mark alone is 16 px; the lockup needs 120 px of width.

### Accessibility (non-negotiable)

- Contrast ≥ 4.5:1 for all text; state colours above pass on both neutrals.
- Everything reachable with VoiceOver in Arabic; order codes announced as letters and digits.
- Font scaling honoured up to 200% on the customer web; layouts reflow, nothing truncates the order code or spot number.

---

## 9. Open source: borrow, fork, avoid

Position: **nothing in this space is worth forking whole.** The valuable parts of our product (timing engine, curbside protocol, Foodics sync, KSA-specific flows) don't exist in any open repo. What's worth taking is small libraries and a few architectural ideas. Build the core; don't inherit someone's AGPL and their table design.

### Use as libraries (drop in)

| Need | Library | Notes |
|---|---|---|
| Apple Wallet passes | [`@walletpass/pass-js`](https://www.npmjs.com/package/@walletpass/pass-js) | Node, MIT. Generates signed `.pkpass`, supports the web-service push update flow we need for balance updates |
| Both wallets from one definition | [Passlet](https://github.com/oscartrevio/passlet) | TypeScript, MIT, young (12 stars). Worth reading for the Apple↔Google mapping; too early to depend on. Call Google's Wallet Objects REST API directly instead |
| Prayer times | `adhan` (npm, MIT) | Pure JS, Umm al-Qura method supported, no network. Compute nightly per store |
| Jobs on Postgres | `pg-boss` (MIT) | Delayed jobs ("fire order at T"), retries, archive. Avoids Redis |
| ORM / migrations | Drizzle (Apache-2.0) | SQL-shaped, typed, migrations are SQL files |
| Live Activity push | Direct APNs HTTP/2 with `liveactivity` push type via `@parse/node-apn` or raw `http2` | Vendors (Customer.io, Pushwoosh) wrap this; we don't need them for one activity type |
| Android Live Updates | Platform API (`Notification.ProgressStyle`, API 36) | No library; ~200 lines in the Expo native module |
| WhatsApp | Meta Cloud API directly | Templates: `otp`, `order_ready`, `curbside_on_way`. No BSP markup needed at our volume |
| Payments | Moyasar JS + REST, Tap SDK | Both maintained by the vendors; hosted fields keep PCI scope at SAQ-A |
| ESC/POS printing (Phase 3) | `node-thermal-printer` or `escpos` | Standalone mode only |
| i18n | `i18next` with ICU plurals | Arabic plural rules (6 forms) are the reason not to hand-roll |

### Read for ideas, don't fork

| Repo | What to take | Why not fork |
|---|---|---|
| [satisfecho/pos](https://github.com/satisfecho/pos): self-hosted multi-tenant restaurant POS (FastAPI + Angular + Postgres, AGPL-3.0) | Their **kitchen display doc** (`docs/0015-kitchen-display.md`): full-screen cards, WebSocket refresh, optional new-order sound, read-only view with the same access rules as orders. Their order state list (`pending → preparing → ready → delivered → paid`) is close to ours minus the scheduling states. Multi-tenant pattern: first registered user becomes tenant owner | AGPL, Python, Stripe-centric, no scheduling concept, table design assumes dine-in |
| [KitchenAsty](https://github.com/mighty840/kitchenasty): self-hosted ordering + reservations | Admin panel structure for a single-café operator; Docker/reverse-proxy docs are a good template for our self-host story if we ever offer it | PHP, delivery-centric, no loyalty ledger |
| [TastyIgniter](https://github.com/topics/restaurant-menu): Laravel ordering platform | Their **extension/marketplace model** for payment gateways is the right shape for our Moyasar/Tap adapters: one interface, N providers, config per brand | Laravel; we're TypeScript; no pickup-timing |
| [CulinaryOS](https://github.com/ShadowWalkerNC/CulinaryOS): TypeScript, MIT, KDS with station routing and ticket ageing | **Ticket ageing** visual (colour shifts with age) and high-contrast OLED kitchen mode: both directly applicable to our staff queue | README is marketing; unverified maturity. Take the two ideas, not the code |
| [LoyaltyOS](https://github.com/jvillatox/loyaltyos): MIT, Postgres ledger, coalition adapter | **Ledger-in-Postgres** is exactly our design; their coalition (multi-merchant points) adapter is the only open reference for our Phase 4 network idea | Their domain model is generic retail; ours is one-table-per-concept and simpler. Also LatAm-specific (Apprecio) |
| [Open Loyalty](https://github.com/OpenLoyalty): Apache-2.0 open edition | Rule-engine vocabulary: earning rules, tiers, segments, campaigns. Good for naming our `loyalty_program` fields | Open edition is capped (~200 members) as a sandbox; the real product is paid. Don't build on it |
| [Stampee](https://github.com/danlim26/stampee): MIT stamp-card platform | The **stamp card** as a loyalty mode (buy 9 get 1) is what tiny cafés understand better than points. Consider a `loyalty_program.kind = 'stamps'` switch in Phase 2 | Too small to adopt |
| [nodedr-restaurant-pos](https://github.com/Raktim94/nodedr-restaurant-pos): self-hosted POS with QR ordering + loyalty, local-network operation | **Local-network fallback**: their design works when the café's internet drops. Our staff app should cache the queue and keep showing it offline (service worker), with "fire"/"ready" taps queued | Node POS, no scheduling, immature |

### Avoid

- **Odoo KDS add-ons**: paid OPL-1 modules dressed as open source; and Odoo as a base is a different company's problem.
- **Floreant / Java POS lineage**: dead or dormant, desktop-era.
- **PassKit (the company) SDKs**: they call a hosted service; it's a vendor, not a library.
- **Any "AI ordering agent"**: the goal is fewer taps.
- **Google Instant Apps**: shut down December 2025. Our zero-install story is mobile web + App Clips (iOS) only.

### Patterns worth copying from closed products (observed, not code)

- **Starbucks (US) "ready at" estimate** shown *before* payment: we show the fire time and the ready time both, and say why ("we start it at 8:14 so it's hot at 8:20").
- **Barn's tier QR scanned at the till**: keep a scannable loyalty code in the wallet pass so cafés with a till habit can keep it; don't force the new flow on day one.
- **Drinkit slot pickup**: the slot is right; the app-only is wrong. Our slot is a capacity limit, not a customer-facing booking grid.
- **Delivery Hero partner webhooks** (RECEIVED → READY_FOR_PICKUP → DISPATCHED…): their status vocabulary and mandatory webhook secret are a sane template for *our own* outbound webhooks to chains in Phase 3.

### Licence policy for what we ship

- Our code: proprietary for the product; MIT for anything we extract (likely: the Arabic prayer-window scheduler, the Live Activity Expo module). Extracting those two is good marketing with the Saudi developer community and costs nothing.
- Never pull AGPL into the service. Apache/MIT/BSD only in `package.json`; CI fails on anything else (`license-checker`).

---

## 10. Roadmap (12 months)

Team assumption: you + one senior full-stack + one designer/front-end (part-time until month 4). A third engineer at month 6 if the pilot numbers hold.

### Gate: Prove the problem before spending anything (weeks 1–4, under 7k SAR)

Nothing below this gate starts until it passes. Thresholds are set now, before the data.

| # | Test | Pass if |
|---|---|---|
| 1 | **Incumbent audit.** Open 10 target cafés' live Foodics Online pages and place a pickup order. Use Starbucks Pickup in person. Write down what curbside, check-in and scheduled release actually do | Arrival- or load-aware release is absent in ≥ 8 of 10 |
| 2 | **15 owner interviews.** How many car orders a day; how they learn the customer arrived; drinks remade or binned last week; who runs to cars at peak; what they'd pay. Ask for 500 SAR for a 4-week pilot | ≥ 8 of 15 describe a recurring holding or waiting problem; ≥ 3 commit money or a signed letter |
| 3 | **Stopwatch at 3 cafés**, two morning and two evening peaks each: order, ready, arrival, handoff, calls, remakes, walk-in wait, bay occupancy, hot vs iced | ≥ 5 car orders per peak hour, and median wait > 3 min or ≥ 25% of drinks held > 5 min |
| 4 | **Concierge pilot at 2 branches.** No software: customer sends an ETA on WhatsApp, you fire the ticket by hand from a tablet. Alternate shifts with and without | Holding and wait both improve, walk-in wait does not get worse |

**If the gate fails:** the timing engine has no buyer. What is left is loyalty + curbside for cafés that have neither, which is a smaller, crowded business. Decide then, not now.

### Phase 0: Before any code (weeks 5–7)

- [ ] Saudi LLC + CR (needed for Moyasar, Foodics partner program, ZATCA, PDPL registration)
- [ ] Foodics partner / developer account; read the real API docs; confirm: pickup-order creation endpoint, order-status webhooks, menu webhooks, sandbox. **This is the critical path. If Foodics won't give access, the plan changes.**
- [ ] Moyasar merchant account (test keys); confirm Apple Pay merchant setup
- [ ] Apple Developer (org): needed for Wallet pass signing and Live Activities
- [ ] Meta Business + WhatsApp Cloud API; submit the three Arabic templates (approval takes days)
- [ ] 5 pilot cafés signed on a one-page letter: free for 6 months, they give us prep-time data and a case study
- [ ] Pick the name; trademark check; buy `.sa` + `.com`
- [ ] Pick the cloud region (GCP Dammam vs Oracle Riyadh) and get PDPL data-residency confirmation in writing

**Done when:** Foodics sandbox returns an order we created, and Moyasar test payment succeeds, from a script.

### Phase 1: Pilot build (weeks 8–18)

Build order (each step is demo-able):

1. Monorepo, DB schema from [Database](#7-database), seed data, RLS tests (a test that proves brand A cannot read brand B's orders: write it first).
2. Owner web: Foodics connect → menu sync → store settings → pickup spots + printable QR sheet.
3. Customer web: QR → menu → cart → counter/curbside → arrival time → Moyasar pay → status page. Phone OTP via WhatsApp.
4. Timing engine v0: `fire_at` from `default_prep_s` + buffer; pg-boss job fires the order into Foodics; Foodics webhooks move state; staff taps as fallback.
5. Staff web: queue + curbside board + pause switch + overrides. Sound on new order. Offline-tolerant (service worker shows cached queue).
6. Pager: WhatsApp `order_ready` to everyone + web push where granted. `arrival_signal` via spot QR / "I'm here".
7. Loyalty: ledger, earn on `handed`, rewards at checkout, Apple + Google Wallet pass with live balance.
8. Prayer windows nightly job + pause/shift logic + customer copy.
9. Nightly `prep_time_sample` rebuild; engine v1 reads it.
10. Owner dashboard: the six numbers.

**Done when:** one café runs a full morning on it with no phone calls for curbside and no staff complaint about buried walk-ins. Install in the other four.

### Phase 2: Native app + pager done right (weeks 19–30)

- Expo app sharing the customer screens; phone login carries the same account.
- iOS Live Activity (push-to-start on payment, countdown, spot, "I'm here" in Dynamic Island).
- Android 16 Live Updates; ongoing notification on older Android.
- Geofence arrival signal.
- Saved car, one-tap reorder, group order link.
- Stamp-card loyalty mode for cafés that prefer it.
- Foodics Marketplace listing submitted.
- Pricing switched on for new cafés (pilot cafés stay free through month 6 as promised).

**Done when:** order-ahead share ≥ 15% in at least 3 pilot cafés; median holding time and median customer wait both < 3 min; 20 paying branches.

### Phase 3: Standalone + chains (months 7–9)

- Our KDS + ESC/POS printing for cafés without Foodics.
- ZATCA simplified invoices through a certified provider (integration, not a signer of our own).
- Outbound webhooks + API keys for chains with their own apps (they keep their app, use our engine).
- Plate-recognition camera pilot at one curbside-heavy site (buy a camera, consume its webhook; don't build CV).
- Tap as second gateway; Unifonic SMS fallback.

**Done when:** one non-Foodics café live end-to-end with compliant invoices; one chain (10+ branches) on the API.

### Phase 4: Network (months 10–12)

- Cross-café customer wallet: one pass, many balances; "reward waiting near you".
- Peer benchmarks in the owner dashboard (anonymised city medians).
- Timing model upgrade only if the SQL p90 is measurably wrong (we'll have the data to know).
- Open-source the prayer-window scheduler and the Live Activity Expo module.

**Done when:** 100 branches; a customer with points at 3+ cafés is a normal case in the data.

### Budget sketch (SAR, first 6 months)

| Item | Monthly | Note |
|---|---|---|
| Two engineers | 40–50k | Market rate Riyadh, senior |
| Designer (part-time) | 8–12k | |
| Cloud (Cloud Run + Cloud SQL + Cloudflare) | 1–2k | Scales with stores |
| WhatsApp / SMS / APNs | < 1k | Utility conversations are cheap; SMS only as fallback |
| Gateway fees reimbursed to pilot cafés | 2–6k | 5 cafés × up to 50k SAR/month of app orders × ~2.6% ≈ 6.5k at full volume; far less in the first months |
| Legal, CR, trademark, Apple/Meta accounts | 15k one-off | |
| Curbside signs + QR cards for 5 cafés | 3k one-off | |

Roughly 60–70k SAR/month burn, ~400k for the six months to a paying product. No marketing spend.

### What kills this, in order of likelihood

1. Foodics API access or quality (critical path, human-gated) → fallback: start in standalone mode with one café that has no POS loyalty and accept ZATCA via a provider earlier.
2. Customers don't change behaviour → the web+WhatsApp zero-install path and the wallet pass are the bet; if order-ahead share < 5% after 60 days in all five cafés, the market isn't ready and we pivot to selling the loyalty + curbside layer to chains.
3. Owner won't pay → pilot tells us by month 6; the price is a hypothesis.
4. Foodics ships it → be in their marketplace first, be their partner, own the prep-time data.

---

