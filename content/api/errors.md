---
title: "Error Handling"
updated: 2026-12-25
description: "API error codes and retry strategies"
tags: ["api"]
source_id: "api-reference/errors"
source_url: "https://developers.openalex.org/api-reference/errors"
source_updated: "2026-02-18"
---
The OpenAlex API uses standard HTTP status codes to indicate success or failure.

## HTTP Status Codes

| Code | Meaning | What to Do |
|------|---------|------------|
| `200` | Success | Request completed successfully |
| `301` | Moved Permanently | Entity was merged; follow the redirect (api.openalex.org follows it for you and returns the surviving record; best effort) |
| `400` | Bad Request | Check your filter syntax or parameters |
| `401` | Unauthorized | The API key is wrong (`"Invalid or missing API key"`), or the request needs a key and has none, such as [cursor paging](/api/paging/#cursor-paging) past the first page. Send a valid key |
| `403` | Forbidden | You don't have access to this resource, or your plan doesn't include it ([Plan upgrade required](#plan-upgrade-required)). Retrying won't help. (A collection you can't read returns `404`, not `403`.) |
| `404` | Not Found | Entity doesn't exist |
| `429` | Too Many Requests | Rate limit or daily credit budget exceeded; slow down or wait for the reset |
| `500` | Server Error | Temporary issue; retry with backoff |
| `503` | Service Unavailable | Temporarily unable to answer; wait the seconds in the `Retry-After` header if there is one (else back off), then retry |
| `504` | Gateway Timeout | The API didn't answer in time (you aren't charged). The body's `reason` says which: `api_slow` (retry after a short wait) or `query_timeout` (the query is too broad: narrow it, then retry) |

## Error Response Format

Error responses are JSON with an `error` (a short label) and a `message` explaining what went wrong:

```json
{
  "error": "Invalid query parameters error.",
  "message": "Value for param publication_year must be a number."
}
```

The wording of `error` and `message` can change, so branch on the HTTP status, and on a `429`'s [`reason`](#rate-limit-exceeded) or a `504`'s `reason`, not on the text. Some errors come from our edge proxy rather than the API itself; their body also carries `"error_source": "openalex-api-proxy"`.

## Common Errors

### Invalid Filter Syntax

```
400 Bad Request
{"error": "Invalid query parameters error.", "message": "Value for param publication_year must be a number."}
```

**Fix:** Ensure values match expected types. `publication_year` expects an integer.

### Unknown Filter Field

```
400 Bad Request
{"error": "Invalid query parameters error.", "message": "author_name is not a valid field. Valid fields are underscore or hyphenated versions of: abstract.search, abstract.search.exact, ..."}
```

The message lists every valid field for that entity.

**Fix:** Use the correct filter field. For authors, use `authorships.author.id` with an ID, not a name. See [Resolve IDs](/how-to/finding-openalex-ids/).

### Rate Limit Exceeded

```
429 Too Many Requests
{
  "error": "Rate limit exceeded",
  "message": "Rate limit exceeded: this key can send 50 requests per second. Your daily budget is not affected ($143.20 left today). Retry after 1s. Limits: https://help.openalex.org/api/authentication/#rate-limits",
  "reason": "requests_per_second",
  "perSecondLimit": 50,
  "retryAfter": 0.012,
  "dailyRemainingUsd": 143.2
}
```

The body's `reason` says which limit you hit:

| `reason` | What happened | What to do |
|---|---|---|
| `requests_per_second` | More requests per second than your key's limit (10, 30 or 50; see [Per-second limits](/api/authentication/#per-second-limits)) | Wait `Retry-After` (usually 1 second) and retry. Your daily budget is untouched. |
| `broad_boolean_query` | A search with more than 5 `AND`/`OR`/`NOT` came too soon after the previous one (1, 2 or 5 a second) | Send these searches one at a time, or narrow the query. |
| `wide_or_filter` | A filter joins more than 10 `topics.id`, `primary_topic.id`, `concepts.id` or `concept.id` values with `\|` (1 a second) | Split the list into requests of at most 10 values. |
| `semantic_search` | A second [semantic search](/api/semantic-search/) within the same second | Wait a second and retry. |
| `reference_check` | A list for the [reference check](/api/checking-references/) came while another one was running, or too soon after it | Wait the `Retry-After` seconds, and send lists one after another. |
| `insufficient_credits` | A list for the reference check costs more than you have left. None of it was checked. | Send fewer references, or add [prepaid usage](/access/pricing/). |
| `first_dollar` | A [new account](/api/authentication/#new-accounts) spending its first $1 faster than the new-account pace | Wait the `Retry-After` seconds. |
| `daily_budget` | Today's budget (and any prepaid usage) is spent | Wait for your daily reset (the message names the time; `Retry-After` gives the seconds), or add [prepaid usage](/access/pricing/). |

A per-second `429` costs nothing. `perSecondLimit` gives the limit you hit, and `dailyRemainingUsd` and the `X-RateLimit-Remaining` headers show what's left of today's budget. A few rarer `429`s carry no `reason`: keyless traffic while search is under heavy load, an account we've throttled, and a free key that [shares one client's free day](/api/authentication/#apps-with-many-users) (its message says so, and `Retry-After` counts down to when that day refills; [`/rate-limit`](/api/authentication/#keeping-tabs-on-your-usage) shows only your own key's budget). They may carry `Retry-After` alone, without the `X-RateLimit` headers; wait the `Retry-After` seconds and retry.

**To stay under the limits:**
- Check [`/rate-limit`](/api/authentication/#keeping-tabs-on-your-usage) for your key's limits and today's budget
- Use `per_page=100` to reduce total requests
- Consider a [paid plan](/access/pricing/) for a bigger daily budget

### Plan upgrade required

```
403 Forbidden
{"error": "Plan upgrade required", "message": "The \"from_updated_date:2026-12-01\" filter is part of daily sync, which comes with the Member+ and Partner plans. ..."}
```

You filtered or sorted by when records were created or updated (`from_updated_date` and the other [sync filters](/api/filtering/#sync-filters-member-and-partner)). They are the one exception to "every filter is free": they're part of daily sync, which needs a Member+ or Partner plan.

Waiting or retrying won't change the answer. (Until November 2026 this came as a `429`.)

**Fix:** Remove the filter or sort. To keep a copy of OpenAlex up to date, see [Sync](/access/sync/): the quarterly snapshot is free, and daily updates come with the [Member+ and Partner plans](/access/pricing/#free-data-paid-services).

### Entity Not Found

```
404 Not Found
{"error": "Not Found", "message": "Work W9999999999 not found"}
```

**Fix:** Verify the ID exists. A merged-away work, author, source, institution, funder, publisher or award ID usually returns the surviving record instead of a 404 (best effort, not a permanence promise); a deleted ID returns 404 (see [Merged entities](/api/get-single-entities/#merged-entities)).

## Retry Logic

Implement exponential backoff for transient errors:

```python
import time
import requests

def fetch_with_retry(url, max_retries=5):
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=30)

            if response.status_code == 200:
                return response.json()

            if response.status_code == 429:
                # Rate limited - wait longer
                wait_time = 2 ** attempt
                time.sleep(wait_time)
                continue

            if response.status_code >= 500:
                # Server error, 503 or 504 - retry, honoring Retry-After if sent
                wait_time = float(response.headers.get("Retry-After", 2 ** attempt))
                time.sleep(wait_time)
                continue

            # Client error - don't retry
            response.raise_for_status()

        except requests.exceptions.Timeout:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            else:
                raise

    raise Exception(f"Failed after {max_retries} retries")
```

## Rate Limit Headers

Responses include headers showing your current status (a `429` without a `reason`, above, may carry only `Retry-After`), in dollars and (the older headers) in credits, 1 credit = $0.0001:

```
X-RateLimit-Limit-USD: 1
X-RateLimit-Remaining-USD: 0.8766
X-RateLimit-Cost-USD: 0.0001
X-RateLimit-Prepaid-Remaining-USD: 0
X-RateLimit-Limit: 10000
X-RateLimit-Remaining: 8766
X-RateLimit-Credits-Used: 1
X-RateLimit-Reset: 43200
```

See [Keeping tabs on your usage](/api/authentication/#keeping-tabs-on-your-usage) for what each one means.

Error responses are free. Any `4xx` or `5xx` response costs 0 credits, and its `X-RateLimit-Credits-Used` header reports `0`. A typo in a filter or search does not use up your daily budget.

An OQL table of groups, or a query in OQL's general form, is priced from what it does (see
[Example costs](/access/example-costs/#what-an-oql-calculation-costs)).
If it costs more than you have left today, it is refused before it runs, with HTTP `429` and
`"error": "not_enough_credits"`. The body names the price (`cost`, step by step) and how to fix
it: run it after the daily reset, add [prepaid usage](/access/buying-and-renewing/), or narrow
the query (fewer listed searches). The refusal itself is free.

Use these to:
- Monitor your usage
- Pause before hitting limits
- Calculate when your budget refills (seconds until your own daily reset time; each account or network has its own)

## Best Practices

1. **Always set timeouts** — Use 30-second timeouts to avoid hanging requests
2. **Implement backoff** — Don't retry immediately; wait 1s, 2s, 4s, etc.
3. **Check headers** — Monitor `X-RateLimit-Remaining-USD` to avoid hitting limits
4. **Log errors** — Record failures for debugging
5. **Use bulk endpoints** — Batch requests to reduce total API calls
