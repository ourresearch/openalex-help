---
title: "Keywords"
updated: 2026-12-12
description: "What a keyword is, how OpenAlex tags works with keywords, how the vocabulary changes, and what every attribute on a keyword object means."
tags: ["reference"]
source_id: "24736201130391"
source_url: "https://help.openalex.org/hc/en-us/articles/24736201130391-Keywords"
source_updated: "2026-03-06"
entity:
  example: "keywords/machine-learning"
  api: "keywords"
  linksTo:
    - "works"
---
A **keyword** is a short phrase saying what a work is about: `gut-microbiota`, `alphafold`, `urban-heat-island`. Keywords are OpenAlex's most specific [aboutness](/data/aboutness/) signal, much finer than [topics](/data/topics/). There are about 1.9 million keywords, and about 277 million works in the core corpus carry at least one (about 391 million counting the [expansion corpus](/data/works/corpus/)), typically five or six. A keyword's OpenAlex ID is a readable slug, so a keyword looks like `https://openalex.org/keywords/machine-learning`; fetch one at [`api.openalex.org/keywords/machine-learning`](https://api.openalex.org/keywords/machine-learning).

## About

A model reads each work's title, abstract and venue and writes the keywords a careful indexer would: what the work is about, not what kind of document it is. When a record says nothing about its subject (a bare dataset entry, a table of contents), the model returns no keywords rather than guess. That is why about 7.5% of works have none (13% counting the expansion corpus).

The model is a small open model (Qwen3-4B) trained to copy a frontier model (Claude Opus 5.5) acting as an indexer on about a million works. Its keywords are then folded into one vocabulary: spelling variants, plurals and synonyms are merged under one heading (`neanderthals` also covers "Neandertals"), and a keyword entered the vocabulary only once it described at least 100 works. That bar applied when the vocabulary was built: today about 9% of keywords have a [`works_count`](#works_count) under 100 and a few hundred have 0, for example when their works are pieces of other works, which `works_count` leaves out.

**When this updates.** New works get keywords the same night they are added. A work is tagged again when the words of its title or abstract change, but not when only its venue changes: up to 1 million of these re-tags run a night, and their keywords reach the API with the next night's update. A work that came out with no keywords is tagged again only when its text changes.

Each keyword on a work carries a `score`: the model's confidence in that keyword, from 0 to 1. Keywords are listed in the order the tagging model named them, not sorted by `score`. On the keyword object itself, [`works_count`](#works_count) and [`cited_by_count`](#cited_by_count) roll those assignments up across the corpus.

On 400 random works, an independent AI judge (OpenAI's GPT-6 Astra) rated 91% of these keywords accurate, against 44% for the previous, topic-derived ones. They match the keywords authors chose for their own papers about twice as often. Benchmarks, code, prompts, the vocabulary and the model weights are all open: [openalex-keywords (v3)](https://github.com/ourresearch/openalex-keywords/tree/main/v3), with the weights in the [v3.0 release](https://github.com/ourresearch/openalex-keywords/releases/tag/v3.0).

## The vocabulary changes

The keyword list is not fixed. New fields emerge, and keywords are added for them. Keywords get merged when they turn out to mean the same thing, and split when one label covers two meanings. If a keyword is wrong, or two keywords should be one, [tell us](https://openalex.org/help). Store keyword IDs with the date you fetched them, and expect some to change.

Each keyword has a one-sentence [`description`](#description) and, where one exists, a link to its [Wikidata](https://www.wikidata.org/) item in [`ids`](#ids). Each keyword also lists its related [topics](/data/topics/) (see [`topics`](#topics)): the topics its works fall in, each with the share of the keyword's works in that topic. Keywords sit beside the topic tree rather than under it: one keyword can relate to several topics, with different weights. Next, we'll look at joining keywords to other outside vocabularies like MeSH, and vector search over keywords.

## Good uses

- **Find what text search misses.** A keyword finds works whatever words their authors used, including works with no abstract. Search does this for you: the title, abstract and keywords search (openalex.org's default) matches a work when your words are in its title or abstract **or** a phrase you typed names one of its keywords (full recipe: [Finding papers with keywords](/how-to/finding-papers-with-keywords/)):

  ```
  https://api.openalex.org/works?search.title_abstract_keywords="antimicrobial resistance"
  ```

- **Map a field.** Filter to any set of works, then [`group_by=keywords.id`](/api/grouping/) to see what it is made of; add `group_by=publication_year` on a keyword filter to see its trend.
- **Find experts.** Filter on a keyword, then `group_by=authorships.author.id`.
- **Tag your own text.** The [text aboutness endpoint](/api/tag-aboutness/) returns keywords for any title and abstract, from the same model and vocabulary.

Keywords are specific by design; for broad summaries ("how much of this institution's work is chemistry?"), use [topics, subfields and fields](/data/aboutness/).

## Attributes

This is the canonical dictionary of every attribute on a **keyword** object. Attributes shared with other entities are documented once on [Common attributes](/data/common-attributes/); keyword-specific notes are below.

### `id`
*String.* The [OpenAlex ID](/data/#the-openalex-id-scheme) for this keyword. Unlike most entities, a keyword's ID is a readable slug rather than a letter-and-number code, e.g. `https://openalex.org/keywords/machine-learning`. See [Common attributes](/data/common-attributes/#id).

### `display_name`
*String.* The keyword's human-readable label, e.g. `machine learning`. See [Common attributes](/data/common-attributes/#display_name).

### `display_name_alternatives`
*List.* Other names for the keyword: abbreviations, spelling variants and close synonyms (e.g. `LHD` for `Large Helical Device`). Empty when there are none.

### `description`
*String.* One sentence saying what the keyword means, written by an AI model from the keyword and works that carry it. Machine-made: it can be wrong, and it improves as the vocabulary changes.

### `ids`
*Object.* External identifiers for this keyword, as URIs. Keyword-specific keys: `openalex` and, when a confident match exists, `wikidata` (about a fifth of keywords, which cover most keyword uses). Matches are machine-made. See [Common attributes](/data/common-attributes/#ids).

### `primary_topic`
*Object.* The keyword's main related [topic](/data/topics/), when one topic holds at least 20% of the keyword's works: `id`, `display_name`, `score`, and the topic's `subfield`, `field` and `domain`, the same shape as a work's [`primary_topic`](/data/works/attributes/#primary_topic). `score` is the share of the keyword's works that fall in this topic. `null` for broad keywords whose works spread across many topics (about 29% of keywords, e.g. "quantum fluctuations" or most place names); those still list their [`topics`](#topics).

### `topics`
*List.* The keyword's related topics: every topic holding at least 7% of the keyword's works, best first, each with the same fields as [`primary_topic`](#primary_topic). A keyword links to about two topics on average. Links come from the topics of the works that carry the keyword and are recomputed daily. On a judged sample, 92% of primary topics and 80% of the other links were acceptable.

### `works_count`
*Integer.* The number of works tagged with this keyword, in every corpus except pieces of other works. A keyword filter searches only the [core corpus](/data/works/corpus/) by default; add `corpus=all` to come close to this count (`/works?filter=keywords.id:remote-work&corpus=all`), which can still read a little higher because it also lists those pieces ([why](/data/common-attributes/#works_count)).

### `cited_by_count`
*Integer.* The total citations received by all works tagged with this keyword. See [Common attributes](/data/common-attributes/#cited_by_count).

### `works_api_url`
*String.* A ready-made [Works API](/data/works/#in-the-api) URL returning every work tagged with this keyword, e.g. `https://api.openalex.org/works?filter=keywords.id:keywords/machine-learning`. A convenience link: it's the same query you'd build with the [`keywords.id`](/data/works/attributes/#keywords) filter.

### `created_date`
*String.* The date this keyword was added to OpenAlex (`YYYY-MM-DDTHH:MM:SS`, an ISO 8601 date and time). See [Common attributes](/data/common-attributes/#created_date).

### `updated_date`
*String.* The [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) UTC timestamp of the last change to this keyword object. See [Common attributes](/data/common-attributes/#updated_date).

## In the API

The Keywords endpoint is at [`api.openalex.org/keywords`](https://api.openalex.org/keywords). Fetch a single keyword by its slug ID ([`/keywords/machine-learning`](https://api.openalex.org/keywords/machine-learning)) or a list, and [filter](/api/filtering/), [search](/api/searching/), [sort](/api/sorting/), [group](/api/grouping/), and [page](/api/paging/) over the fields above.

To find the works carrying a keyword, filter on the [Works](/data/works/) endpoint:

```
https://api.openalex.org/works?filter=keywords.id:machine-learning
```

To list every keyword related to a topic, filter keywords by topic: `topics.id` matches any related topic, `primary_topic.id` only the primary one.

```
https://api.openalex.org/keywords?filter=topics.id:T10283&sort=works_count:desc
```

For the full list of filterable, sortable, and groupable fields see the [Keywords API reference](/data/keywords/); for all endpoints see the [endpoints index](/api/endpoints/).
