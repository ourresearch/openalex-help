---
title: "Authentication"
updated: 2027-01-01
description: "API keys, sending your key, rate limits, and keeping tabs on your usage"
tags: ["api"]
source_id: "api-reference/authentication"
source_url: "https://developers.openalex.org/api-reference/authentication"
source_updated: "2026-08-09"
---
OpenAlex data is free, and so is casual use of the API — you can make basic queries with no key at all. To use the API at any real scale, though, you'll want a **free API key**: it raises your daily budget 10×, lets you track your usage, and is required for [cursor paging](/api/paging/#cursor-paging) past the first page. This page covers getting a key, sending it, and staying inside the rate limits. For **what the API costs** and how billing works — that's a separate concern — see [Pricing](/access/pricing/), with worked numbers on the [Example costs](/access/example-costs/) page.

## Getting an API key

It's free, and there are two ways to get one:

- **On the website.** [Make an account](https://openalex.org/signup) (about 30 seconds), then copy your key from [Settings → API key](https://openalex.org/settings/api-key) (**Copy**, or **Show** to see it and select it).
  - **If sign-up says its automatic check couldn't run.** Signing up, with your email or with ORCID, runs an invisible Cloudflare check that a person is clicking. If the check can't run, the page says so and names a Cloudflare error code (such as 300010 or 600010). Cloudflare's advice for these errors: try again in a private window with browser extensions turned off (ad and script blockers especially), turn off any VPN or proxy, or use another browser or device. Signing up with ORCID? Finish in the browser where the check passes, and open the link we email you in that same browser, so your ORCID iD is linked at once. Or sign up with your email address and [link your ORCID](/how-to/fixing-authors/#how-do-i-link-my-orcid) in Settings afterwards. Already have an account? [Log in](https://openalex.org/login) instead. Still stuck? [File a ticket](https://openalex.org/contact) and tell us the error code and what you tried.
- **From your AI agent.** If you work with a coding agent (Claude Code, Codex, Cursor and the like), give it your email address and let it [ask for a key](#getting-a-key-for-your-user). You click one link in the email we send, and the agent's key starts working. Nothing to copy or paste.

Either way, a key works only once its email address is verified. So there are just two states: no key, or a key with a verified email.

## Getting a key for your user

An AI agent (Claude Code, Codex, Cursor, a notebook) can get a free key for the person it works for in one call, with no browser sign-up first:

```bash
curl -X POST https://api.openalex.org/api-keys \
  -H "Content-Type: application/json" \
  -d '{"email": "ana.silva@usp.br"}'
```

The answer carries the key:

```json
{
  "api_key": "...",
  "status": "pending_activation",
  "email": "ana.silva@usp.br",
  "daily_budget_usd_after_activation": 1.0,
  "activation_link_expires": "2026-10-22T17:30:05Z",
  "message": "We emailed ana.silva@usp.br a link. This key starts working when they click it, ..."
}
```

- **We email the address a link** titled "Activate your OpenAlex API key." When the person clicks it, the key starts working, with a free account's $1 a day. Nothing in the code has to change. The click also signs them in to [openalex.org](https://openalex.org), where they can see their usage.
- **Until then, the key doesn't work.** Requests with it get a `403` with the code `key_not_activated`; the agent can call without a key meanwhile. A key works only once its email is verified, so there are just two states: no key, or a key with a verified email.
- **The link lasts 7 days.** If it runs out, the agent asks again with the same address and we resend it (at most once a day).
- **If the activation page says its automatic check failed.** The page runs an invisible Cloudflare check that a person is clicking. If the check can't run, the page says so and names a Cloudflare error code (such as 300010 or 600010). Cloudflare's advice for these errors: open the link again in a private window with browser extensions turned off (ad and script blockers especially), turn off any VPN or proxy, or try another browser or device. Still stuck? [File a ticket](https://openalex.org/contact) from the address the key was requested for.
- **If openalex.org says "Looks like you're a bot — please use our free API instead."** The website shows that page, before the activation page even loads, when a visit looks automated: a browser run by a script or an AI agent, or a connection through some VPNs and proxies. Open the link in the browser you use every day, with any VPN or proxy turned off, or on your phone. The link is for the person to click: an agent that opens it in its own browser gets this page, and the key stays inactive. Still stuck? [File a ticket](https://openalex.org/contact) from the address the key was requested for.
- **The agent's key is for API calls only.** It can't sign in to openalex.org, it spends from the person's daily budget, and the person can revoke it in [Settings → API key](https://openalex.org/settings/api-key). Their own account key is separate and stays with them.

**Ask your user for their email address; never invent one.** We email that address, and the key works only after its owner clicks the link, so a made-up address gets you nothing. Placeholders like `you@example.com` and addresses named after an agent (`claude@…`, `gpt.user@…`) are refused.

**People who already have an account get a key the same way.** The answer is the same `201` with a key, and the email asks the owner to approve it. The key works once they click; it spends from their account's free $1 a day and never from prepaid credit. If the account already has a working key an assistant asked for, you get `409 agent_key_exists`. Only the assistant that asked ever sees that key: [Settings → API key](https://openalex.org/settings/api-key) shows just its last four characters, so the person can't copy it from there. If you've lost it, the person revokes it in Settings and you ask again, or they copy their own key from Settings and paste it into the chat.

The body can also carry `"name"` (the person's name) and `"agent"` (what's asking, such as `"Claude Code"`). An `Idempotency-Key` header (a fresh UUID) makes a retry return the same key instead of an error.

| Response | What it means |
|----------|---------------|
| `201` | Here's the key. |
| `400` | The address is missing, malformed, a placeholder, or one we can't email. Ask the person for theirs. |
| `409 agent_key_exists` | The account already has a working key an assistant asked for. Settings shows only its last four characters, so the person can't copy it: they revoke it in Settings → API key so you can ask again, or give you their own key from there. |
| `409 activation_pending` | A key for a new account at this address is waiting for activation. The person clicks the emailed link (we resend it at most once a day). |
| `403 key_not_activated` | (On any API call with the key.) The person hasn't clicked the link yet. |
| `429` | Too many keys from this network or email domain today, or we've already emailed this address about keys three times today (`rate_limit_address`: the person clicks the latest email). The person can also [sign up](https://openalex.org/signup) on the website. |

`GET https://api.openalex.org/api-keys` returns these instructions as JSON, for agents that can only fetch URLs.

Keep the key out of code you share: an `OPENALEX_API_KEY` environment variable, or a `.env` file listed in `.gitignore`, is a good home.

## Sending your key

Add it as an `api_key` query parameter:

```bash
curl "https://api.openalex.org/works?api_key=YOUR_KEY"
```

…or send it as a bearer token in the `Authorization` header:

```bash
curl -H "Authorization: Bearer YOUR_KEY" "https://api.openalex.org/works"
```

Both work identically. The [openalex.org](https://openalex.org) website runs on this same API, so anonymous browsing draws from the keyless budget; sign in and it uses your own key.

**Without a key, the budget belongs to your network, not to you.** The keyless $0.10 a day counts per network (one IPv4 address, or one IPv6 /64), and everyone on it shares it: other people's scripts and anyone browsing openalex.org without signing in. On a campus or company network it may already be spent when you start. A free key has its own budget wherever you use it.

## Rotating your key

Rotating revokes your key and gives you a new one, so it's what to do if your key has leaked (say, pasted into a shared notebook or pushed to GitHub). Do it anytime in [Settings → API key](https://openalex.org/settings/api-key): click **Rotate**, next to **Copy**. When you rotate, you choose when the old key stops working:

- **Immediately** (the default): the old key stops working within about two minutes. The right choice when a key has leaked.
- **In 24 hours** or **in 7 days**: both keys work during the window, so you can deploy the new key to your systems with no downtime. The old key keeps its normal limits, then stops for good. If you discover a leak mid-window, the **Expire now** button kills the old key early.

Organization keys work the same way, from the organization's API settings. One thing to know about personal keys: your key is also your openalex.org sign-in credential, so rotating it logs you out on your other browsers and devices right away; the grace window applies to API requests only.

## Organization keys and budgets

An organization on an [annual plan](/access/pricing/) has an **organization key** that carries the plan's daily budget ($20 a day on Member, $100 on Member+, $200 or more on Partner). Owners of the organization manage it on [openalex.org/settings/org-api](https://openalex.org/settings/org-api).

- **Personal keys stay personal.** Everyone in your organization also has their own key with its own budget ($1 a day on a free account). A personal key never spends the organization's budget, and the organization key never spends anyone's personal budget.
- **Seeing the organization's budget.** Owners see what the organization key has used and has left today on the same settings page. Other members don't see that page. Anyone who holds the organization key can check it any time with [`/rate-limit`](#keeping-tabs-on-your-usage); each person sees their own key's usage at [openalex.org/settings/usage](https://openalex.org/settings/usage).
- **High-volume user keys (Partner, academic and government institutions).** The owners of a Partner organization that is an academic or government institution can give up to 3 members a bigger budget on their personal key: $25 a day instead of $1. It comes on top of the organization key's budget, not out of it, so it suits staff who run their own scripts or tests apart from your production key. Owners assign them in the "High-volume user keys" section of the settings page; the member's openalex.org account must belong to your organization (an email on one of its domains). If everything you run uses the organization key, you don't need them.

## Apps with many users

Building a website, app or service that queries OpenAlex for other people? Three rules cover it.

- **One app, one key.** An app gets one free key, the same as any person or organization: your own account's key, or your organization's key on an [annual plan](/access/pricing/#annual-plans). Don't sign up for several free accounts and rotate their keys to get past $1 a day: free keys driven by one app count as one client and share one free day. Their `429` says so (the key "is one of several free accounts used by one client"), and its `Retry-After` counts down to when that shared day refills, while [`/rate-limit`](#keeping-tabs-on-your-usage) still shows your own key's budget, so the two can disagree. If you're one person using your own key and get that message, [write to support](mailto:support@openalex.org) and we'll take your account out of the shared day.
- **Your users may bring their own keys.** If a user gives your app their own OpenAlex key, you may use it for that user's own requests. It spends their budget, not yours, and they can revoke it at any time by rotating it in [Settings → API key](https://openalex.org/settings/api-key). Use each key only for the person it belongs to: never for other users, and never for your app's own traffic.
- **More capacity is paid, on the one key.** If your app needs more than $1 a day, add [prepaid usage](/access/pricing/#pay-as-you-go-prepaid-usage) to its key (self-serve, used only after the free $1 runs out each day), or move to an [annual plan](/access/pricing/#annual-plans) when your steady use is larger.

Charging your own users is fine: the data is [CC0](/access/pricing/#free-data-paid-services), with no non-commercial carve-out and no license to buy. What you pay us for is API capacity, not the data.

## Rate limits

Basic use is free and generous, and a free key gives you 10× the keyless budget; you can raise it further with a [paid plan](/access/pricing/). Three things return `429 Too Many Requests`: exceeding your daily budget, sending requests faster than your per-second limit, or a [new account](#new-accounts) spending its first $1 faster than the new-account pace. For the budget numbers themselves — and what typical activity actually uses — see [Example costs](/access/example-costs/).

### Per-second limits

Every key can send a set number of requests per second, and a few heavy kinds of request have lower limits of their own. With no key, the limits count per IP address. With a key, your IP address doesn't matter: every process and machine that uses the key shares the same limits.

| Requests per second | No API key | Free key, or prepaid usage | [Member](/access/member/) | [Member+](/access/member-plus/) or [Partner](/access/partner/) |
|---|---|---|---|---|
| All requests | 10 | 30 | 50 | 50 |
| Searches with more than 5 `AND`/`OR`/`NOT` operators | 1 | 2 | 2 | 5 |
| Filters with more than 10 values joined by `\|` on `topics.id`, `primary_topic.id`, `concepts.id` or `concept.id` | 1 | 1 | 1 | 1 |
| [Semantic search](/api/semantic-search/) | 1 | 1 | 1 | 1 |

- **All requests:** you can send up to a second's worth at once (50 on an annual plan), and the allowance refills at the same rate. Above the limit, only the excess is refused: at a steady 60 requests a second on a 50 limit, about 1 in 6 gets a `429`; at 100 a second, half do.
- **The three search limits:** these refuse a request that comes too soon after the last one that went through, with no room for bursts. A refused request doesn't restart the wait: the next one goes through once the spacing since the last accepted request has passed, whichever process on your key sends it. Send these requests one at a time, or evenly spaced. The numbers above are the steady rates that run with no `429`s; parallel bursts can be refused even below them.
- **Splitting a long `OR` list is fine.** Instead of one search with more than 5 operators, you may split its `OR` list into several searches of 5 or fewer operators each, keep the rest of the request the same in each, and combine the work IDs they return, as in [Large Boolean queries](/api/searching/#large-boolean-queries). Each piece is then an ordinary request under the all-requests limit, billed as a search. Operators count over the whole request, `search=` and every `.search` filter together, so count the ones in the parts you repeat: `(a OR b OR c) AND climate` has 3. A piece whose `meta` has `"timed_out": true` is incomplete, and so is the union. Run the pieces close together: the data is updated every night.
- **The wide-filter limit counts only the four filters in the table,** each with 11 or more values joined by `|`. Other filters with many values, such as subfield, field or domain IDs (`topics.subfield.id`, `primary_topic.field.id`), are ordinary requests.
- **[Reference checks](/api/checking-references/)** have a limit of their own: one list at a time per account, at up to 20 references a second.
- **A per-second `429` costs nothing and leaves your daily budget alone.** Its body says which limit you hit (`"reason"`: `requests_per_second`, `broad_boolean_query`, `wide_or_filter` or `semantic_search`) and the limit itself (`"perSecondLimit"`). Wait the `Retry-After` seconds (usually 1) and retry. `"reason": "daily_budget"` means today's budget is spent; it refills at your own reset time each day, which the message names (`Retry-After` and `X-RateLimit-Reset` give the seconds).
- **[`/rate-limit`](#keeping-tabs-on-your-usage)** lists your key's per-second limits under `per_second_limits`.

Until 27 June 2026 every caller could send 100 requests per second; older copies of these docs say 100.

### When your daily budget refills

Your daily budget refills once a day, at a time of day that is fixed for your account and is the same every day. With no key, the time is fixed for your network (your IP address, or your IPv6 /64). The times are spread evenly around the clock, so budgets don't all refill at once. Until 16 December 2026 every budget refilled at midnight UTC.

To find your time: a response's `X-RateLimit-Reset` header gives the seconds until it, [`/rate-limit`](#keeping-tabs-on-your-usage) gives it as `resets_at`, a daily-budget `429` names it in its message, and your [usage page](https://openalex.org/settings/usage) shows it.

### New accounts

A new free account spends its first $1 at up to $0.10 every 5 minutes. Once it has spent its first $1, which takes about 50 minutes of steady use, this limit no longer applies. Your daily budget stays the same; only the first dollar is paced, so nobody can make a new account and use up its budget in a minute.

If you hit it, the `429` tells you how many seconds to wait, in its message and in the `Retry-After` header. Waiting costs nothing. The pace doesn't apply to annual plans, prepaid usage, organization keys, or accounts made before 3 November 2026.

Individual queries also have hard limits:

| Limit | Value |
|-------|-------|
| OR values per filter | 100 |
| `per_page` maximum | 100 (200 still accepted) |
| `sample` maximum | 10,000 |
| Basic paging limit | 10,000 results |

To retrieve more than 10,000 results, use [cursor paging](/api/paging/#cursor-paging) (with a free key: without one, only the first page works).

## Keeping tabs on your usage

Every response carries headers and a `meta` block showing where you stand:

| Header | Description |
|--------|-------------|
| `X-RateLimit-Limit-USD` | Your daily budget, in dollars (`1` on a free key) |
| `X-RateLimit-Remaining-USD` | What's left of it today |
| `X-RateLimit-Cost-USD` | What this request cost |
| `X-RateLimit-Prepaid-Remaining-USD` | Your [prepaid](/access/pricing/#pay-as-you-go-prepaid-usage) balance |
| `X-RateLimit-Reset` | Seconds until your budget refills. Each account (or, without a key, each network) has its own fixed reset time of day, spread around the clock, so this is not midnight UTC |
| `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Credits-Used` | The same budget, what's left and this request's cost in credits (1 credit = $0.0001; a free key's day is 10,000) |

The [`meta`](/api/#response-format) object also reports the cost of the call and the total result count, so you can estimate a full paginated pull before committing to it. For a running total, check the [usage dashboard](https://openalex.org/settings/usage) (the battery icon in the lower-left of [openalex.org](https://openalex.org)), or query it programmatically:

```bash
curl "https://api.openalex.org/rate-limit?api_key=YOUR_KEY"
```

```json
{
  "api_key": "abc...xyz",
  "rate_limit": {
    "daily_budget_usd": 200,
    "daily_used_usd": 56.8,
    "daily_remaining_usd": 143.2,
    "prepaid_balance_usd": 0,
    "resets_at": "2026-11-18T14:37:00.000Z",
    "resets_in_seconds": 10612,
    "per_second_limits": {
      "all_requests": 50,
      "searches_with_more_than_5_boolean_operators": 5,
      "filters_with_more_than_10_topic_or_concept_ids": 1,
      "semantic_search": 1,
      "docs": "https://help.openalex.org/api/authentication/#rate-limits"
    },
    "endpoint_costs_usd": { "singleton": 0, "list": 0.0001, "search": 0.001, "...": "..." }
  }
}
```

It returns today's budget, what you've used and what's left, when it resets (`resets_at`: the same time every day for your account), and your key's per-second limits (`per_second_limits`). Checking `/rate-limit` is free: it never counts against your budget. If it can't read your usage at that moment, it says so instead of guessing: it answers `503` with `"reason": "usage_lookup_failed"` and a `Retry-After` header. Wait that many seconds and check again.

## Best practices

- Use `per_page=100` to get more per request — it makes your budget go much further.
- Batch ID lookups with the [OR syntax](/api/filtering/#addition-or) (up to 100 values per filter).
- Use [`select=`](/api/selecting-fields/) to return only the fields you need, for faster responses.
- Implement [exponential backoff](/api/errors/#retry-logic) when you hit a `429`.
- The API is plain GET requests, so you can test any query in your browser — a JSON formatter extension ([JSONVue](https://chrome.google.com/webstore/detail/jsonvue/chklaanhfefbnpoihckbnefhakgolnmc) for Chrome, [JSONView](https://addons.mozilla.org/en-US/firefox/addon/jsonview) for Firefox) makes responses easier to read.
