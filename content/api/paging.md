---
title: "Page through Results"
updated: 2026-12-15
description: "Navigate through large result sets"
tags: ["api"]
source_id: "guides/page-through-results"
source_url: "https://developers.openalex.org/guides/page-through-results"
source_updated: "2026-06-14"
---
## Basic paging

Use `page` and `per_page` to navigate results:

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `page` | 1 | see note below | Page number |
| `per_page` | 25 | 1-100 (200 still accepted) | Results per page |

There is no fixed cap on `page` itself — the limit is on how deep you can go: `page × per_page` must not exceed 10,000 (see the warning below).

```bash
# Page 2 with 100 results per page
https://api.openalex.org/works?page=2&per_page=100
```

> **Warning:**
> **Basic paging limit:** You can only access the first 10,000 results (`page * per_page` must not exceed 10,000). Use cursor paging for more.

> **Note:**
> **100 is the supported maximum.** The API still accepts `per_page` up to 200 (above that is a `400`), an older limit; build on 100.

## Cursor paging

Cursor paging lets you access any number of results. It needs a [free API key](/api/authentication/) past the first page: without a key, `cursor=*` works, but following `next_cursor` returns a 401.

**Step 1:** Start with `cursor=*`

```bash
https://api.openalex.org/works?filter=publication_year:2020&per_page=100&cursor=*
```

**Step 2:** Get the `next_cursor` from the response:

```json
{
  "meta": {
    "count": 8695857,
    "per_page": 100,
    "next_cursor": "IlsxNjA5MzcyODAwMDAwLCAnaHR0cHM..."
  },
  "results": ["..."]
}
```

**Step 3:** Use `next_cursor` for the next page:

```bash
https://api.openalex.org/works?filter=publication_year:2020&per_page=100&cursor=IlsxNjA5MzcyODAwMDAwLCAnaHR0cHM...
```

Repeat until `next_cursor` is `null` and `results` is empty.

> **Note:**
> **Walking a search ranked by relevance.** When results are ordered by relevance (the default for `search=` and for a `.search` filter), works whose scores are nearly tied can trade places between your requests. A long walk can then repeat or skip a handful of works out of tens of thousands. A sort on a stored field, such as `sort=publication_date:desc` or `sort=cited_by_count:desc`, avoids that drift: in our checks, walks sorted that way returned every work once. It can't promise an exact walk, though: the index is updated while you page, so a work added, changed or removed during a long walk can still be missed or seen twice. Drop repeated IDs, and expect your total to differ slightly from `meta.count` when a walk spans an update:
>
> ```bash
> https://api.openalex.org/works?search=bibliographic%20retrieval%20reproducibility&sort=publication_date:desc&per_page=100&cursor=*
> ```

> **Note:**
> **Cursor paging also works with `group_by`.** To page through more than 200 groups, follow `next_cursor` exactly as shown above. Basic `page`-based paging (`page=2`, …) is *not* supported for grouped results — you must use cursor paging. See [Group](/api/grouping/#paging).

> **Warning:**
> **Don't use cursor paging to download the entire dataset.**
>
> - It takes days to page through /works or /authors
> - It puts heavy load on our servers
>
> Instead, use the [OpenAlex snapshot](/access/snapshot/) for bulk downloads. It's free, fast, and each record has the same shape as an API response (with [a few known differences](/access/snapshot/#how-the-snapshot-differs-from-the-api)).

## Jupyter notebook

See [this community notebook](https://github.com/ourresearch/openalex-api-tutorials/blob/main/notebooks/getting-started/paging.ipynb) for executable paging examples.
