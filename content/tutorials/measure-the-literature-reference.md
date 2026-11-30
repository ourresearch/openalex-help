---
title: "Full-Text Counting: Reference for Agents"
updated: 2026-11-30
subtitle: "Everything a coding agent needs to measure words and phrases across OpenAlex full text: matching rules, denominators, grouping, paging, cost and code."
description: "Reference for agents and scripts that count papers using a word or phrase in their full text with the OpenAlex API: has_fulltext, fulltext.search.exact, denominators, group_by and paging, high-cardinality groups, cost, and a Python function."
tags: ["recipes", "agents"]
card: "The full reference behind Measure the Literature with Full-Text Search: matching rules, denominators, paging, cost and code."
---
The short version, for people, is [Measure the Literature with Full-Text Search](/tutorials/measure-the-literature/). This page is the full reference for the coding agent doing the work.

## The method

A study of a word or phrase is a ratio: papers that use it, over papers that could have. Both counts come from `/works` with the same filters; the numerator adds the search term, last.

| Count | Request |
|---|---|
| Numerator | `/works?filter=has_fulltext:true,<filters>,fulltext.search.exact:<term>&group_by=<field>` |
| Denominator | `/works?filter=has_fulltext:true,<filters>&group_by=<field>` |

Divide group by group, joining on `key` (each entry in `group_by` has `key`, `key_display_name` and `count`). A key missing from a complete numerator means zero hits. Outside a browser, URL-encode spaces and quotes (`requests` and the CLI do it for you). Save the raw responses and the date: counts change as papers are added.

For a study of many words over the same population, fetch the denominator once and reuse it.

## What is matched

- **`has_fulltext:true`**: works whose full text we took from a PDF, more than 60 million, mostly open-access copies. Keep it in both requests: other works can match only on title, abstract and keywords.
- **`fulltext.search.exact`**: unstemmed matching in the title, abstract and full text together. Case-insensitive; a hyphen matches a space (`"AI-generated"` and `"AI generated"` find the same papers). Use it for counting.
- **Inflections**: `fulltext.search.exact:(delve OR delves OR delving OR delved)` (271,366 English full-text papers in 2024; the stemmed search finds 271,762).
- **`fulltext.search`** is stemmed, and can also match a work tagged with a [keyword](/data/keywords/) named like your phrase, which inflates counts for phrases like "large language model" ([Searching](/api/searching/#keywords-in-search)). Prefer `.exact`.
- **Phrases**: quote them, `fulltext.search.exact:"as an AI language model"`. **Boolean**: `AND`, `OR`, `NOT` in capitals, parentheses to group ([Boolean search](/api/searching/#boolean-search)). Wildcards work only with `.exact`. A comma inside a search term is part of the text, which is one reason to put the term last.
- **What a match is**: a paper whose title, abstract or full text contains the term at least once. There is no filter for the body alone, and the full text includes quotations, reference lists and acknowledgements. A paper about chatbots that quotes "as an AI language model" matches. Matches don't identify AI-written papers: read a random sample before reporting.
- **Dates**: `publication_year` is the work's year. The text we hold can come from a later version (a revised preprint), so a few hits before a term existed are expected; read them.

## Filters worth combining

Any [works filter](/api/filtering/) works in both requests:

| Filter | Example |
|---|---|
| Years | `publication_year:2019-2026`, `from_publication_date:2024-01-01` |
| Language | `language:en` (papers classified as English; omit for all languages) |
| Field, subfield, topic | `primary_topic.field.id:17`, `primary_topic.subfield.id:1702` |
| Institution, country | `authorships.institutions.id:I136199984`, `authorships.countries:US` |
| Funder | `funders.id:F4320306076` |
| Journal or repository | `primary_location.source.id:S4306400194` |
| Type, open access | `type:article`, `open_access.oa_status:gold` |
| Retractions | `is_retracted:true` |

## Grouping and paging

Small groupings fit in one response: `publication_year` (over a range), `primary_topic.field.id`, `primary_topic.subfield.id`, `type`, `language`, `open_access.oa_status`. A grouped response holds up to 200 groups; page with `cursor=*` and `meta.next_cursor` ([Grouping](/api/grouping/)), and each page is billed as a request. Works with no value for the field are hidden unless you add `:include_unknown`.

`authorships.countries`, `authorships.institutions.id` and `funders.id` are multi-valued: a paper with authors in two countries counts in both, so groups don't add up to the total. Countries come from authors' affiliations, not the paper's language or where the work was done.

### Journals, institutions and countries

These have hundreds to tens of thousands of groups. Don't page through all of them, and never join two truncated responses: a group missing from the numerator's first page isn't zero. Instead, take the top groups from the denominator, then count the numerator only for those, with an OR filter (up to 100 values with `|`):

```python
den = counts(base, "primary_location.source.id", max_pages=1)        # biggest 200 sources
top = sorted(den, key=lambda k: -den[k][1])[:50]                     # keep 50
ids = "|".join(k.rsplit("/", 1)[-1] for k in top)
num = counts(f"{base},primary_location.source.id:{ids},fulltext.search.exact:delve",
             "primary_location.source.id")                            # one request
```

`primary_location.source.id` groups by the paper's primary source, a journal or a repository; add `primary_location.source.type:journal` to keep journals only.

## Reading the numbers

1. **Always divide.** How many full texts we hold varies by year, field, country and source.
2. **Report hits and totals,** not just shares. A group with 3 hits in 1,000 papers is noise.
3. **Hold the mix constant for trends.** Dividing corrects for volume, not for which papers we hold. Check a trend inside one field and type (`type:article`). Example: "delve" in English computer-science articles, 2022-2026: 0.77%, 3.39%, 7.42%, 3.50%, 1.30%.
4. **Coverage.** Full text comes mostly from open-access PDFs, so the mix leans toward open-access venues. The current year is partial, and earlier years still grow as we add papers.

## Example results (30 Nov 2026)

"delve" in English full text by year: 2019 0.59% (13,118 of 2,234,278), 2022 0.58% (17,496 of 3,010,373), 2023 1.74% (60,970 of 3,512,795), 2024 3.69% (136,394 of 3,695,268), 2025 2.10% (83,409 of 3,963,159), 2026 to date 0.90% (35,170 of 3,895,352). By field in 2024: Computer Science 7.82%, Medicine 1.70%. "as an AI language model", English full text: 3 papers in 2021, 7 in 2022, 445 in 2023, 334 in 2024.

## Python

```python
import time
import requests

API = "https://api.openalex.org/works"
KEY = "YOUR_API_KEY"

def counts(filters, group_by, max_pages=5):
    """{key: (display_name, count)} for one grouped query, following cursors.
    Each page of 200 groups is a billed request; max_pages stops a runaway scan."""
    out, cursor, pages = {}, "*", 0
    while cursor and pages < max_pages:
        for attempt in range(5):
            r = requests.get(API, headers={"Authorization": f"Bearer {KEY}"}, timeout=60,
                             params={"filter": filters, "group_by": group_by, "cursor": cursor})
            if r.status_code not in (429, 500, 502, 503, 504):
                break
            time.sleep(2 ** attempt)
        r.raise_for_status()
        d = r.json()
        for g in d["group_by"]:
            out[g["key"]] = (g["key_display_name"], g["count"])
        cursor, pages = d["meta"].get("next_cursor"), pages + 1
    return out

def share(term, filters="publication_year:2019-2026", group_by="publication_year", lang="en", den=None):
    """Rows of (key, name, hits, total, share). Pass den= to reuse one denominator for many terms."""
    base = ",".join(p for p in ("has_fulltext:true", f"language:{lang}" if lang else "", filters) if p)
    den = den if den is not None else counts(base, group_by)
    num = counts(f"{base},fulltext.search.exact:{term}", group_by)
    return [(k, name, num.get(k, (name, 0))[1], n, num.get(k, (name, 0))[1] / n)
            for k, (name, n) in sorted(den.items()) if n]

for key, name, hits, total, s in share("delve"):
    print(name, hits, total, f"{s:.2%}")
```

Quote a phrase inside the term: `share('"as an AI language model"')`. All languages: `share("delve", lang=None)`.

## Getting the papers

Drop `group_by` and add `select=id,doi,title,publication_year&per_page=100` to list the matching works; page with `cursor`. For their text, the [content API](/access/fulltext/) serves the parsed TEI XML or PDF by work ID ($0.01 a file); [Audit the Literature with AI](/tutorials/audit-the-literature/) walks through it.

## Cost and limits

| Request | Cost |
|---|---|
| Numerator (has a `.search` filter), per page | $0.001 |
| Denominator (filters only), per page | $0.0001 |

A free [API key](/api/authentication/) includes $1 of usage a day: about 900 word-by-year studies. Each response reports its cost in the `X-RateLimit-Cost-USD` header. More: [Example costs](/access/example-costs/).
