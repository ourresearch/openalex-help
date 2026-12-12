---
title: "Semantic Search"
updated: 2026-12-12
description: "Find works by meaning using AI embeddings. Best for paragraph-length queries."
tags: ["api"]
source_id: "guides/semantic-search"
source_url: "https://developers.openalex.org/guides/semantic-search"
source_updated: "2026-05-05"
---
Semantic search returns works whose meaning is closest to your query, even when the wording differs. A query about "predicting drug toxicity from molecular structure" finds papers using "computational toxicology" or "QSAR" — words your search never mentioned.

```bash
https://api.openalex.org/works?search.semantic=predicting drug toxicity from molecular structure
```

## Long-text queries

Semantic search shines when you have a longer description — an abstract, a grant aim, or a paragraph from a paper you're writing. The richer the input, the better the matches.

```bash
# Paste your grant aim verbatim (URL-encoded)
https://api.openalex.org/works?search.semantic=We propose to integrate single-cell RNA-seq with spatial transcriptomics to map T-cell exhaustion in solid tumors and identify novel checkpoint targets.
```

**Without a [Member+ or Partner plan](/access/pricing/#annual-plans), a `search.semantic=` value can be at most 1,500 characters.** A longer one returns a `400` with `"error": "Search query too long"`, with no key, a free key, prepaid usage or a Member plan alike. Most abstracts fit; trim a longer text to its most telling 1,500 characters, or send it in [OQL](/access/oql/) by [`POST /`](/api/oql/#post-), as `get works where title-abstract is similar to ("…")`, which has no character cap. Member+ and Partner keys can send a longer `search.semantic=` value. Whatever the route, the first **2,000 characters** are used for matching and the rest is ignored.

## Combining with filters

Semantic search works with 17 [filters](/api/filtering/), and the [`select`](/api/selecting-fields/) parameter works as usual:

```bash
https://api.openalex.org/works?search.semantic=mRNA vaccine immunogenicity in older adults&filter=publication_year:>2020,is_oa:true&select=id,title,relevance_score
```

| About | Filters you can use |
|---|---|
| Authors | `author.id`, `authorships.author.id` |
| Institutions | `institution.id`, `institutions.id`, `authorships.institutions.id`, `authorships.institutions.lineage` |
| Source and funder | `primary_location.source.id`, `funders.id` |
| Year, type, language | `publication_year`, `type`, `language` |
| Open access and license | `is_oa`, `open_access.is_oa`, `primary_location.license` |
| Content | `has_abstract`, `has_fulltext`, `is_retracted` |

Any other filter (`cited_by_count`, `topics.id`, `country_code` and the rest) returns a `400` error that lists the supported ones. Only these fields are stored with the search vectors, which is what keeps semantic search fast over hundreds of millions of works.

`authorships.institutions.lineage` matches only the institution itself here: the search vectors store each work's own institutions, not their parents, so `authorships.institutions.lineage:I1294671590` finds works with an author at CNRS itself and leaves out works whose authors list only one of its 1,500-odd labs. In any other works query, lineage includes the children.

## How it works

OpenAlex embeds the title, abstract and venue name of every work with [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B), an open-source multilingual embedding model from Alibaba's Qwen team, into a 1,024-dimensional vector. At query time we embed your query with the same model and return the works closest in meaning. Because the model is multilingual, queries and works in languages other than English match well too. Among close matches, works with more citations get a small boost. For a query of three words or fewer, up to 20 more works join the results: the most-cited works whose title contains every word of the query, so that landmark papers aren't drowned out. A short query can therefore return up to 70 works.

## Limits

| Constraint | Value |
|------------|-------|
| Max input length | 1,500 characters below Member+ (longer is a `400`); 2,000 used for matching on Member+ and Partner, the rest ignored |
| Max results | 50 per query, or up to 70 for a query of three words or fewer |
| Paging | `per_page` up to 50, then `page=2`; cursor paging isn't supported |
| Rate limit | 1 request per second |
| Pricing | See [pricing by endpoint](/access/example-costs/) |

> **Note:**
> `search.semantic` can't be combined with any other search parameter (`search`, `search.exact`, `search.title` and the rest): use it alone, with filters if you like. The other search parameters can be combined with each other; see [Search](/api/searching/#exact-unstemmed-search).
