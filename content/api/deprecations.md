---
title: "Deprecations"
updated: 2026-12-16
description: "Deprecated features and migration guides"
tags: ["api"]
source_id: "guides/deprecations"
source_url: "https://developers.openalex.org/guides/deprecations"
source_updated: "2026-02-18"
---
This page is a centralized reference for all deprecated features in the OpenAlex API. Use it to migrate old code and avoid using features that will be removed.

## Already Removed

These features have been removed from the API. Using them will cause errors.

### `host_venue` and `alternate_host_venues`

**Removed:** These Work object properties no longer exist.

**Replacement:** Use `primary_location` and `locations` instead.

**Migration:**

```diff
- work.host_venue.display_name
+ work.primary_location.source.display_name

- work.alternate_host_venues
+ work.locations
```

**Filter changes:**

```diff
- filter=host_venue.id:S123
+ filter=primary_location.source.id:S123

- filter=host_venue.publisher:P123
+ filter=primary_location.source.host_organization:P123
```

### `grants`

**Removed:** The `grants` property on Works has been removed.

**Replacement:** Use `funders` and `awards` for more comprehensive funding data.

**Migration:**

```diff
- work.grants[0].funder
+ work.funders[0].display_name

- work.grants[0].award_id
+ work.awards[0].funder_award_id
```

The new `awards` entity provides detailed award information including DOIs when available.

### `has_ngrams` filter

**Removed:** This filter no longer works.

**Replacement:** Use `has_fulltext` instead.

```diff
- filter=has_ngrams:true
+ filter=has_fulltext:true
```

### `sustainable_development_goals_aurora` on Works

**Removed:** 2 November 2026, as announced. Added in October 2026 as a deprecated field, it held the Aurora classifier's SDG tags as they stood when OpenAlex switched [`sustainable_development_goals`](/data/works/attributes/#sustainable_development_goals) to its own classifier. A `select` that names it now returns HTTP 400.

**Replacement:** Use `sustainable_development_goals`. See [SDGs](/data/sdgs/#the-old-aurora-tags-removed).

```diff
- work.sustainable_development_goals_aurora
+ work.sustainable_development_goals
```

### `last_known_institution` (singular) on Authors

**Removed:** Authors no longer have it, and `select=last_known_institution` returns HTTP 400.

**Replacement:** Use `last_known_institutions` (plural): a list of every institution on the author's most recent papers. Show them all, not only the first: the first is only the one on the most of those papers, none is marked as the main one, and the author may have moved since.

```diff
- author.last_known_institution
+ author.last_known_institutions  # a list
```

### `x_concepts` on Sources and Institutions

**Removed:** Sources and institutions no longer have `x_concepts`. Authors still do, for now ([below](#x_concepts-on-authors)).

**Replacement:** Group their works by topic, e.g. `/works?filter=primary_location.source.id:S137773608&group_by=topics.id`.

### `volume` on Works

**Removed 14 November 2026:** the `volume` object on works, and the `volume.id` filter, sort and group_by. They answer an error that names the replacement.

**Replacement:** [`parent_works`](/data/works/attributes/#parent_works). A chapter's book is now one of its parent works, with `link_type: "subwork"`. `parent_works` also covers the other part-of links (figures, files, data series), and a work can have more than one parent.

**Migration:**

```diff
- work.volume.id
+ work.parent_works[].id        (the entry whose link_type is "subwork")

- filter=volume.id:W3109397498
+ filter=parent_works.id:W3109397498

- group_by=volume.id
+ group_by=parent_works.id

- select=volume
+ select=parent_works
```

`biblio.volume`, the volume number printed in a citation, is unchanged.

## Scheduled Changes

### Relationships renamed link types

**Changed Monday 7 December 2026**; the old works filter names are read until 1 March 2027. The vocabulary of links between works, called relationships since 14 November 2026, is now called **link types**, with the field `link_type`. "Relationship" also names the parent, child and related links between institutions, so we use one word for one thing. Every value keeps its name except the part-of kinds, which changed in the same release: `volume` and `part` went away, and their links become `subwork` or `component` ([Part-of link types](#part-of-link-types-subwork-component-and-data-series), below). One value is new: [`review`](/data/link-types/#reviews), live now on `/links` (it never appears in `parent_works`).

**What the API serves:**

- The endpoint [`/link-types`](https://api.openalex.org/link-types) and single records like [`/link-types/review`](https://api.openalex.org/link-types/review), with IDs `https://openalex.org/link-types/<value>`.
- `link_type` on every [`/links`](/data/links/) result, as a full ID (`https://openalex.org/link-types/citation`). `/links` dropped the old `relationship` early, on 24 November 2026, before links were announced: results carry only `link_type`, and the `relationship:` filter answers an error naming `link_type`.
- `link_type` on every entry of a work's [`parent_works`](/data/works/attributes/#parent_works), as a short value (`component`). The old `relationship` beside it left on 7 December 2026.
- The filters `link_type:` on `/links` and `parent_works.link_type:` on works, and `group_by=parent_works.link_type`. Group keys are the same short values under either name.

**The snapshot** carries only `parent_works[].relationship` until 6 December and only `parent_works[].link_type` from the 7 December snapshot. Code that reads `link_type` and falls back to `relationship` works on both, and on older snapshot files you keep.

**On 7 December:**

| Before | From 7 December |
|---|---|
| `/relationships`, `/relationships/<value>` and every path under them, and `/work-relationships/...` | Answer exactly as the same path under `/link-types` does (a `200`, not a redirect), until at least 1 March 2027. Point your code at `/link-types` |
| Link type IDs `https://openalex.org/relationships/<value>` | `https://openalex.org/link-types/<value>`. The API still accepts the old form as input until 1 March 2027. If you store these IDs or join on them, map `/relationships/` to `/link-types/` |
| `relationship` on `/links` results | Already removed (24 November 2026): read `link_type` |
| `parent_works[].relationship` on works | Removed: read `parent_works[].link_type` |
| Filter `relationship:` on `/links` | Already removed (24 November 2026): an error that names `link_type` |
| Filter and group_by `parent_works.relationship` on works | Still work, read as `parent_works.link_type`, until 1 March 2027; then an error that names the new name |

**A large update that day.** The 83.6 million works that have parent works (about a fifth of all works) take a new `updated_date` on 7 December, so a copy kept up to date by `updated_date` (the API's `from_updated_date` filter, or the snapshot's updated files) receives each of them again, with the new name and the new [part-of values](#part-of-link-types-subwork-component-and-data-series). If you sync that way, plan for that day's update being several times its usual size.

**Migration:**

```diff
- https://api.openalex.org/relationships
+ https://api.openalex.org/link-types

- link["relationship"]                       # https://openalex.org/relationships/citation
+ link["link_type"]                          # https://openalex.org/link-types/citation

- work["parent_works"][0]["relationship"]    # component
+ work["parent_works"][0]["link_type"]       # component  (snapshot: p.get("link_type") or p.get("relationship"))

- /links?filter=target:W2741809807,relationship:component
+ /links?filter=target:W2741809807,link_type:component

- /works?filter=parent_works.relationship:component
+ /works?filter=parent_works.link_type:component

- /works?group_by=parent_works.relationship
+ /works?group_by=parent_works.link_type
```

### Part-of link types: subwork, component and data series

**Changed Monday 7 December 2026**, in the same update as the rename above; the `volume` filters are read until 1 March 2027. A DOI is not always a work someone would list on their CV: a chapter in an edited book is, a figure or a data file is not. So the part-of [link types](/data/link-types/#subworks-components-and-data-series) go from four to three, and every part-of link is sorted again by whether the piece stands on its own. The link, not the work's type, then decides what the default view shows and what counts.

- **`subwork`** (new): a work in its own right published inside a larger work, such as a chapter in an edited book, a paper in a proceedings volume or a signed encyclopedia entry. It shows and counts like any work.
- **`component`** (redefined): a piece that depends on its whole and is not a work of its own, such as a figure, supplement, data file or a book's front matter. Unless it is also a subwork, it is left out of the default view and of the counts on authors, institutions and sources.
- **`data-series`** (unchanged): one record of a data series, treated like a component.

`volume` and `part` go away. Every book chapter is a subwork for now; a book's front matter and unsigned entries, and the files of a dataset, are components; other pieces declared part of another work go by their type for now (traditional types are subworks, the rest components). Citations to a component stay on the component.

| Before | From 7 December |
|---|---|
| Part-of values `volume`, `component`, `data-series`, `part` | `subwork`, `component`, `data-series`, in `parent_works`, on `/links` and `/link-types`, in `group_by` and in the snapshot |
| Filter `parent_works.link_type:volume`, and `link_type:volume` on `/links` | Still work, read as `subwork`, until 1 March 2027; then an error. They can return some works they didn't before (pieces once linked as `part` that are subworks now), and no longer return front matter |
| Filter `parent_works.link_type:part`, and `link_type:part` on `/links` | An error that names `subwork` and `component` |
| The default view leaves out works with `has_parent_work:true` and `is_traditional:false` | It leaves out works with a `component` or `data-series` link and no `subwork` link, whatever their type. `include_parts=true` still brings them all back, and so does a filter on `parent_works.link_type`, `parent_works.id`, `has_parent_work` or `lineage` |
| Filters `doi`, `openalex` (`ids.openalex`), `pmid`, `pmcid`, `arxiv` and `mag` don't find hidden pieces | They find them, as they already find pulled works; `include_parts=false` keeps them out. `/works/W…` always answered and still does |
| Components and data-series records count toward an author's, institution's and source's `works_count`, `cited_by_count`, `counts_by_year` and `summary_stats` | The works the default view leaves out don't count. An author whose works include many data files or data-series records sees the biggest drop |

**The snapshot** carries the new values from the 7 December daily snapshot (and the January 2027 public release), in the same re-sent works as the rename above. Hidden works stay in the snapshot. If you compute author, institution or source counts from it, leave out works with a `component` or `data-series` link and no `subwork` link.

**Migration** (`include_parts=true` needs no change):

```diff
- /works?filter=parent_works.link_type:volume
+ /works?filter=parent_works.link_type:subwork

- /works?filter=parent_works.link_type:part
+ /works?filter=parent_works.link_type:subwork|component     # no exact match for old part: pick subwork, component or both

- /links?filter=target:W3109397498,link_type:volume
+ /links?filter=target:W3109397498,link_type:subwork

- /works?filter=has_parent_work:true,is_traditional:false          # what the default view leaves out
+ /works?filter=parent_works.link_type:component|data-series,parent_works.link_type:!subwork
```

## Deprecated (Still Working)

These features still work but are not recommended. They will be removed in the future.

### Concepts Entity

> **Warning:**
> Concepts are deprecated in favor of **Topics**. We will continue to provide Concepts on Works, but we are not actively maintaining, updating, or providing support for them.

**Replacement:** Use [Topics](/data/topics/) instead.

**Why Topics are better:**

| Feature | Concepts | Topics |
|---------|----------|--------|
| Count | ~65,000 | ~4,500 |
| Hierarchy | 6 levels | 4 levels (domain → field → subfield → topic) |
| Source | Microsoft Academic Graph | OpenAlex native (with CWTS) |
| Status | Deprecated | Active |

**Migration:**

| Concepts | Topics |
|----------|--------|
| `work.concepts` | `work.topics` |
| `work.concepts[0].id` | `work.primary_topic.id` |
| `/concepts` endpoint | `/topics` endpoint |
| `filter=concepts.id:C123` | `filter=topics.id:T123` |

```diff
- /works?filter=concepts.id:C86803240
+ /works?filter=topics.id:T10234
```

### `x_concepts` on Authors

**Deprecated:** The `x_concepts` property on Authors will be removed. (It is already gone from Sources and Institutions; see [above](#x_concepts-on-sources-and-institutions).)

**Replacement:** Use an author's `topics`, or group their works by topic.

```diff
- author.x_concepts
+ # Use: /works?filter=authorships.author.id:A123&group_by=topics.id
```

### `include_xpac` parameter and `is_xpac` filter

> **Warning:**
> The legacy corpus controls are deprecated in favor of the first-class `corpus` parameter (added August 2026). They still work, but new code should use `corpus=` — and a request that combines `corpus=` with either legacy control returns an error.

**Replacement:** Use [`corpus=core|expansion|all`](/data/works/corpus/) instead.

**Migration:**

```diff
- /works?include_xpac=true
+ /works?corpus=all

- /works?filter=is_xpac:true&include_xpac=true
+ /works?corpus=expansion
```

The [`is_xpac`](/data/works/attributes/#is_xpac) *attribute* on work objects is not deprecated — it's still the way to tell which results in a `corpus=all` response came from the expansion.

## Concept Filters (Deprecated)

These filters still work, but they filter by concept, and concepts are deprecated. They are not aliases of the topic filters: concepts and topics are different vocabularies, so moving to topics means choosing the topics you want.

| Deprecated filter | On | What it does | Use instead |
|-------------------|----|--------------|-------------|
| `concepts.id` (also `concept.id`) | works | Works tagged with a concept: `concept.id:C86803240` (Biology) finds about 47M | `topics.id`, or `topics.subfield.id` / `topics.field.id` for broader groups |
| `x_concepts.id` (also `concepts.id`, `concept.id`) | authors | Authors whose works carry a concept | `topics.id` on authors |

`x_concepts.id` is not a works filter: on `/works` it returns HTTP 400.

## Historical: Polite Pool

Before February 2026, OpenAlex used a "polite pool" system where you could get higher rate limits by including `mailto=you@example.com` in your requests.

**This system has been replaced by API keys.**

- `mailto` no longer raises your limits. Basic use works with no key at all; a free [API key](/api/authentication/) gives you your own $1 a day.
- `mailto` isn't ignored, though. Without a key, a request that names a real address in `mailto` counts against two budgets: its network's keyless $0.10 a day, and a $1 daily budget shared by every network that sends that same address. When either is spent, the request gets a `429` until that budget's daily reset (its `Retry-After` header says when), even from a network with budget left. Placeholder addresses (`you@example.com` and the like) don't share a budget: they count like a request with no `mailto`.
- If your code still sends `mailto`, send a free key instead.
- See the [announcement](https://groups.google.com/g/openalex-users/c/rI1GIAySpVQ) for details

## Timeline

| Feature | Status | Action Required |
|---------|--------|-----------------|
| `host_venue` | Removed | Migrate to `primary_location` |
| `grants` | Removed | Migrate to `funders` / `awards` |
| `has_ngrams` | Removed | Migrate to `has_fulltext` |
| Concepts | Deprecated | Migrate to Topics |
| `x_concepts` | Removed from sources and institutions; deprecated on authors | Use topics |
| `last_known_institution` | Removed | Use `last_known_institutions` |
| Polite pool | Replaced | Use API keys |
| `include_xpac` / `is_xpac` filter | Deprecated | Migrate to `corpus=` |
| `sustainable_development_goals_aurora` | Removed (2 November 2026) | Use `sustainable_development_goals` |
| `volume` on works, `volume.id` | Removed (14 November 2026) | Use `parent_works`, `parent_works.id` |
| `/relationships`, `relationship` | Renamed; removed from `/links` 24 November 2026, from works 7 December 2026 (old works filter names read until 1 March 2027) | Use `/link-types`, `link_type` |
| Link types `volume` and `part` | Replaced 7 December 2026 (`volume` filters read until 1 March 2027; `part` an error) | Use `subwork` and `component` |

## Staying Updated

For announcements about deprecations and breaking changes:
- Join the [OpenAlex User Group](https://groups.google.com/g/openalex-users) for announcements
- Follow [@OpenAlex_org](https://twitter.com/openalex_org) on Twitter
