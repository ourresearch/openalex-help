---
title: "Measure the Literature with Full-Text Search"
updated: 2026-11-30
subtitle: "How often do papers say \"delve\", and since when? Two API requests answer it across more than 60 million full texts."
description: "Count how many papers use a word or phrase in their full text, by year or field, with two OpenAlex API requests: no downloads, no parsing. The recipe, how to read it, and what it costs."
tags: ["recipes", "agents"]
card: "Word and phrase trends across 60M+ full texts in two requests: the easy way to study AI-style writing and other language change."
---
To learn how often papers use a word like "delve", and when that changed, researchers have been downloading millions of papers and parsing them. You don't need to: OpenAlex searches the full text of more than 60 million papers and counts the matches for you, by year or field, in one request.

## The two-request recipe

Send two requests and divide. Request 1 counts the English full-text papers that use the word, by year. Request 2 counts all English full-text papers, by year.

Request 1:

```text
https://api.openalex.org/works?filter=has_fulltext:true,language:en,publication_year:2019-2026,fulltext.search.exact:delve&group_by=publication_year
```

Request 2:

```text
https://api.openalex.org/works?filter=has_fulltext:true,language:en,publication_year:2019-2026&group_by=publication_year
```

Paste them into a browser to try them. For more than a few requests, add `&api_key=YOUR_KEY` ([get a free key](/api/authentication/)).

`has_fulltext:true` keeps works whose PDF text we hold. `fulltext.search.exact` finds the word, unstemmed, in a work's title, abstract or full text; capitals don't matter. Request 1 divided by Request 2 (live, 30 Nov 2026):

| Year | Papers using "delve" | English full-text papers | Share |
| --- | --- | --- | --- |
| 2019 | 13,118 | 2,234,278 | 0.59% |
| 2020 | 15,483 | 2,639,353 | 0.59% |
| 2021 | 15,510 | 2,814,834 | 0.55% |
| 2022 | 17,496 | 3,010,373 | 0.58% |
| 2023 | 60,970 | 3,512,795 | 1.74% |
| 2024 | 136,394 | 3,695,268 | 3.69% |
| 2025 | 83,409 | 3,963,159 | 2.10% |
| 2026 (so far) | 35,170 | 3,895,352 | 0.90% |

These are shares of the English full text we hold, not of all research. The jump in 2023 and 2024 matches [published studies of AI-style words in papers](https://arxiv.org/abs/2406.07016). The drop since holds within a single field and type too (computer-science articles: 7.42% in 2024, 3.50% in 2025), so it isn't only a change in which papers we hold.

## Ask a new question

Keep the same filters in both requests, and change one thing:

- **The word.** Count every form at once: `fulltext.search.exact:(delve OR delves OR delving OR delved)`. Or a phrase: `fulltext.search.exact:"as an AI language model"` (445 papers in 2023).
- **The grouping.** For fields in 2024, set `publication_year:2024` and `group_by=primary_topic.field.id` in both requests: Computer Science 7.82%, Medicine 1.70%. `type` and `language` work the same way.
- **A filter.** A field, a funder, an institution, an open-access status.

Journals, institutions and countries have more than 200 groups, so they take a few more requests: see [the full reference](/tutorials/measure-the-literature-reference/#journals-institutions-and-countries).

To read the papers behind a count, drop `group_by` and add `select=id,doi,title,publication_year&per_page=100`.

## Read it right

1. **Always divide.** How many full texts we hold changes by year, field and country.
2. **A match isn't proof of AI writing.** It counts papers, not occurrences, and the word can sit in a quotation, a reference list or a paper about AI. Read a sample of the matches before you publish.
3. **Choose the population on purpose.** `language:en` counts papers classified as English; leave it out to count all languages. For Brazil in 2024, the "delve" share is 2.76% of English papers and 0.98% of all papers. Use the same choice in both requests.
4. **Check a trend inside a stable slice** (one field, `type:article`) before reading it as a change in writing.

## Cost and next steps

A full-text count (Request 1) costs $0.001; Request 2 costs $0.0001. A free API key includes $1 of usage a day, enough for about 900 word-by-year studies.

Hand a coding agent this page's Markdown (add `.md` to the URL) and [the full reference](/tutorials/measure-the-literature-reference/). Need the papers' text itself, not counts? See [Audit the Literature with AI](/tutorials/audit-the-literature/) and [Fulltext](/access/fulltext/).
