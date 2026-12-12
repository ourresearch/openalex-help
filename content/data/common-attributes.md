---
title: "Common attributes"
updated: 2026-12-12
description: "The attributes that appear on nearly every OpenAlex entity — id, ids, display_name, counts_by_year, summary_stats, and the rest — documented once."
tags: ["reference"]
---
A handful of attributes appear on nearly every OpenAlex entity. They mean the same thing everywhere, so they're documented here once; each entity's own [attribute dictionary](/data/works/attributes/) links back to this page rather than repeating them.

## Identity

### `id`
*String.* The canonical [OpenAlex ID](/data/#the-openalex-id-scheme) for this entity, as a URL, e.g. `https://openalex.org/A5023888391`. Stable and never reused; if the entity is later [merged](/data/#merged-entities) into another, requests for this ID usually return the survivor (best effort, not a permanence promise).

### `ids`
*Object.* All known identifiers for this entity, expressed as URIs where possible, keyed by namespace — always `openalex`, plus whichever external IDs apply to the entity type (`doi`, `orcid`, `ror`, `issn_l`, `wikidata`, `mag`, …). A key with no known value is left out on some entities (works, topics) and present as `null` on others (authors, sources, institutions, publishers, funders, concepts), so check for both.

### `display_name`
*String or null.* The entity's name — a work's title, an author's name, a source's title, an institution's name. Every entity has one, except a [work](/data/works/attributes/#title) or [award](/data/awards/#display_name) that no source gives a title, where it is null.

## Scale & influence

### `works_count`
*Integer.* How many works are associated with this entity — authored by an author, published in a source, affiliated with an institution, tagged with a topic, and so on. For [works](/data/works/) themselves this field is absent.

**What it counts:** works in every corpus, the [expansion corpus](/data/works/corpus/) and [pulled works](/data/works/pulled/) (retracted, withdrawn or removed) included, except pieces of other works: [components](/data/works/corpus/#components-of-other-works-are-left-out-too) (a figure, a data file, a book's front matter) and single records of a data series. A works list shows only the core corpus without pulled works by default, so the matching works filter usually comes out lower; the same filter with `corpus=all` lists the pieces too, so it can read higher: a little for most entities, a lot where pieces are common (the `dataset` [type](https://api.openalex.org/work-types/dataset) counts about 31 million works, while [`type:dataset` with `corpus=all`](https://api.openalex.org/works?filter=type:dataset&corpus=all) lists about 80 million, most of them pieces of other datasets). No works query gives exactly this number. For example, the topic [T12618](https://api.openalex.org/topics/T12618) counts about 4.78 million works, while [`filter=primary_topic.id:T12618`](https://api.openalex.org/works?filter=primary_topic.id:T12618) lists about 2.5 million and [the same with `corpus=all`](https://api.openalex.org/works?filter=primary_topic.id:T12618&corpus=all) about 4.79 million (December 2026). Counts are rebuilt every night, so they can also trail a live query by a day's changes. Pieces have been left out since 7 December 2026; an author's, institution's or source's `cited_by_count`, `counts_by_year` and `summary_stats` leave out the same works.

### `cited_by_count`
*Integer.* The total number of [citations](/data/works/attributes/#cited_by_count) this entity has received — summed across all of its works for non-work entities. Recomputed as the graph updates, so it drifts upward over time. From 7 December 2026, an author's, institution's or source's count leaves out the same works its `works_count` does, so it can also go down.

### `summary_stats`
*Object.* A few precomputed bibliometric indicators for the entity:

- `2yr_mean_citedness` — a [journal impact factor](https://en.wikipedia.org/wiki/Impact_factor)-style 2-year mean citedness: the citations received in the last full calendar year by the entity's works published in the two years before it, divided by the number of those works. In 2026 that is the 2025 citations to works published in 2023 and 2024, read from each work's [`counts_by_year`](/data/works/attributes/#counts_by_year); the window moves on 1 January. Every work counts (sources and publishers leave out peer reviews), so unlike the Journal Impact Factor the denominator is not limited to articles and reviews.
- `h_index` — the [h-index](https://en.wikipedia.org/wiki/H-index).
- `i10_index` — the number of works with at least 10 citations.

These are convenience metrics; for anything rigorous, compute over the underlying works. Not available on works.

### `counts_by_year`
*List.* Per-year rollup of the entity's activity, each element `{ year, works_count, cited_by_count }` (author, source, institution and funder objects also carry `oa_works_count`). Handy for sparklines and trend lines.

- `works_count` (and `oa_works_count`) counts the entity's works **published** in that year.
- `cited_by_count` counts the citations the entity's works **received** in that year, whenever those works were published. It is the sum of the works' own [`counts_by_year`](/data/works/attributes/#counts_by_year), so it means the same thing as on a work. A year in which the entity was cited but published nothing appears with `works_count: 0`.
- Citations are binned by year from 2012, so earlier years show `cited_by_count: 0`. Years after the current one never appear, and years with neither works nor citations are left out.
- How far back the list goes depends on the entity type: every publication year for authors, sources and funders; from 2010 for institutions; from 2014 for publishers.

**The array's sort direction is not consistent across entity types** — always sort by `year` yourself before slicing the most-recent N.

## Provenance timestamps

### `created_date`
*String.* When this entity was first added to OpenAlex, as an [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) date and time, e.g. `2016-06-24T00:00:00`. Works, authors and sources record only the day, so their time is always `00:00:00`; awards add milliseconds and a `Z` (`2026-07-13T04:19:57.000Z`). The first 10 characters are the date. A work's `created_date` never moves later, even when its record is rebuilt ([works](/data/works/attributes/#created_date)).

### `updated_date`
*String.* The datetime this entity's record last changed (an [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) datetime). It moves for routine changes too, such as a new citation, not only for metadata edits.

Two exceptions, if you keep a copy current by `updated_date` (snapshot partitions or `from_updated_date`):

- **On works, three fields change without moving it:** [`fwci`](/data/works/attributes/#fwci), the `value` of [`citation_normalized_percentile`](/data/works/attributes/#citation_normalized_percentile) and [`cited_by_percentile_year`](/data/works/attributes/#cited_by_percentile_year) are recomputed every night for every work (a large share shift a little each time, so moving `updated_date` for them would send you most of the corpus every day). Each day's full snapshot has that night's exact values, so a copy kept current by `updated_date` refreshes these three separately: read just those columns for every work from the day's Parquet, about 6 GB ([how](/access/sync/#keeping-fwci-and-the-percentiles-current)). The API's are within 1% of them ([how fresh](/data/works/attributes/#fwci)). The percentile's `is_in_top_10_percent` and `is_in_top_1_percent` flags do move it (from 30 October 2026).
- **A change to every record at once can leave it unmoved**, so that syncing customers don't re-download the whole database for one field. Each such change is announced with what to reload, in the snapshot's `RELEASE_NOTES.txt` or on the field's own page: in October 2026, work `keywords`, [`sustainable_development_goals`](/data/sdgs/), [`related_works`](/data/works/attributes/#related_works) and [`created_date`](/data/works/attributes/#created_date).

## In the API

These fields are selectable, and most are filterable and sortable, on every entity endpoint — see [Selecting fields](/api/selecting-fields/) and [Filtering](/api/filtering/). The exact operations each field supports are listed in that entity's attribute dictionary.
