---
title: "Sort"
updated: 2026-12-12
description: "Order results by a field"
tags: ["api"]
source_id: "guides/sort"
source_url: "https://developers.openalex.org/guides/sort"
source_updated: "2026-02-17"
---
Use the `sort` parameter to order results by a property:

```bash
# Works sorted by citation count (highest first)
https://api.openalex.org/works?sort=cited_by_count:desc

# Sources in alphabetical order
https://api.openalex.org/sources?sort=display_name
```

## Default order

Without a `sort`, results come in this order:

| Request | Default order |
|---------|---------------|
| Any search (`search=` or a `.search` filter) | Best match first (`relevance_score:desc`) |
| Works, no search | Most cited for their age first: the highest [`cited_by_percentile_year.max`](/data/works/attributes/#cited_by_percentile_year) first, ties broken by `cited_by_count`. A recent paper with few citations can rank above an older one with more. For plain citation count, use `sort=cited_by_count:desc` |
| Every other entity, no search | Most works first (`works_count:desc`) |

A list response names the order it used in `meta.x_query.order` ("most cited (age-adjusted) first", "best matches first", "most works first").

## Common sortable fields

| Field | Description |
|-------|-------------|
| `display_name` | Alphabetical order |
| `cited_by_count` | Number of citations |
| `works_count` | Number of works |
| `publication_date` | Publication date (works only) |
| `relevance_score` | Search relevance (requires search filter) |

## Sort direction

By default, sort is ascending. Append `:desc` for descending (a leading minus, `sort=-cited_by_count`, isn't accepted: it returns a `400`):

```bash
# Ascending (default)
https://api.openalex.org/works?sort=publication_date

# Descending
https://api.openalex.org/works?sort=publication_date:desc
```

## Multiple sort keys

Sort by multiple properties using commas:

```bash
# Sort by year descending, then by relevance score
https://api.openalex.org/works?search=bioplastics&sort=publication_year:desc,relevance_score:desc
```

> **Note:**
> Sorting by `relevance_score` requires an active search. An error is thrown otherwise.

> **Note:**
> Sorting works by `created_date` or `updated_date` (only works sort by these dates) needs a Member+ or Partner plan, like the [sync filters](/api/filtering/#sync-filters-member-and-partner): it shows what changed, and keeping up to date is the paid service. Every other sort is free.
