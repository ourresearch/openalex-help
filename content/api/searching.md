---
title: "Search"
updated: 2026-12-29
description: "Find entities using full-text search across titles, abstracts, and more"
tags: ["api"]
source_id: "guides/searching"
source_url: "https://developers.openalex.org/guides/searching"
source_updated: "2026-06-24"
---
The `search` parameter finds results matching a given text search. Search requests cost **\$1 per 1,000 calls** (vs. \$0.10 per 1,000 for list+filter requests), and so does a request with a `.search` filter such as `fulltext.search` or `title.search`; [rerank](#rerank) adds \$1 per 1,000. See [pricing](/access/example-costs/).

> **Tip:**
> **Looking for a person's works? Don't put their name in `search`.** On works, `search` matches titles, abstracts and full text, so a surname finds papers that mention or cite the person (and short surnames match other words). Find the person with `/authors?search=jennifer doudna`, then filter works by `authorships.author.id`; or match the printed byline with [`raw_author_name.search`](#searching-author-bylines-with-raw_author_namesearch).

```bash
# Works with "dna" in title, abstract, or fulltext, or tagged with the DNA keyword
https://api.openalex.org/works?search=dna
```

## What gets searched

Each entity type searches different fields:

| Entity | Searchable fields |
|--------|-------------------|
| Works | `title` and [`alternate_titles`](/data/works/attributes/#alternate_titles), `abstract`, `fulltext`, and [keywords](#keywords-in-search) |
| Authors | `display_name`, `display_name_alternatives` |
| Sources | `display_name`, `alternate_titles`, `abbreviated_title` |
| Institutions | `display_name`, `display_name_alternatives`, `display_name_acronyms` |
| Topics | `display_name`, `description`, and the names of the topic's keywords |
| Keywords | `display_name`, `display_name_alternatives` (its synonyms) |
| Publishers | `display_name`, `alternate_titles` |
| [Locations](/data/locations/) | `title` |

A work's `fulltext` is text we took from its PDF, so only works with [`has_fulltext:true`](/data/works/attributes/#has_fulltext) (more than 70 million) can match on words in their body. Every other work matches on its title, abstract and keywords.

## Keywords in search

A works search also finds papers by their [keywords](/data/keywords/). When a phrase of one to six words in your search is the name of a keyword, or one of its synonyms, a work matches if the phrase is in its text **or** the work carries that keyword. Every other word must still be in the text. So `remote work productivity` finds papers tagged `remote-work` that mention productivity, even if they say "telework" instead, but never a paper tagged only `productivity`. A search never returns fewer works than the same words in the text alone.

```bash
# Title, abstract, or keywords: what openalex.org searches by default
https://api.openalex.org/works?search.title_abstract_keywords="antimicrobial resistance"

# Title and abstract text only
https://api.openalex.org/works?search.title_and_abstract="antimicrobial resistance"
```

The first search finds 241,167 works, the second 118,920: the keywords add papers that say "antibiotic resistance" or "drug-resistant bacteria", papers in other languages, and papers with no abstract. Boolean and phrase searches work the same way, one term or quoted phrase at a time. The filter form is `title_abstract_keywords.search`, and in [OQL](/access/oql/) it's `title-abstract-keywords has (…)`. The broad search (`search=`, or the `fulltext.search` filter) also matches keywords.

## Text processing

OpenAlex uses [stemming](https://en.wikipedia.org/wiki/Stemming) and removes [stop words](https://www.elastic.co/guide/en/elasticsearch/reference/current/analysis-stop-tokenfilter.html) to improve results:

- Words like "the" and "an" are removed, except inside a short quoted phrase in a title or abstract search (see [Phrase matching](#phrase-matching))
- In institution, source, publisher and funder searches, small words don't have to match: `The University of Oxford` finds University of Oxford, and `Economic and Political Weekly` finds Economic & Political Weekly. A record whose whole name is what you typed ranks first or close to it, so `Genomics` finds the journal Genomics before BMC Genomics
- A search for "possums" also returns "possum"
- Searches match whole words only ("lun" won't match "lunar")
- A straight (') and a curly (’) apostrophe match each other: `Alzheimer's disease` also finds titles written `Alzheimer’s disease`
- In works search, a possessive also matches its bare word: `hartmann` finds "Hartmann's procedure" (`search.exact` keeps them apart)
- Upper and lower case don't matter: `Handball`, `HANDBALL` and `handball` are the same search
- Accents don't matter in work titles, abstracts and full text (in `search.exact` too), or in institution, source and author names: `naive Bayes` also finds `naïve Bayes`, `håndball` finds `handball`, and `Universite de Montreal` finds Université de Montréal
- A Persian half-space (zero-width non-joiner) can be typed or left out: `گوجه‌فرنگی` (with the half-space) finds the word written with a half-space, with a space or joined, and in abstracts `گوجه فرنگی` (with a space) finds the half-space spelling too

### Exact (unstemmed) search

Use `search.exact` to search without stemming:

```bash
https://api.openalex.org/works?search.exact=surgery
```

> **Note:**
> Works also take scoped search parameters: `search.title`, `search.title_and_abstract` and `search.title_abstract_keywords`, each with an `.exact` form. Each one can appear once per request, and several are combined with AND (`search=dna&search.title=cell`). A search and its own `.exact` form can't go together (`search` with `search.exact`, `search.title` with `search.title.exact`): that's a `400`. `search.semantic` can't be combined with any other search.

## Boolean search

Use `AND`, `OR`, `NOT` (uppercase) for complex queries. Surround phrases with double quotes for exact matching:

```bash
# Works about "elmo" AND "sesame street" but NOT "cookie" or "monster"
https://api.openalex.org/works?search=(elmo AND "sesame street") NOT (cookie OR monster)
```

> **Note:**
> Words not separated by boolean operators are treated as `AND`.
>
> Without parentheses, `NOT` binds tightest, then `AND`, then `OR`: `a AND b OR c` is `(a AND b) OR c`, and `a OR b AND c` is `a OR (b AND c)`. Words side by side are one `AND` group: `climate change OR warming` is `(climate change) OR warming`. Every response shows the grouping it ran, in OQL, at `meta.x_query.oql`.
>
> A minus sign doesn't exclude a word: `asthma -mice` finds works with both words. Write `asthma NOT mice`.

## Large Boolean queries

A long search sent by GET meets two limits: one on the `search=` parameter, one on the whole URL.

**`search=` takes at most 1,500 characters, unless you have a [Member+ or Partner plan](/access/pricing/#annual-plans).** A longer `search=` (or [`search.semantic=`](/api/semantic-search/)) value returns a `400`, with no key, a free key, prepaid usage or a Member plan alike:

```json
{
  "error": "Search query too long",
  "error_source": "openalex-api-proxy",
  "message": "Your search is too long (1510 characters; the limit is 1500). Very long pasted-text or Boolean searches are disproportionately expensive. ..."
}
```

The cap is on those two parameters only. The same query goes through, with no character cap, as:

- another search parameter: `search.exact=` (unstemmed), or a scoped one, `search.title=`, `search.title_and_abstract=`, `search.title_abstract_keywords=` and their `.exact` forms;
- a `.search` filter: `filter=fulltext.search:…` searches the same fields as `search=` (title, abstract, full text and keywords), and `title_and_abstract.search` and the other [search filters](#filter-based-search) work too;
- or a [`POST /`](/api/oql/#post-) with the query in OQL (below).

Member+ and Partner keys, and searches made on [openalex.org](https://openalex.org), have no character cap.

**The whole URL takes at most 8,190 bytes** (about 8 KB). That counts the path and query string with special characters percent-encoded: a space counts as one byte, and `(`, `)`, `"` and `:` count three each. A long search, such as a systematic review's Boolean query with hundreds of `OR` terms in `search.title_and_abstract=` (or in `search=` on Member+), can go over and return a `400`:

```json
{
  "error": "Request URL too long",
  "message": "Your request URL is 8291 bytes, over the 8190-byte limit (roughly 8 KB, mostly the 'search' value). Send the query as OQL in a POST body, which has no length limit, or split a large Boolean query into smaller chunks and combine the returned IDs client-side. See https://help.openalex.org/api/searching/#large-boolean-queries"
}
```

The error tells you the exact size. There are two ways around the limit, and neither loses any results.

**Send it by POST.** [`POST /`](/api/oql/#post-) takes the query as OQL in a JSON body, with no length limit, and returns the same results as the GET. Every response shows its own query in OQL at `meta.x_query.oql`, so run a short version of your search, copy that, and add the rest of your terms:

```bash
curl -X POST "https://api.openalex.org/?per-page=25" \
  -H "Authorization: Bearer $OPENALEX_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"oql": "get works with (climate AND (kelp OR seaweed OR ...)) in the title or abstract"}'
```

A POST is billed like the same request by GET, and it has the same [time limit](#when-a-search-runs-out-of-time). A very large search over full text (`search=`, "in the title, abstract, or full text") can still run out of time; the same terms in titles and abstracts run much faster (1,200 `OR` terms in about 3 seconds).

**Or split the `OR` list** into chunks, request each chunk separately, and take the union of the returned IDs client-side. The result is exactly the same set of works:

```text
# Instead of one query that is too long:
search=(termA OR termB OR ... OR termZ) AND climate

# Split the OR list and union the IDs from each request:
search=(termA OR ... OR termM) AND climate
search=(termN OR ... OR termZ) AND climate
```

Keep each chunk under both limits: 1,500 characters of `search=` (below Member+) and 8,190 bytes of URL. Combining results is exact because `(X AND (a OR b OR c OR d))` equals `(X AND (a OR b)) ∪ (X AND (c OR d))`. Sending your `api_key` in the `Authorization` header instead of the URL frees a little extra room.

> **Tip:**
> Each chunked request is billed independently, just like any other request, so splitting is not a way to reduce cost. Splitting to keep each piece at 5 or fewer operators, under the [search rate limit](/api/authentication/#per-second-limits), is fine too.

Past about **64 KB**, Cloudflare refuses the request before it reaches the API: you get a `414` with an empty body, or the connection drops on some HTTP/2 clients. POST avoids this too.

## When a search runs out of time

A list or `group_by` request gets up to **5 seconds** in our search engine, whether it comes by GET or `POST /` (OQL), from the API or from openalex.org. A search that needs longer is stopped at 5 seconds and answers with what it found by then. Its `meta` then carries `"timed_out": true`:

```json
"meta": {
  "count": 8998152,
  "db_response_time_ms": 5391,
  "timed_out": true
}
```

When `timed_out` is `true`, the `count`, the results and any groups are incomplete, and the same request can give a different count each time you run it, because how far a search gets in 5 seconds varies from run to run.

`timed_out` is also `true` when part of our search index fails to answer a query. The response then holds what the rest of the index found, so its `count`, results and groups are incomplete in the same way. Run the request again after a short wait.

On a cursor walk, a page with `timed_out` (for either reason) still gives a `next_cursor`, even when it holds fewer results than `per_page`, so the walk doesn't end there. There are two exceptions: a page that came back with no results has no `next_cursor`, and a walk with [`rerank=true`](#rerank) can end on a short `timed_out` page.

A response without `timed_out` is complete: run it again and you get the same count, unless the data changed in between (we update it every night).

The searches most likely to run out of time are long Boolean queries full of quoted phrases with wildcards (`"support hous*"`) or proximity pairs (`"affordab*" and "hous*" within 2 words of each other`), and big searches over full text. To get a complete answer:

- **Narrow the query.** Search titles and abstracts rather than full text, and use fewer wildcards.
- **Or split it.** Split a long `OR` list into smaller queries that each finish in time, and take the union of their IDs, as in [Large Boolean queries](#large-boolean-queries) above. Check each piece's `meta`: no `timed_out` means that piece is complete, so the union is complete too.

## Phrase and proximity search

### Phrase matching

Use double quotes to search for an exact phrase. Multi-word searches without quotes rank results higher when words appear close together.

Stop words count inside a short quoted phrase (four words or fewer besides the stop words) in title and abstract searches (`title.search`, `abstract.search`, `title_and_abstract.search`, `search.title`): `title.search:"vitamin A deficiency"` finds that phrase and not "vitamin D deficiency", and `title.search:"To be or not to be"` finds the titles that say it. Those words are then matched as typed, without stemming. A search with only stop words (`search.title=It`) also matches them as typed. The broad `search` parameter (and `fulltext.search`) still drops stop words.

```bash
# Exact phrase (few results)
https://api.openalex.org/works?search="fierce creatures"
```

```bash
# Words anywhere (more results)
https://api.openalex.org/works?search=fierce creatures
```

### Proximity search

Append `~N` to a quoted phrase to find the words within N positions of each other, without requiring an exact match:

```bash
# "climate" and "change" within 5 words of each other
https://api.openalex.org/works?search="climate change"~5
```

This works for phrases of any length, not just two words. `N` is the total number of position moves allowed to line up all the terms — a single budget shared across the whole phrase, letting the words be reordered or spread apart as long as the total displacement stays within `N`. Widening `N` returns more matches:

```bash
# the three words near each other, in any order
https://api.openalex.org/works?search="climate change policy"~10
```

To require two **separate** phrases near each other — rather than loosening one phrase — join two quoted operands with `~N`. Each operand keeps its own words adjacent, and the two operands must appear within `N` words of each other, in either order:

```bash
# "machine learning" and "neural network" within 5 words of each other,
# each phrase kept intact
https://api.openalex.org/works?search="machine learning"~5~"neural network"
```

## Wildcards and fuzzy search

### Wildcards

Use `*` to match zero or more characters and `?` to match exactly one character:

- **Trailing wildcard:** `machin*` matches "machine", "machines", "machinery"
- **Single-character wildcard:** `wom?n` matches "woman" and "women"

The search term must have at least 3 characters before the wildcard. Leading wildcards (e.g., `*ology`) are not supported.

A `?` in a title or a sentence is a question mark, so you can paste a title as it is: `search=Should we ditch impact factors?` finds that paper. A `?` is a wildcard inside a word (`wom?n`), and at the end of a word only in a one-word search: `search.exact=psoriati?` matches "psoriatic". A `*` on its own (a footnote mark in a pasted reference) is ignored.

The same goes for a `*` in pasted text on a works search. In a search of two or more words with no `AND`, `OR` or `NOT`, a `*` that could not be a wildcard is punctuation: at the start of a word (Markdown `*On Bullshit*`), after fewer than 3 characters (`A*`, `C*-algebras`) or doubled (`**`). On the default (stemmed) search, a `*` at the end of a word is also punctuation when the search has four or more words, so `search=Subclinical Vitamin D Deficiency in Postmenopausal Women with Low Vertebral Bone Mass*` finds that paper. One-word and short searches (`machin* learning`), Boolean searches and quoted phrases keep `*` as a wildcard.

Hyphenated and slashed terms are split into separate words by the search engine, so the 3-character rule applies to the last part. `e-cigarette*` matches "e-cigarette" and "e-cigarettes" (it runs as the adjacent words `e` + `cigarette*`), and `x-ray*` and `t-cell*` work the same way. `covid-19*` is rejected, because only `19` precedes the wildcard.

Wildcards require the **exact (unstemmed)** search — use `search.exact` (or the `fulltext.search.exact` filter), not the default `search`. The default `search` is stemmed, which strips the literal text before the wildcard at index time, so a wildcard there would return wrong results; OpenAlex rejects it with a `400` rather than return misleading matches.

On the other entities, a wildcard works wherever names are stored unstemmed: sources, institutions, publishers, funders, awards, authors and locations, in `search` and in any `.search` filter (`/sources?filter=display_name.search:universit*`). Topics, keywords, concepts and the short lists (countries, languages, types and so on) store stemmed text with no exact version, so a wildcard there answers `400`.

```bash
https://api.openalex.org/works?search.exact=machin*
```

Quotes around a **single** word make no difference: `search.exact="machin*"` behaves exactly like `search.exact=machin*` (a one-word "phrase" is just the word). Wildcards also work inside a multi-word quoted phrase, where they match as an adjacent phrase — see [Phrase matching](#phrase-matching) (e.g. `search.exact="smart* phone"`).

> **Tip:**
> To combine stemmed and truncated terms in one query — common in systematic-review search strategies — use the filter form so each term keeps its own matching: a stemmed `fulltext.search` filter alongside a wildcard `fulltext.search.exact` filter, e.g. `?filter=fulltext.search:treatment,fulltext.search.exact:psoriat*`.

### Fuzzy search

Append `~N` to a term to allow up to N character edits (insertions, deletions, or substitutions). The edit distance N can be 0, 1, or 2:

```bash
# Matches "machine", "machin", and other close variants
https://api.openalex.org/works?search=machin~1
```

The search term must have at least 3 characters before the `~`. This is useful for catching typos and spelling variations.

## Relevance score

Search results include a `relevance_score` property and are sorted by it (descending) by default. The score is based on:

- Text similarity to your search term
- Citation count. On works it's capped: citations raise the score by at most half (a paper with 100 citations gets 25% more, one with 5,000 about 50% more), so a famous paper that barely matches can't outrank a close match. On authors, sources, institutions and the other entities it isn't capped: the text score is multiplied by 1 + √(`cited_by_count`), so a much-cited record can outrank a closer name match
- A small bonus for works carrying a keyword your search names

## Rerank

Add `rerank=true` to a works search and the top 100 results are reordered by how well each one answers your search, judged by a decision model from each work's title, venue, year and type. Result 101 onward is exactly what you get without `rerank`.

```bash
https://api.openalex.org/works?search.title_abstract_keywords=remote work productivity&rerank=true
```

- Reranked results carry `rerank_score`, the model's probability that the work is a relevant result. `relevance_score` stays the text score, so inside the top 100 it is no longer in order.
- `meta.reranked` says whether the page's order came from the reranker. It is `false` on pages past result 100, and when the reranker didn't answer in time; you then get the normal order.
- Pages and cursors work as usual. With `cursor=*`, the first 100 results come in reranked order, then the walk continues in the normal order from result 101. It returns the same works as a walk without `rerank`, with no repeats and no gaps.
- The reranked order is computed once and kept for 24 hours, so paging through it is stable.
- **Rerank adds 10 credits to a page it reranks**: a search costs 10 credits, a reranked one 20 (\$2 per 1,000 calls). A page that comes back with `meta.reranked: false` (past result 100, or the reranker didn't answer) costs what it costs without `rerank`. The same rule applies on the [OQL](/api/oql/) door. openalex.org and the [Claude and ChatGPT connectors](/access/connector/) rerank by default. See [Example costs](/access/example-costs/).
- `rerank=true` needs a search sorted by relevance: with another `sort`, `group_by`, `sample` or `search.semantic` it returns a `400`.

## Semantic search

If you want to match by **meaning rather than keywords** — or if you're searching with a long input like an abstract or grant description — semantic search is a better fit. It uses AI embeddings to find conceptually related works even when the wording differs.

```bash
https://api.openalex.org/works?search.semantic=machine learning in healthcare
```

See the [Semantic Search guide](/api/semantic-search/) for examples, supported filters, and limits.

## Filter-based search

> **Warning:**
> **Two filter names are deprecated:** `default.search` (and `default.search.exact`), the old name of `fulltext.search`, and `raw_affiliation_strings.search`, the old name of `raw_affiliation_strings.search.exact`. Both still work and behave identically; use the new names. Every other `.search` filter is current.

The `.search` filter suffix searches a specific field rather than all searchable fields at once:

```bash
# Authors with "Einstein" in their name
https://api.openalex.org/authors?filter=display_name.search:einstein

# Works with "cubist" in the title only
https://api.openalex.org/works?filter=title.search:cubist
```

Several search filters have no `search` parameter form: `abstract.search`, `keyword.search`, `raw_author_name.search` and `raw_affiliation_strings.search.exact`. The `fulltext.search` filter searches a work's title, abstract, and full text together, the same fields as the `search` query parameter, and with no [character cap](#large-boolean-queries). Most search filters also have an unstemmed `.search.exact` form, such as `title.search.exact:surgery`; see [Exact (unstemmed) search](#exact-unstemmed-search).

A comma in a search filter's text is part of the text, so a pasted title works as it is: `filter=title.search:Music and British Culture, 1785`. See [Commas inside a value](/api/filtering/#commas-inside-a-value).

These filter-based searches cost the same $1 per 1,000 requests. For autocomplete use cases, use the [autocomplete endpoint](/api/autocomplete/) instead.

## Searching author bylines with `raw_author_name.search`

`raw_author_name.search` finds works where someone appears by a specific name-as-published — exactly the string in the byline of the paper. It has no `search` parameter equivalent, and it's the right tool for matching a person to their works.

> **Warning:**
> **It matches across all author names on the work, not within a single byline.** Each unquoted token can match a different author. A search for `raw_author_name.search:john smith` returns a work whose authors are `John Doe` and `Alice Smith` — neither person is named "John Smith," but the tokens appear somewhere in the byline list.

To scope a search to a single person (one byline), wrap the name in double quotes — the query becomes a phrase match against one `raw_author_name` at a time:

```bash
# Work-scoped: "john" and "smith" appear in *any* bylines (about 91,000 hits)
https://api.openalex.org/works?filter=raw_author_name.search:john smith

# Byline-scoped: works with an author named "John Smith" (about 2,400 hits)
https://api.openalex.org/works?filter=raw_author_name.search:"john smith"
```

### Allow middle names and initials with proximity (`~N`)

Append `~N` to a quoted name to allow up to N intervening tokens. This catches middle names and middle initials without dropping the byline scope:

```bash
# "Jane Smith" only — about 1,450 hits
https://api.openalex.org/works?filter=raw_author_name.search:"jane smith"

# Also matches "Jane M Smith" — about 2,860 hits
https://api.openalex.org/works?filter=raw_author_name.search:"jane smith"~1

# Also matches "Jane Marie Smith" — about 3,100 hits
https://api.openalex.org/works?filter=raw_author_name.search:"jane smith"~2
```

Wider slop also picks up co-author noise on common names — start narrow and widen only when you need more recall.

### Handle name variants with `OR`

The filter value supports Lucene `OR` between quoted phrases. Use one OR'd query (not multiple `raw_author_name.search:` clauses — those `AND` together and return nothing) to combine name forms:

```bash
# Comma-reversed byline ("Priem, Jason" → "Priem Jason")
https://api.openalex.org/works?filter=raw_author_name.search:"jason priem" OR "priem jason"

# First-initial form
https://api.openalex.org/works?filter=raw_author_name.search:"j priem" OR "priem j"
```

For a step-by-step walkthrough that uses these patterns to audit and correct an author profile's works, see the [Audit an Author Profile's Works recipe](/tutorials/audit-a-profile/).
